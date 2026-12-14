"""Synthetic integration phases; invoked only by the owned cached-image harness."""
import asyncio
import contextlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid
import xml.etree.ElementTree as ET

import asyncpg
from sqlalchemy.engine import make_url

RESULTS = Path(".venv")


def require_scope():
    import sitecustomize
    url = make_url(os.environ["DATABASE_URL"])
    if (sys.flags.optimize or os.environ.get("APP_ENV") != "test"
            or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1" or not sitecustomize.INSTALLED
            or url.host != "postgres" or url.database != "tokoai_fixture_test"
            or url.username != "fixture_admin" or not url.password):
        raise RuntimeError("Unexpected synthetic integration scope")


async def connection(database="tokoai_fixture_test"):
    url = make_url(os.environ["DATABASE_URL"]).set(database=database, drivername="postgresql")
    result = await asyncpg.connect(url.render_as_string(hide_password=False))
    if await result.fetchval("SELECT host(inet_server_addr())") != os.environ["TOKOAI_CI_PG_IP"]:
        await result.close()
        raise RuntimeError("Synthetic server identity mismatch")
    return result


async def initialize():
    from alembic.config import Config
    from alembic.script import ScriptDirectory
    from app.core.schema import SCHEMA_HEAD
    heads = ScriptDirectory.from_config(Config("alembic.ini")).get_heads()
    if heads != [SCHEMA_HEAD]:
        raise RuntimeError("Migration head changed; review before initialization")
    import inside
    inside.RESULTS = RESULTS
    # Reuse the existing empty-server bootstrap and two-paused-owner fixture.
    os.environ["DATABASE_URL"] = make_url(os.environ["DATABASE_URL"]).set(database="tokoai_payment_test").render_as_string(hide_password=False)
    summary = await inside.initialize()
    from native_probe import main
    summary["native"] = main()
    return summary


async def validate():
    from app.core.schema import SCHEMA_HEAD
    c = await connection()
    try:
        if (await c.fetchval("SELECT version_num FROM alembic_version") != SCHEMA_HEAD
                or await c.fetchval("SELECT count(*) FROM sellers") != 2
                or await c.fetchval("SELECT count(*) FROM orders") != 0
                or not await c.fetchval("SELECT bool_and(NOT ai_enabled) FROM sellers")):
            raise RuntimeError("Resume fixture was not the newly initialized synthetic database")
        return {"resumed_owned_synthetic_fixture": True, "head": SCHEMA_HEAD}
    finally:
        await c.close()


def tests(client=False, redis_only=False, postgres_only=False):
    args = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--basetemp=/tmp/pytest-integration", "--junitxml=.venv/pytest.xml"]
    if client:
        args += ["tests/test_backup_rehearsal.py"]
    elif postgres_only:
        args += ["tests/" + name for name in (
            "test_schema_reconciliation.py", "test_auth_identity_migration.py",
            "test_tenant_identity_postgres.py", "test_payments_postgres.py",
            "test_orders_postgres.py", "test_fulfillment_postgres.py",
            "test_automation_postgres.py", "test_browser_sessions_postgres.py",
            "test_merchant_reporting_postgres.py", "test_operations_postgres.py",
            "test_durable_messaging.py")]
    elif redis_only:
        args += ["tests/" + name for name in (
            "test_login_limit_redis.py", "test_worker_crash_redis.py", "test_browser_sessions_postgres.py",
            "test_auth_identity_migration.py", "test_automation_postgres.py", "test_durable_messaging.py",
            "test_tenant_identity_postgres.py", "test_operations.py", "test_operations_postgres.py",
            "test_monitoring_policy.py", "test_webhook.py", "test_auth_security.py")]
    else:
        args += ["tests/", "--ignore=tests/test_backup_rehearsal.py"]
    with (RESULTS / "pytest-private.log").open("wb") as log:
        run = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, timeout=1200)
    suites = ET.parse(RESULTS / "pytest.xml").getroot().iter("testsuite")
    counts = {k: 0 for k in ("tests", "failures", "errors", "skipped")}
    for suite in suites:
        for key in counts:
            counts[key] += int(suite.get(key, "0"))
    counts["exit_code"] = run.returncode
    counts["selection"] = "clients" if client else ("postgres-integration" if postgres_only else ("redis-integration" if redis_only else "full"))
    (RESULTS / "tests-summary.json").write_text(json.dumps(counts, indent=2))
    if run.returncode or counts["skipped"]:
        raise RuntimeError("Integration regression group failed or skipped")
    if client:
        counts["client_versions"] = {}
        for tool in ("pg_dump", "pg_restore"):
            version = subprocess.check_output([tool, "--version"], text=True).strip()
            if not version.split()[2].startswith("16."):
                raise RuntimeError("PostgreSQL client major mismatch")
            counts["client_versions"][tool] = version
    return counts


