"""Fresh PG/Redis/native/ARQ checks without migrations, application jobs or cleanup."""
import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
import uuid

from synthetic import Docker, LABEL, PINS, ROOT, owned, private_directory, stop
from runtime_policy import PROJECT
from redis_policy import app_acl


def reviewed_image(raw):
    labels = raw["Config"].get("Labels") or {}
    candidate = labels.get("io.tokoai.candidate.batch") == "6" and labels.get("io.tokoai.synthetic.only") == "true"
    prior_test = bool(PROJECT.fullmatch(labels.get("com.docker.compose.project") or "")) and labels.get("com.docker.compose.service") == "backend"
    if not (candidate or prior_test) or raw["Config"].get("User") not in {"10001", "10001:10001"}:
        raise RuntimeError("Only a reviewed non-root synthetic application image is allowed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", default="desktop-linux")
    parser.add_argument("--image", required=True, help="Reviewed immutable synthetic backend image ID")
    args = parser.parse_args()
    if sys.flags.optimize or os.environ.get("APP_ENV") != "test" or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1":
        raise RuntimeError("Explicit non-optimized synthetic mode required")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", args.image):
        raise RuntimeError("An immutable image identity is required")
    if shutil.disk_usage(ROOT).free - 2 * 2**30 < 30 * 2**30:
        raise RuntimeError("Infrastructure budget would violate the 30 GiB reserve")
    docker = Docker(args.context)
    reviewed_image(json.loads(docker.call("image", "inspect", args.image))[0])
    for image in (PINS["postgres"], PINS["redis"]):
        docker.call("image", "inspect", image)  # Never implicitly pull/build.
    root = private_directory()
    run = uuid.uuid4().hex
    prefix = "tokoai-b6-infra-" + run
    state = {"run": run, "prefix": prefix, "root": str(root), "volumes": [prefix + "-pgdata", prefix + "-redisdata"]}
    path = root / "infra-state.json"
    def save():
        path.write_text(json.dumps(state, indent=2))
    save()
    print("Infrastructure evidence: " + str(path), flush=True)
    labels = ["--label", LABEL + "=" + run, "--label", "io.tokoai.synthetic.only=true"]
    safe = ["--restart=no", "--security-opt=no-new-privileges:true", "--log-driver=none", *labels]
    password, redis_password = secrets.token_urlsafe(48), secrets.token_urlsafe(48)
    (root / "pg-password").write_text(password)
    (root / "redis-password").write_text(redis_password)
    (root / "redis.conf").write_text("bind 127.0.0.1\nprotected-mode yes\ndir /data\nappendonly yes\nappendfsync everysec\nmaxmemory 32mb\nmaxmemory-policy noeviction\n" + app_acl("fixture", redis_password))
    (root / "runner.env").write_text("APP_ENV=test\nTOKOAI_SYNTHETIC_ONLY=1\nTOKOAI_CI_NETWORK=1\nTOKOAI_CI_PG_IP=127.0.0.1\nREDIS_URL=redis://fixture:" + redis_password + "@127.0.0.1:6379/0\nDATABASE_URL=postgresql+asyncpg://fixture_admin:" + password + "@127.0.0.1:5432/tokoai_synthetic_infra_test\nJWT_SECRET_KEY=" + secrets.token_urlsafe(48) + "\nTIKTOK_APP_SECRET=" + secrets.token_urlsafe(48) + "\nGEMINI_API_KEY=synthetic-disabled-not-a-provider-key\nBAKONG_MERCHANT_ID=synthetic-no-bank\nREADINESS_REQUIRE_WORKER=true\nHTTP_PROXY=\nHTTPS_PROXY=\nALL_PROXY=\nNO_PROXY=*\n")
    def create(role, *arguments):
        state[role] = docker.call("create", "--name", prefix + "-" + role, *safe, *arguments).decode().strip()
        save()
        owned(docker, state, state[role])
    def ready():
        deadline = time.monotonic() + 90
        while True:
            p = subprocess.run([*docker.argv, "exec", state["postgres"], "pg_isready", "-h", "127.0.0.1", "-U", "fixture_admin"], capture_output=True, timeout=10)
            if p.returncode == 0:
                break
            if time.monotonic() > deadline:
                raise RuntimeError("Fresh PostgreSQL readiness timed out")
            time.sleep(1)
        pong = docker.call("exec", state["redis"], "sh", "-c", 'REDISCLI_AUTH="$(cat /run/secrets/redis-password)" redis-cli --user fixture ping').decode().strip()
        if pong != "PONG":
            raise RuntimeError("Fresh Redis did not acknowledge PING")
    def database_metadata():
        command = 'PGPASSWORD="$(cat /run/secrets/pg-password)" PGOPTIONS="-c default_transaction_read_only=on" psql -h 127.0.0.1 -U fixture_admin -d tokoai_synthetic_infra_test -Atc "SELECT current_database(), (SELECT count(*) FROM pg_tables WHERE schemaname=\'public\'), (SELECT count(*) FROM pg_available_extensions WHERE name=\'vector\')"'
        result = docker.call("exec", state["postgres"], "sh", "-c", command).decode().strip()
        if result != "tokoai_synthetic_infra_test|0|1":
            raise RuntimeError("Unexpected fresh database identity/schema/extensions")
    try:
        existing = set(docker.call("volume", "ls", "--format", "{{.Name}}").decode().splitlines())
        if existing.intersection(state["volumes"]):
            raise RuntimeError("Fresh volume name collision")
        for volume in state["volumes"]:
            docker.call("volume", "create", *labels, volume)
            if json.loads(docker.call("volume", "inspect", volume))[0]["Labels"].get(LABEL) != run:
                raise RuntimeError("Volume ownership mismatch")
        network_name = prefix + "-private"
        if network_name in docker.call("network", "ls", "--format", "{{.Name}}").decode().splitlines():
            raise RuntimeError("Fresh network name collision")
        state["network"] = docker.call("network", "create", "--internal", *labels, network_name).decode().strip()
        network = json.loads(docker.call("network", "inspect", state["network"]))[0]
        if not network["Internal"] or network["Labels"].get(LABEL) != run:
            raise RuntimeError("Fresh network is not private/owned")
        create("postgres", "--network", network_name, "--memory=512m", "--pids-limit=128", "--mount", "type=volume,src=" + state["volumes"][0] + ",dst=/var/lib/postgresql/data", "--mount", "type=bind,src=" + str(root / "pg-password") + ",dst=/run/secrets/pg-password,readonly", "-e", "POSTGRES_USER=fixture_admin", "-e", "POSTGRES_DB=tokoai_synthetic_infra_test", "-e", "POSTGRES_PASSWORD_FILE=/run/secrets/pg-password", "-e", "POSTGRES_INITDB_ARGS=--auth-host=scram-sha-256 --auth-local=scram-sha-256", PINS["postgres"], "postgres", "-c", "max_wal_size=256MB", "-c", "min_wal_size=64MB", "-c", "shared_buffers=64MB")
        create("redis", "--network", "container:" + state["postgres"], "--user=999:1000", "--entrypoint=redis-server", "--read-only", "--cap-drop=ALL", "--memory=128m", "--mount", "type=volume,src=" + state["volumes"][1] + ",dst=/data", "--mount", "type=bind,src=" + str(root / "redis.conf") + ",dst=/run/redis.conf,readonly", "--mount", "type=bind,src=" + str(root / "redis-password") + ",dst=/run/secrets/redis-password,readonly", PINS["redis"], "/run/redis.conf")
        for role in ("postgres", "redis"):
            owned(docker, state, state[role])
            docker.call("start", state[role])
        ready()
        database_metadata()
        create("runner", "--interactive", "--network", "container:" + state["postgres"], "--read-only", "--cap-drop=ALL", "--memory=1g", "--pids-limit=128", "--tmpfs", "/tmp:rw,nosuid,nodev,mode=1777,size=268435456", "--env-file", str(root / "runner.env"), args.image, "python", "-")
        payload = (ROOT / "scripts/ci/sitecustomize.py").read_text() + "\n" + (ROOT / "scripts/ci/native_probe.py").read_text().split('if __name__ == "__main__":')[0]
        files = ["test_payments.py", "test_auth_security.py", "test_orders.py", "test_variants_and_stock.py",
                 "test_security_media.py", "test_browser_sessions.py", "test_fulfillment.py", "test_webhook.py",
                 "test_rag.py", "test_checkout_agent.py", "test_khqr.py", "test_merchant_consultant.py", "test_operations.py", "test_backup_config.py"]
        payload += "\nTEST_SOURCES=" + repr({name:(ROOT / "tests" / name).read_text(encoding="utf-8") for name in files}) + "\n"
        payload += '''
import asyncio,os
from arq import create_pool
from arq.connections import RedisSettings
from arq.worker import Worker
async def fixture_job(ctx, value):return value
async def exercise():
 pool=await create_pool(RedisSettings.from_dsn(os.environ['REDIS_URL']))
 if await pool.dbsize()!=0:raise RuntimeError('Queue was not empty')
 await pool.set('b6:synthetic:persistence','synthetic-only')
 job=await pool.enqueue_job('fixture_job','synthetic-only',_queue_name='b6:synthetic:queue')
 worker=Worker([fixture_job],redis_pool=pool,queue_name='b6:synthetic:queue',burst=True,handle_signals=False,keep_result=60)
 try:
  await worker.async_run()
  if await job.result(timeout=3)!='synthetic-only' or worker.jobs_complete!=1 or worker.jobs_failed:raise RuntimeError('Synthetic ARQ result failed')
 finally:await worker.close()
 from sqlalchemy.ext.asyncio import create_async_engine
 from sqlalchemy import text
 engine=create_async_engine(os.environ['DATABASE_URL'])
 try:
  async with engine.connect() as connection:
   if (await connection.execute(text('SELECT 1'))).scalar_one()!=1:raise RuntimeError('Native async database roundtrip failed')
 finally:await engine.dispose()
 from app.main import app
 from app.worker.worker import startup
 from sqlalchemy.exc import ProgrammingError
 import httpx
 async with app.router.lifespan_context(app):
  async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://synthetic') as client:
   live=await client.get('/health/live')
   ready=await client.get('/health/ready')
   denied=await client.get('/api/v1/products/')
   if live.status_code!=200 or ready.status_code!=503 or denied.status_code!=401:raise RuntimeError('Empty-schema API guard failed')
  try:await startup({})
  except ProgrammingError as error:
   if getattr(error.orig,'sqlstate',None)!='42P01':raise
   worker_refused=True
  else:raise RuntimeError('Application worker accepted an unmigrated schema')
 return {'arq_mock_job':True,'native_async_database_roundtrip':True,'backend_liveness':True,'backend_readiness_fail_closed':True,'worker_refused_unmigrated_schema':worker_refused,'unauthenticated_api_denied':True}
native=main()
import contextlib,pytest,xml.etree.ElementTree as ET
folder=Path('/tmp/backend-fixtures');folder.mkdir()
for name,source in TEST_SOURCES.items():(folder/name).write_text(source)
(folder/'pytest.ini').write_text('[pytest]\\nasyncio_mode=auto\\nasyncio_default_fixture_loop_scope=function\\n')
sys.path.insert(0,str(folder))
capture=io.StringIO()
with contextlib.redirect_stdout(capture),contextlib.redirect_stderr(capture):
 code=pytest.main(['--noconftest','-p','no:cacheprovider','--maxfail=1','-q','--junitxml='+str(folder/'results.xml'),str(folder)])
sys.stderr.write(capture.getvalue())
tree=ET.parse(folder/'results.xml');suites=list(tree.getroot().iter('testsuite'))
tests={key:sum(int(s.get(key,'0')) for s in suites) for key in ('tests','failures','errors','skipped')}
if code or tests['skipped']:raise RuntimeError('Exact-image backend regressions failed or skipped')
from app.core.observability import configure_logging
configure_logging()  # Pytest capture streams are closed; reset library handlers.
print(json.dumps({'native':native,'runtime_tests':tests,'redis_ping':True,**asyncio.run(exercise()),'external_network_guard':INSTALLED}))
'''
        result = subprocess.run([*docker.argv, "start", "--attach", "--interactive", state["runner"]], input=payload.encode(), capture_output=True, timeout=180)
        (root / "runner-private.log").write_bytes(result.stdout + result.stderr)
        if result.returncode:
            raise RuntimeError("Native/ARQ probe failed; private evidence retained")
        summary = json.loads(result.stdout)
        # Limited empty-database rehearsal, using matching PG16 tools in this
        # newly owned container only. Never import migration/schema/seed tools.
        archive_name = "b6-" + run + ".dump"
        target_db = "tokoai_restore_b6_" + run
        shell = 'export PGPASSWORD="$(cat /run/secrets/pg-password)"; '
        docker.call("exec", state["postgres"], "sh", "-c", shell + "pg_dump -h 127.0.0.1 -U fixture_admin -d tokoai_synthetic_infra_test --format=custom --no-owner --no-acl --file=/tmp/" + archive_name)
        docker.call("exec", state["postgres"], "pg_restore", "--list", "/tmp/" + archive_name)
        docker.call("exec", state["postgres"], "sh", "-c", shell + "createdb -h 127.0.0.1 -U fixture_admin --template=template0 " + target_db)
        docker.call("exec", state["postgres"], "sh", "-c", shell + "pg_restore -h 127.0.0.1 -U fixture_admin --dbname=" + target_db + " --exit-on-error --no-owner --no-acl /tmp/" + archive_name)
        count = docker.call("exec", state["postgres"], "sh", "-c", shell + "psql -h 127.0.0.1 -U fixture_admin -d " + target_db + " -Atc \"SELECT count(*) FROM pg_tables WHERE schemaname='public'\"").decode().strip()
        if count != "0":
            raise RuntimeError("Unexpected restored synthetic schema")
        archive_path = root / archive_name
        owned(docker, state, state["postgres"])
        docker.call("cp", state["postgres"] + ":/tmp/" + archive_name, str(archive_path))
        with archive_path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        (root / (archive_name + ".json")).write_text(json.dumps({"format": "postgres-custom", "file": archive_name, "sha256": digest, "synthetic_only": True, "public_tables": 0}, indent=2))
        summary["empty_synthetic_backup_restored"] = True
        stop(docker, state)
        if any(owned(docker, state, state[r])["State"]["ExitCode"] != 0 for r in ("postgres", "redis")):
            raise RuntimeError("Synthetic data shutdown was not clean")
        for role in ("postgres", "redis"):
            docker.call("start", state[role])
        ready()
        database_metadata()
        marker = docker.call("exec", state["redis"], "sh", "-c", 'REDISCLI_AUTH="$(cat /run/secrets/redis-password)" redis-cli --raw --user fixture get b6:synthetic:persistence').decode().strip()
        if marker != "synthetic-only":
            raise RuntimeError("Synthetic Redis persistence marker lost")
        summary.update(postgres_ready=True, public_tables=0, pgvector_available=True, migrations_executed=False, redis_persistence_recovery=True)
        (root / "summary.json").write_text(json.dumps(summary, indent=2))
        print(json.dumps({k:v for k,v in summary.items() if k != "native"}), flush=True)
    finally:
        stop(docker, state)
        save()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Infrastructure-only validation failed: " + type(error).__name__ + "; private evidence retained", file=sys.stderr)
        raise SystemExit(1) from None
