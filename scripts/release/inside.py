"""Bounded release rehearsal inside a newly owned synthetic pilot runner only."""

import asyncio
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import signal
import re
import sys
import time
import uuid

import asyncpg

from scripts.pilot.common import guard, install_external_stubs

RESULTS = Path("/app/.venv")


async def synthetic_release_probe(ctx):
    return "synthetic-release-worker"


async def synthetic_release_failure(ctx):
    raise ValueError("synthetic-private-error-not-for-logs")


async def worker_probe():
    from arq import create_pool
    from arq.worker import create_worker
    from app.config import settings
    from app.core.transport import arq_settings
    from app.worker.worker import WorkerSettings
    from app.main import app
    import httpx

    settings.READINESS_REQUIRE_WORKER = True
    pool = await create_pool(arq_settings(settings))
    worker = create_worker(
        WorkerSettings,
        redis_pool=pool,
        functions=[
            *WorkerSettings.functions,
            synthetic_release_probe,
            synthetic_release_failure,
        ],
        handle_signals=False,
        poll_delay=0.05,
        health_check_interval=1,
        keep_result=60,
        max_jobs=1,
    )
    task = asyncio.create_task(worker.async_run())
    try:
        job = await pool.enqueue_job(
            "synthetic_release_probe",
            _job_id="release-probe-" + uuid.uuid4().hex,
        )
        assert (
            await job.result(timeout=15, poll_delay=0.05) == "synthetic-release-worker"
        )
        failed = await pool.enqueue_job("synthetic_release_failure")
        try:
            await failed.result(timeout=15, poll_delay=0.05)
        except ValueError:
            pass
        else:
            raise RuntimeError("Expected synthetic worker failure missing")
        from app.api.v1.operations import readiness

        async with asyncio.timeout(15):
            while (
                not all((await readiness()).values())
                or worker.jobs_failed != 1
                or not re.search(
                    rb"\bj_failed=1\b",
                    await pool.get(WorkerSettings.health_check_key) or b"",
                )
            ):
                await asyncio.sleep(0.05)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://pilot.test"
            ) as api:
                live = await api.get("/health/live")
                ready = await api.get("/health/ready")
                denied = await api.get("/internal/metrics")
                metrics = await api.get(
                    "/internal/metrics",
                    headers={
                        "Authorization": "Bearer "
                        + settings.OPS_METRICS_TOKEN.get_secret_value()
                    },
                )
                assert (
                    live.status_code == ready.status_code == metrics.status_code == 200
                )
                assert denied.status_code == 403
                assert "tokoai_latest_worker_failed_jobs 1\n" in metrics.text
                assert not any(
                    x in metrics.text
                    for x in [
                        "@example.invalid",
                        "synthetic-private-error",
                        "fixture_admin",
                    ]
                )
                (RESULTS / "metrics-sanitized.txt").write_text(
                    metrics.text, encoding="utf-8"
                )
        return {
            "application_worker_startup": True,
            "real_arq_job_completed": True,
            "expected_job_failure_observed": True,
            "http_liveness": live.status_code,
            "http_readiness": ready.status_code,
            "readiness_checks": ready.json()["checks"],
            "unauthorized_metrics": denied.status_code,
            "authorized_metrics": metrics.status_code,
            "external_alert_delivery": "NOT_TESTED",
            "scope": "Actual application worker/hooks, private services and ASGI HTTP; no production TLS or receiver.",
        }
    finally:
        worker.handle_sig(signal.SIGTERM)
        with contextlib.suppress(asyncio.CancelledError):
            await asyncio.wait_for(task, 15)
        await worker.close()


async def connect(url):
    return await asyncpg.connect(
        host=url.host,
        port=url.port,
        user=url.username,
        password=url.password,
        database=url.database,
    )