async def database_runtime():
    """Actual new-server version, extension and tenant-scoped product HNSW use."""
    expected = os.environ.get("TOKOAI_EXPECT_POSTGRES_VERSION")
    if expected not in {"16.15", "16.16"}:
        raise RuntimeError("Explicit reviewed PostgreSQL version required")
    c = await connection()
    try:
        version = await c.fetchval("SHOW server_version")
        if not version.startswith(expected + " ") and version != expected:
            raise RuntimeError("PostgreSQL runtime version differs from reviewed release")
        extensions = {r["extname"]: r["extversion"] for r in await c.fetch("SELECT extname,extversion FROM pg_extension")}
        if "vector" not in extensions:
            raise RuntimeError("pgvector not installed by actual migrations")
        hnsw = await c.fetchval("SELECT indexdef FROM pg_indexes WHERE schemaname='public' AND indexname='ix_products_embedding_hnsw'")
        if not hnsw or "USING hnsw" not in hnsw or "vector_cosine_ops" not in hnsw:
            raise RuntimeError("Actual migrated product HNSW index missing")
        defense = [dict(r) for r in await c.fetch("SELECT name,setting,source FROM pg_settings WHERE name='composite_type_mismatch'")]
    finally:
        await c.close()
    from sqlalchemy import select, text
    from app.core.db import AsyncSessionLocal, engine
    from app.models import Shop, Product
    async with AsyncSessionLocal() as db:
        transaction = await db.begin()
        try:
            # This server contains exactly the two freshly generated fixtures.
            shop = (await db.execute(select(Shop).order_by(Shop.id).limit(1))).scalar_one()
            owner_id = shop.owner_id
            suffix = uuid.uuid4().hex
            labels = ["PG-A-" + suffix, "PG-B-" + suffix, "PG-C-" + suffix]
            vectors = [[1.0, 0.0], [0.9, 0.1], [0.0, 1.0]]
            db.add_all([Product(seller_id=owner_id, name="Synthetic vector compatibility", sku=label,
                                price=1, stock=1, embedding=values + [0.0] * 766)
                        for label, values in zip(labels, vectors)])
            await db.flush()
            await db.execute(text("SET LOCAL enable_seqscan=off"))
            await db.execute(text("SET LOCAL enable_sort=off"))
            query = "SELECT sku FROM products WHERE seller_id=:owner ORDER BY embedding <=> CAST(:vector AS vector) LIMIT 3"
            arguments = {"owner": owner_id, "vector": "[" + ",".join(map(str, vectors[0] + [0.0] * 766)) + "]"}
            ranked = (await db.execute(text(query), arguments)).scalars().all()
            plan = "\n".join((await db.execute(text("EXPLAIN " + query), arguments)).scalars())
            if ranked != labels or "ix_products_embedding_hnsw" not in plan:
                raise RuntimeError("Tenant-scoped actual product HNSW lookup failed")
            # Fresh synthetic index only. Original/legacy REINDEX is forbidden.
            await db.execute(text("REINDEX INDEX public.ix_products_embedding_hnsw"))
            if (await db.execute(text(query), arguments)).scalars().all() != labels:
                raise RuntimeError("Synthetic rebuilt HNSW results differ")
        finally:
            await transaction.rollback()
            await engine.dispose()
    return {"server_version": version, "extensions": extensions, "migration_head": "20261119_0007",
            "hnsw_index_used": True, "tenant_filter_applied": True, "vector_ranking_correct": True,
            "hnsw_plan_forced_for_small_fixture": True,
            "fresh_synthetic_reindex_passed": True, "synthetic_vectors_rolled_back": True,
            "composite_type_mismatch_setting": defense}


async def synthetic_echo(ctx, value):
    if value == "pending-after-restart":
        await ctx["redis"].incr("b6:completed:" + ctx["job_id"])
    return value


async def synthetic_retry(ctx):
    from arq import Retry
    if ctx["job_try"] < 2:
        raise Retry(defer=0.1)
    return "retried"


