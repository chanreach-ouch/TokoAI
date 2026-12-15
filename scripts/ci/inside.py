"""One-shot initialization and full tests on an empty, exclusive synthetic server."""
import ast
import asyncio
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET

import asyncpg
import redis.asyncio as redis
from sqlalchemy.engine import make_url
import sitecustomize

RESULTS = Path("/app/.venv")


def command(args, name):
    run = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (RESULTS / name).write_bytes(run.stdout)
    if run.returncode:
        raise RuntimeError(f"Synthetic {name} failed; private output retained")


async def initialize():
    assert os.environ["APP_ENV"] == "test" and sitecustomize.INSTALLED
    assert os.environ["TOKOAI_KEEP_TEST_SCHEMAS"] == "1"
    assert not Path(".env").exists()
    try:
        socket.getaddrinfo("provider.invalid", 443)
    except PermissionError:
        pass
    else:
        raise RuntimeError("Egress guard did not fail closed")
    url = make_url(os.environ["DATABASE_URL"])
    assert url.host == "postgres" and url.database == "tokoai_payment_test"
    assert url.username == "fixture_admin" and url.password
    c = await asyncpg.connect(host=url.host, user=url.username, password=url.password, database=url.database)
    try:
        assert await c.fetchval("SELECT host(inet_server_addr())") == os.environ["TOKOAI_CI_PG_IP"]
        assert await c.fetchval("SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_toast%' AND c.relkind IN ('r','p','v','m','f','S')") == 0
    finally:
        await c.close()
    command([sys.executable, "-m", "app.ops.bootstrap_test"], "migration.log")
    from app.models import Base
    from app.core.schema import SCHEMA_HEAD, SCHEMA_TABLE_COUNT
    c = await asyncpg.connect(host=url.host, user=url.username, password=url.password, database=url.database)
    try:
        assert await c.fetchval("SELECT version_num FROM alembic_version") == SCHEMA_HEAD
        assert await c.fetchval("SELECT count(*) FROM pg_tables WHERE schemaname='public'") == len(Base.metadata.tables) + 1 == SCHEMA_TABLE_COUNT + 1
        for name in Base.metadata.tables:
            assert await c.fetchval('SELECT count(*) FROM public."' + name + '"') == 0
    finally:
        await c.close()
    # Preserve migrated public separately: migration tests need an empty public schema.
    c = await asyncpg.connect(host=url.host, user=url.username, password=url.password, database="postgres")
    try:
        assert await c.fetchval("SELECT count(*) FROM pg_stat_activity WHERE datname='tokoai_payment_test'") == 0
        assert await c.fetchval("SELECT count(*) FROM pg_database WHERE datname='tokoai_fixture_test'") == 0
        await c.execute("ALTER DATABASE tokoai_payment_test RENAME TO tokoai_fixture_test")
        await c.execute("CREATE DATABASE tokoai_payment_test OWNER fixture_admin TEMPLATE template0")
    finally:
        await c.close()
    os.environ["DATABASE_URL"] = url.set(database="tokoai_fixture_test").render_as_string(hide_password=False)
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from app.models import Seller, Shop
    from app.core.auth import get_password_hash
    engine = create_async_engine(os.environ["DATABASE_URL"])
    try:
        async with async_sessionmaker(engine).begin() as session:
            for _ in range(2):
                owner = Seller(email=uuid.uuid4().hex + "@example.invalid", hashed_password=get_password_hash(secrets.token_urlsafe(24)), role="OWNER", ai_enabled=False)
                session.add(owner)
                await session.flush()
                session.add(Shop(owner_id=owner.id, name="Synthetic CI only", tiktok_page_id="test-" + uuid.uuid4().hex))
    finally:
        await engine.dispose()
    client = redis.from_url(os.environ["TOKOAI_TEST_REDIS_URL"])
    try:
        assert await client.ping() and await client.dbsize() == 0
    finally:
        await client.aclose()
    if SCHEMA_HEAD != "20261119_0007":
        return {"head": SCHEMA_HEAD, "tables": SCHEMA_TABLE_COUNT, "synthetic_owners": 2, "synthetic_shops": 2, "ai_paused": True, "initial_regression_public_empty": True, "external_python_network_denied": True}
    return {"head": "20261119_0007", "tables": 22, "synthetic_owners": 2, "synthetic_shops": 2, "ai_paused": True, "initial_regression_public_empty": True, "external_python_network_denied": True}


async def validate_client_target():
    # No initialization/seed/migration in this second runner. The first runner
    # already owns this fresh server; tests use only new retained test schemas.
    if (os.environ.get("APP_ENV") != "test" or not sitecustomize.INSTALLED
            or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1"
            or os.environ.get("TOKOAI_KEEP_TEST_SCHEMAS") != "1"
            or Path(".env").exists()):
        raise RuntimeError("Client runner requires isolated synthetic scope")
    url = make_url(os.environ["TOKOAI_TEST_POSTGRES_URL"])
    if (url.host != "127.0.0.1" or url.database != "tokoai_payment_test"
            or url.username != "fixture_admin" or not url.password):
        raise RuntimeError("Client runner target is not the fresh regression server")
    c = await asyncpg.connect(url.set(drivername="postgresql").render_as_string(hide_password=False))
    try:
        if (await c.fetchval("SELECT host(inet_server_addr())") != os.environ["TOKOAI_CI_PG_IP"]
                or await c.fetchval("SELECT count(*) FROM pg_tables WHERE schemaname='public'") != 0):
            raise RuntimeError("Client runner identity or empty-public check failed")
    finally:
        await c.close()
    return {"head": "20261119_0007", "initialization_by_client_runner": False}


def main():
    RESULTS.mkdir(exist_ok=True)
    if sys.argv[1:] not in ([], ["--clients"]):
        raise RuntimeError("Unsupported synthetic runner arguments")
    clients = sys.argv[1:] == ["--clients"]
    summary = asyncio.run(validate_client_target() if clients else initialize())
    from dependency_integrity import check
    summary["runtime_dependencies"] = check()
    if not clients:
        from native_probe import main as native_check
        summary["native"] = native_check()
    sources = [*Path("app").rglob("*.py"), *Path("alembic").rglob("*.py"), *Path("tests").rglob("*.py"), *Path("scripts/ci").rglob("*.py")]
    for path in sources:
        ast.parse(path.read_bytes(), filename=str(path))
    summary["syntax_files"] = len(sources)
    if clients:
        for tool in ("pg_dump", "pg_restore"):
            assert subprocess.check_output([tool, "--version"], text=True).split()[2].startswith("16.")
    selection = ["tests/test_backup_rehearsal.py"] if clients else ["tests/", "--ignore=tests/test_backup_rehearsal.py"]
    run = subprocess.run([sys.executable, "-m", "pytest", *selection, "-v", "-p", "no:cacheprovider", "--junitxml=/app/.venv/pytest.xml"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (RESULTS / "pytest-private.log").write_bytes(run.stdout)
    tree = ET.parse(RESULTS / "pytest.xml")
    suites = list(tree.getroot().iter("testsuite"))
    summary.update({key: sum(int(suite.get(key, "0")) for suite in suites) for key in ("tests", "failures", "errors", "skipped")})
    summary["pytest_exit_code"] = run.returncode
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary))  # Strict aggregate fields only; never test tracebacks/tokens.
    return 1 if run.returncode or summary["skipped"] else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        import traceback
        (RESULTS / "runner-error-private.log").write_text(traceback.format_exc())
        print("Synthetic runner failed: " + type(error).__name__ + "; private results retained", file=sys.stderr)
        raise SystemExit(1) from None