async def fingerprint(url):
    from app.models import Base

    connection = await connect(url)
    try:
        tables = {}
        for table in sorted(Base.metadata.tables):
            count = await connection.fetchval(f'SELECT count(*) FROM public."{table}"')
            data = await connection.fetchval(
                f"SELECT coalesce(jsonb_agg(to_jsonb(t) ORDER BY to_jsonb(t)::text),'[]'::jsonb)::text FROM public.\"{table}\" t"
            )
            tables[table] = {
                "rows": count,
                "content_sha256": hashlib.sha256(data.encode()).hexdigest(),
            }
        catalog = {}
        for name, query in {
            "constraints": "SELECT conname,pg_get_constraintdef(oid) FROM pg_constraint WHERE connamespace='public'::regnamespace ORDER BY conname,pg_get_constraintdef(oid)",
            "indexes": "SELECT indexname,indexdef FROM pg_indexes WHERE schemaname='public' ORDER BY indexname,indexdef",
            "extensions": "SELECT extname,extversion FROM pg_extension ORDER BY extname",
        }.items():
            catalog[name] = [list(row) for row in await connection.fetch(query)]
        # pg_dump reparses varchar-array CHECK casts. Reparse both versions on
        # this same server, preserving predicates rather than stripping SQL.
        checks = await connection.fetch(
            "SELECT conname,conrelid::regclass::text AS relation,pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE connamespace='public'::regnamespace AND contype='c'"
        )
        raw_checks = [list(row) for row in checks]
        (RESULTS / ("raw-checks-" + uuid.uuid4().hex + ".json")).write_text(
            json.dumps(raw_checks, indent=2), encoding="utf-8"
        )
        canonical = {}
        transaction = connection.transaction()
        await transaction.start()
        try:
            for row in checks:
                temporary = "release_check_" + uuid.uuid4().hex
                await connection.execute(
                    'CREATE TEMP TABLE "'
                    + temporary
                    + '" (LIKE '
                    + row["relation"]
                    + ")"
                )
                await connection.execute(
                    'ALTER TABLE pg_temp."'
                    + temporary
                    + '" ADD CONSTRAINT release_predicate '
                    + row["definition"]
                )
                canonical[
                    (row["conname"], row["definition"])
                ] = await connection.fetchval(
                    "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid=$1::regclass AND conname='release_predicate'",
                    "pg_temp." + temporary,
                )
        finally:
            await transaction.rollback()
        catalog["constraints"] = sorted(
            [
                [name, canonical.get((name, definition), definition)]
                for name, definition in catalog["constraints"]
            ]
        )
        return {
            "head": await connection.fetchval(
                "SELECT version_num FROM alembic_version"
            ),
            "model_tables": len(tables),
            "tables": tables,
            "catalog": catalog,
            "tenant_links_valid": await connection.fetchval(
                "SELECT NOT EXISTS(SELECT 1 FROM orders o JOIN users u ON u.id=o.user_id WHERE o.shop_id<>u.shop_id)"
            ),
            "all_accounts_ai_paused": await connection.fetchval(
                "SELECT bool_and(NOT ai_enabled) FROM sellers"
            ),
        }
    finally:
        await connection.close()