async def synthetic_failure(ctx):
    raise ValueError("Synthetic expected failure")


async def worker(recovered=False, restore_probe=False):
    from arq import create_pool
    from arq.connections import RedisSettings
    from arq.worker import create_worker
    from app.worker.worker import WorkerSettings
    from app.api.v1.operations import readiness
    # Import the API before the worker starts: a synchronous SDK/router import
    # must not starve an in-process fixture's heartbeat. Real services are separate.
    from app.main import app
    pool = await create_pool(RedisSettings.from_dsn(os.environ["REDIS_URL"]))
    if recovered and await pool.get("b6:integration:persistence") != b"synthetic-only":
        raise RuntimeError("Redis AOF marker lost")
    c = await connection()
    try:
        shops = await c.fetch("SELECT id FROM shops ORDER BY id")
        if len(shops) != 2:
            raise RuntimeError("Unexpected fixture shop count")
    finally:
        await c.close()
    suffix = uuid.uuid4().hex
    live_worker = create_worker(WorkerSettings, redis_pool=pool, functions=[*WorkerSettings.functions, synthetic_echo, synthetic_retry, synthetic_failure],
                                handle_signals=False, poll_delay=0.05, health_check_interval=WorkerSettings.health_check_interval, keep_result=3600, max_jobs=1)
    task = asyncio.create_task(live_worker.async_run())
    try:
        valid = await pool.enqueue_job("process_inbound_lane", str(shops[0]["id"]), "synthetic-no-messages", _job_id="valid-" + suffix)
        await valid.result(timeout=15, poll_delay=0.05)
        echo = await pool.enqueue_job("synthetic_echo", "synthetic-only", _job_id="echo-" + suffix)
        if await pool.enqueue_job("synthetic_echo", "synthetic-only", _job_id="echo-" + suffix) is not None:
            raise RuntimeError("Duplicate job accepted")
        if await echo.result(timeout=15, poll_delay=0.05) != "synthetic-only":
            raise RuntimeError("Worker result failed")
        retry = await pool.enqueue_job("synthetic_retry")
        if await retry.result(timeout=15, poll_delay=0.05) != "retried":
            raise RuntimeError("Worker retry failed")
        failure = await pool.enqueue_job("synthetic_failure")
        try:
            await failure.result(timeout=15, poll_delay=0.05)
        except ValueError:
            pass
        else:
            raise RuntimeError("Expected failure was not recorded")
        # ARQ publishes results before all counters/health work is observable.
        # Wait for actual production health/counters, never fabricate a marker.
        deadline = time.monotonic() + WorkerSettings.health_check_interval + 5
        while True:
            checks = await readiness()
            observed = {"checks": checks, "failed_jobs": live_worker.jobs_failed,
                        "retried_jobs": live_worker.jobs_retried}
            (RESULTS / "worker-observed-readiness.json").write_text(json.dumps(observed))
            if all(checks.values()) and live_worker.jobs_failed == 1 and live_worker.jobs_retried >= 1:
                break
            if live_worker.jobs_failed > 1 or time.monotonic() >= deadline:
                raise RuntimeError("Healthy application worker/readiness counters failed")
            await asyncio.sleep(0.05)
        import httpx
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://synthetic") as api:
                response = await api.get("/health/ready")
                (RESULTS / "worker-http-readiness.json").write_text(json.dumps({"status": response.status_code, "checks": response.json().get("checks")}))
                if response.status_code != 200 or not all(response.json()["checks"].values()):
                    raise RuntimeError("Application HTTP readiness failed")
        await pool.set("b6:integration:persistence", "synthetic-only")
        if not recovered and not restore_probe:
            pending_id = "b6-pending-" + uuid.uuid4().hex
            pending = await pool.enqueue_job("synthetic_echo", "pending-after-restart", _job_id=pending_id, _defer_by=2)
            if (await pending.status()).value not in {"deferred", "queued"} or await pool.exists("b6:completed:" + pending_id):
                raise RuntimeError("Recovery job was not pending before shutdown")
            await pool.set("b6:integration:pending-id", pending_id)
        elif recovered:
            pending_id = (await pool.get("b6:integration:pending-id")).decode()
            async with asyncio.timeout(15):
                while not await pool.exists("b6:completed:" + pending_id):
                    await asyncio.sleep(0.05)
            if int(await pool.get("b6:completed:" + pending_id)) != 1:
                raise RuntimeError("Persisted job did not execute exactly once")
        return {"application_worker_startup": True, "valid_tenant_lane_processed": True, "harmless_job_completed": True,
                "retry_verified": True, "expected_failure_recorded": True, "duplicate_rejected": True, "readiness": checks,
                "http_readiness": 200, "redis_restart_pending_job_recovered": recovered}
    finally:
        live_worker.handle_sig(signal.SIGTERM)
        with contextlib.suppress(asyncio.CancelledError):
            await asyncio.wait_for(task, 15)
        await live_worker.close()