async def restore_rehearsal(url):
    connection = await connect(url)
    try:
        assert (
            await connection.fetchval("SELECT run_id FROM synthetic_pilot_guard")
            == os.environ["TOKOAI_PILOT_RUN"]
        )
        # Explicitly synthetic fixture containment. Never an operator/merchant bulk API.
        await connection.execute("UPDATE sellers SET ai_enabled=false")
    finally:
        await connection.close()
    # Repeating a reviewed head upgrade is idempotent on this owned fixture only.
    child = await asyncio.create_subprocess_exec(
        sys.executable,
        "-B",
        "-m",
        "alembic",
        "upgrade",
        "head",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    output, _ = await child.communicate()
    (RESULTS / "repeat-head-upgrade.log").write_bytes(output)
    assert child.returncode == 0
    from app.core.schema import SCHEMA_HEAD, SCHEMA_TABLE_COUNT
    before = await fingerprint(url)
    assert (
        before["head"] == SCHEMA_HEAD
        and before["model_tables"] == SCHEMA_TABLE_COUNT
        and before["all_accounts_ai_paused"]
    )

    async def forward(reader, writer):
        upstream_writer = None
        try:
            upstream_reader, upstream_writer = await asyncio.open_connection(
                url.host, url.port
            )

            async def pump(source, target):
                while data := await source.read(65536):
                    target.write(data)
                    await target.drain()

            tasks = [
                asyncio.create_task(pump(reader, upstream_writer)),
                asyncio.create_task(pump(upstream_reader, writer)),
            ]
            _, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for task in pending:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
        except (ConnectionError, asyncio.CancelledError):
            pass
        finally:
            writer.close()
            if upstream_writer:
                upstream_writer.close()

    server = await asyncio.start_server(forward, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    local = url.set(host="127.0.0.1", port=port)
    from app.ops.backup import backup, restore_disposable

    archive = RESULTS / "release-synthetic.dump"
    async with server:
        receipt = await backup(
            local.render_as_string(hide_password=False), archive, schemas=("public",)
        )
        restored_name = await restore_disposable(
            local.render_as_string(hide_password=False), archive
        )
    restored = url.set(database=restored_name)
    after = await fingerprint(restored)
    assert before == after, "Restored row/catalog/constraint/vector mismatch"
    # Restore safety: reject a foreign tenant buyer and a second shop per owner.
    connection = await connect(restored)
    try:
        transaction = connection.transaction()
        await transaction.start()
        try:
            try:
                async with connection.transaction():
                    await connection.execute(
                        "INSERT INTO shops(id,owner_id,name,tiktok_page_id,created_at) SELECT gen_random_uuid(),owner_id,'SIMULATED rejected',NULL,now() FROM shops LIMIT 1"
                    )
            except asyncpg.UniqueViolationError:
                pass
            else:
                raise RuntimeError("Restored one-shop policy failed")
        finally:
            await transaction.rollback()
        transaction = connection.transaction()
        await transaction.start()
        try:
            try:
                async with connection.transaction():
                    await connection.execute(
                        "UPDATE orders SET user_id=(SELECT u.id FROM users u WHERE u.shop_id<>orders.shop_id LIMIT 1) WHERE id=(SELECT min(id) FROM orders)"
                    )
            except asyncpg.ForeignKeyViolationError:
                pass
            else:
                raise RuntimeError("Restored buyer tenant FK failed")
        finally:
            await transaction.rollback()
    finally:
        await connection.close()

    probes = []
    for generation, source in [
        ("current", str(Path(__file__).resolve().parents[2])),
        ("baseline", "/app/.venv/rollback-source"),
    ]:
        env = dict(os.environ)
        env.update(
            DATABASE_URL=restored.render_as_string(hide_password=False),
            READINESS_REQUIRE_WORKER="false",
        )
        log = RESULTS / f"rollback-{generation}-private.log"
        with log.open("xb") as output:
            child = await asyncio.create_subprocess_exec(
                sys.executable,
                "-B",
                "-m",
                "scripts.release.rollback_probe",
                "--source",
                source,
                env=env,
                stdout=output,
                stderr=asyncio.subprocess.STDOUT,
            )
            await asyncio.wait_for(child.wait(), 30)
        assert child.returncode == 0, "Same-head restored source probe failed"
        probes.append({"source": generation, "exit": child.returncode})
    assert await fingerprint(restored) == before, (
        "Rollback startup changed paused business/ledger rows"
    )
    (RESULTS / "source-fingerprint.json").write_text(
        json.dumps(before, indent=2), encoding="utf-8"
    )
    (RESULTS / "restore-fingerprint.json").write_text(
        json.dumps(after, indent=2), encoding="utf-8"
    )
    return {
        "backup_sha256": receipt["sha256"],
        "archive_bytes": archive.stat().st_size,
        "restored_database": restored_name,
        "all_model_rows_and_catalog_match": True,
        "tenant_fk_and_one_shop_enforced": True,
        "idempotent_head_upgrade": True,
        "source_probes": probes,
        "restored_business_rows_unchanged_after_probes": True,
        "automation_paused": True,
        "scope": "Synthetic logical public-schema restore and same-head source startup only. No production image rollback, original recovery, media/key backup, PITR/off-site or real cutover.",
    }


async def main():
    started = time.monotonic()
    url = guard()
    install_external_stubs()
    connection = await connect(url)
    try:
        assert (
            await connection.fetchval("SELECT host(inet_server_addr())")
            == os.environ["TOKOAI_CI_PG_IP"]
        )
        assert (
            await connection.fetchval("SELECT run_id FROM synthetic_pilot_guard")
            == os.environ["TOKOAI_PILOT_RUN"]
        )
    finally:
        await connection.close()
    summary = {
        "simulated_only": True,
        "run": os.environ["TOKOAI_PILOT_RUN"],
        "steps": [],
        "status": "FAIL",
    }
    try:
        for name, operation in [
            ("worker_observability", worker_probe),
            ("backup_restore_code_rollback", lambda: restore_rehearsal(url)),
        ]:
            point = time.monotonic()
            result = await operation()
            summary["steps"].append(
                {
                    "name": name,
                    "status": "PASS",
                    "elapsed_ms": round((time.monotonic() - point) * 1000, 3),
                    "result": result,
                }
            )
        summary["status"] = "PASS"
    except Exception as error:
        summary["error_type"] = type(error).__name__
        raise
    finally:
        summary["elapsed_ms"] = round((time.monotonic() - started) * 1000, 3)
        (RESULTS / "release-rehearsal-summary.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )
        print(json.dumps(summary), flush=True)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt", type=int, required=True)
    attempt = parser.parse_args().attempt
    if not 1 <= attempt <= 20:
        raise ValueError("Bounded fresh attempt required")
    RESULTS = Path("/app/.venv") / f"release-{attempt}"
    RESULTS.mkdir(exist_ok=False)
    raise SystemExit(asyncio.run(main()))