async def fixture():
    from sqlalchemy import select
    from app.core.db import AsyncSessionLocal, engine
    from app.models import Seller, Shop, Product, Conversation, Customer
    from app.services.orders import Checkout, create_order
    try:
        async with AsyncSessionLocal.begin() as db:
            owner = (await db.execute(select(Seller).order_by(Seller.id))).scalars().first()
            shop = (await db.execute(select(Shop).where(Shop.owner_id == owner.id))).scalar_one()
            owner.ai_enabled, owner.ai_trust_mode = True, "AUTOPILOT"
            db.add_all([Product(seller_id=owner.id, name="Synthetic recovery", sku="RECOVERY", price=12.5, stock=5),
                        Customer(shop_id=shop.id, platform_source="tiktok", platform_id="synthetic-recovery"),
                        Conversation(shop_id=shop.id, seller_id=owner.id, channel="tiktok", customer_platform_id="synthetic-recovery", is_human_takeover=False)])
            shop_id, owner_id = shop.id, owner.id
        async with AsyncSessionLocal() as db:
            order = await create_order(db, shop_id=shop_id, buyer_platform_id="synthetic-recovery", action_key="synthetic-recovery-action",
                                       request=Checkout(sku="RECOVERY", quantity=1, payment_method="COD", customer_phone="012345678", delivery_address="Synthetic local address", delivery_city="Phnom Penh"))
            if order.status != "PENDING":
                raise RuntimeError("Synthetic checkout settled unexpectedly")
        async with AsyncSessionLocal.begin() as db:
            owner = (await db.execute(select(Seller).where(Seller.id == owner_id))).scalar_one()
            owner.ai_enabled = False
        return await fingerprint()
    finally:
        await engine.dispose()


async def fingerprint(database="tokoai_fixture_test"):
    from app.models import Base
    c = await connection(database)
    try:
        tables = sorted(Base.metadata.tables)
        counts = {table: await c.fetchval('SELECT count(*) FROM public."' + table + '"') for table in tables}
        catalog = {}
        for key, query in {
            "constraints": "SELECT conname, pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE connamespace='public'::regnamespace ORDER BY conname,definition",
            "indexes": "SELECT indexname,indexdef FROM pg_indexes WHERE schemaname='public' ORDER BY indexname,indexdef",
            "extensions": "SELECT extname,extversion FROM pg_extension ORDER BY extname",
        }.items():
            catalog[key] = [list(row) for row in await c.fetch(query)]
        # pg_dump reparses CHECK SQL: casts can move from a varchar[] array to
        # its individual text elements. Canonicalize through this same server's
        # parser, preserving every predicate, instead of stripping SQL text.
        checks = await c.fetch("SELECT conname, conrelid::regclass::text AS relation, pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE connamespace='public'::regnamespace AND contype='c'")
        canonical = {}
        transaction = c.transaction()
        await transaction.start()
        try:
            for row in checks:
                temporary = "evaluation_check_" + uuid.uuid4().hex
                await c.execute('CREATE TEMP TABLE "' + temporary + '" (LIKE ' + row["relation"] + ')')
                await c.execute('ALTER TABLE pg_temp."' + temporary + '" ADD CONSTRAINT "evaluation_predicate" ' + row["definition"])
                canonical[(row["conname"], row["definition"])] = await c.fetchval("SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid=$1::regclass AND conname='evaluation_predicate'", "pg_temp." + temporary)
        finally:
            await transaction.rollback()
        catalog["constraints"] = sorted([[name, canonical.get((name, definition), definition)] for name, definition in catalog["constraints"]])
        result = {"head": await c.fetchval("SELECT version_num FROM alembic_version"), "table_counts": counts, "catalog": catalog,
                  "pending_cod": await c.fetchval("SELECT count(*) FROM orders WHERE status='PENDING' AND payment_method='COD'"),
                  "remaining_stock": await c.fetchval("SELECT stock FROM products WHERE sku='RECOVERY'"),
                  "tenant_links_valid": await c.fetchval("SELECT NOT EXISTS(SELECT 1 FROM orders o JOIN users u ON u.id=o.user_id WHERE o.shop_id<>u.shop_id)"),
                  "owners_paused": await c.fetchval("SELECT bool_and(NOT ai_enabled) FROM sellers")}
        if (counts["sellers"] != 2 or counts["shops"] != 2 or counts["orders"] != 1 or result["pending_cod"] != 1
                or result["remaining_stock"] != 4 or not result["tenant_links_valid"] or not result["owners_paused"]):
            raise RuntimeError("Synthetic fixture integrity failed")
        return result
    finally:
        await c.close()


async def restore():
    source, restored = await fingerprint(), await fingerprint("tokoai_restore_integration_test")
    (RESULTS / "source-schema.json").write_text(json.dumps(source, indent=2))
    (RESULTS / "restored-schema.json").write_text(json.dumps(restored, indent=2))
    if source != restored:
        raise RuntimeError("Restored catalog or aggregate mismatch")
    c = await connection("tokoai_restore_integration_test")
    try:
        transaction = c.transaction()
        await transaction.start()
        try:
            await c.execute("INSERT INTO orders(id,shop_id,user_id,items,total_amount_usd,status,payment_method,delivery_fee_usd,order_state,created_at) SELECT -1,s.id,o.user_id,o.items,o.total_amount_usd,'PENDING','COD',0,'PENDING',o.created_at FROM orders o JOIN shops s ON s.id<>o.shop_id LIMIT 1")
        except asyncpg.ForeignKeyViolationError as error:
            if error.constraint_name != "fk_order_buyer_tenant":
                raise
        else:
            raise RuntimeError("Restored tenant FK did not reject cross-shop buyer")
        finally:
            await transaction.rollback()
        transaction = c.transaction()
        await transaction.start()
        try:
            await c.execute("INSERT INTO shops(id,owner_id,name,tiktok_page_id,created_at) SELECT $1,owner_id,'Synthetic rejected',$2,now() FROM shops LIMIT 1", uuid.uuid4(), uuid.uuid4().hex)
        except asyncpg.UniqueViolationError:
            pass
        else:
            raise RuntimeError("Restored one-shop policy was not enforced")
        finally:
            await transaction.rollback()
    finally:
        await c.close()
    from app.config import settings
    from app.api.v1.operations import database_ready
    from app.core.db import engine
    # A separate process configures the restored DB before importing engine.
    if make_url(settings.DATABASE_URL).database != "tokoai_restore_integration_test" or not await database_ready():
        raise RuntimeError("Restored application database is not ready")
    await engine.dispose()
    health = await worker(restore_probe=True)
    return {"schema_tables": len(source["table_counts"]), "head": source["head"], "catalog_and_counts_match": True,
            "tenant_links_valid": True, "pending_cod_unsettled": True, "restored_database_ready": True,
            "negative_tenant_fk_and_one_shop_checks": True, "restored_worker_and_http_readiness": health["http_readiness"], "pitr_verified": False}


def main():
    require_scope()
    action = sys.argv[1]
    began = time.monotonic()
    if action == "restore":
        os.environ["DATABASE_URL"] = make_url(os.environ["DATABASE_URL"]).set(database="tokoai_restore_integration_test").render_as_string(hide_password=False)
    if action in {"tests", "client-tests", "redis-tests", "postgres-tests"}:
        summary = tests(action == "client-tests", action == "redis-tests", action == "postgres-tests")
    else:
        operations = {"initialize": initialize, "validate": validate, "validate-fixture": fingerprint, "database-runtime": database_runtime, "worker": worker, "worker-recovered": lambda: worker(True), "fixture": fixture, "restore": restore}
        summary = asyncio.run(operations[action]())
    summary["seconds"] = round(time.monotonic() - began, 3)
    (RESULTS / (action + "-summary.json")).write_text(json.dumps(summary, indent=2))
    print(json.dumps({k: v for k, v in summary.items() if k not in {"native", "catalog"}}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        import traceback
        (RESULTS / "integration-error-private.log").write_text(traceback.format_exc())
        print("Integration phase failed: " + type(error).__name__ + "; private log retained")
        raise SystemExit(1) from None
