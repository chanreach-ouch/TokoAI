"""Evaluate cached Alpine and client-test images using NEW migrated test resources.

No builds, downloads, package installation, resource deletion or promotion.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import tarfile
import time
import uuid

from candidate_scan import candidate, service_candidate
from synthetic import Docker, LABEL, PINS, ROOT, context, owned, private_directory, stop
from runtime_policy import persist_state
from redis_policy import BASELINE, FIXED, app_acl

POSTGRES_BASELINE = "pgvector/pgvector@sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b"
POSTGRES_CANDIDATE = "pgvector/pgvector@sha256:018b4a92e634c3a5715f613dd43497e3d8028ae051be7ba6fd127bcffb0e7957"


def postgres_scope(state, requested, current_image_id):
    # Old receipts predate the explicit pin. Never reinterpret them after a pin
    # update or resume an old server under a new version's evidence.
    if (state.get("postgres_image", POSTGRES_BASELINE) != requested
            or state.get("postgres_image_id", current_image_id) != current_image_id):
        raise RuntimeError("Cannot change PostgreSQL identity on a retained evaluation")


def budget(free):
    # Context .25GiB, PG schemas/WAL+restore 2GiB, evidence .75GiB, paging 2GiB.
    if free - 5 * 2**30 < 30 * 2**30:
        raise RuntimeError("Integration forecast requires 5 GiB plus 30 GiB reserve")


def allocation_guard(docker):
    budget(shutil.disk_usage(ROOT).free)
    history = [json.loads(row) for row in docker.call("buildx", "history", "ls", "--format", "json").splitlines()]
    if any(str(row.get("status", "")).lower() not in {"completed", "error", "canceled", "cancelled"} for row in history):
        raise RuntimeError("Concurrent or unknown Docker build; synthetic allocation refused")


def client_image(raw):
    labels = raw["Config"].get("Labels") or {}
    run = labels.get(LABEL, "")
    if (not re.fullmatch(r"[0-9a-f]{32}", run)
            or raw["Config"].get("User") != "10001:10001"
            or not any("tokoai-ci-" + run[:12] + suffix in raw.get("RepoTags", [])
                       for suffix in ("-tests:test", "-clients:test"))):
        raise RuntimeError("Client tests require an existing owned non-root CI image")


def application_test_image(raw, production):
    client_image(raw)
    layers = production.get("RootFS", {}).get("Layers") or []
    if (not layers or (raw.get("RootFS", {}).get("Layers") or [])[:len(layers)] != layers
            or (raw["Config"].get("Labels") or {}).get("io.tokoai.ci.application.image") != production["Id"]):
        raise RuntimeError("Application test image must extend the exact reviewed production image")


def extract_evidence(archive_path, target):
    with tarfile.open(archive_path) as archive:
        members = archive.getmembers()
        if sum(m.size for m in members) > 67108864:
            raise RuntimeError("Evidence archive too large")
        for member in members:
            output_path = (target / member.name).resolve()
            if not member.isfile() or not output_path.is_relative_to(target.resolve()):
                raise RuntimeError("Unsafe evidence archive member")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with output_path.open("xb") as output:
                shutil.copyfileobj(archive.extractfile(member), output)


def export_dump(docker, container, source, target):
    """Docker cp cannot see tmpfs; bound a read through the owned server exec."""
    size = int(docker.call("exec", container, "stat", "-c", "%s", source))
    if not 0 < size <= 64 * 2**20:
        raise RuntimeError("Synthetic dump is empty or exceeds the evidence limit")
    with target.open("xb") as stream:
        result = subprocess.run([*docker.argv, "exec", container, "head", "-c", str(size + 1), source],
                                stdout=stream, stderr=subprocess.PIPE, timeout=90)
    if result.returncode or target.stat().st_size != size:
        raise RuntimeError("Synthetic dump export failed or changed size; evidence retained")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", default="desktop-linux")
    parser.add_argument("--candidate-state", type=Path, required=True)
    parser.add_argument("--client-image", required=True)
    parser.add_argument("--application-test-image", help="Immutable CI-only layer adding tools above the exact production candidate")
    parser.add_argument("--postgres-image", choices=sorted({POSTGRES_BASELINE, POSTGRES_CANDIDATE, PINS["postgres"]}), help="Verified immutable pin; new synthetic resources only")
    parser.add_argument("--postgres-candidate-state", type=Path, help="Owned source-verified non-root PostgreSQL candidate")
    parser.add_argument("--redis-image", choices=sorted({PINS["redis"], FIXED}), help="Reviewed cached Redis pin; new resources only")
    parser.add_argument("--redis-candidate-state", type=Path, help="Owned source-verified core-only Redis candidate")
    parser.add_argument("--test-selection", choices=["full", "redis", "postgres"], default="full")
    parser.add_argument("--resume-state", type=Path, help="Resume only this evaluation's private owned synthetic resources")
    parser.add_argument("--resume-from", choices=["tests", "worker", "backup", "restore", "client"], default="tests")
    args = parser.parse_args()
    if args.resume_from != "tests" and not args.resume_state:
        raise RuntimeError("Noninitial stages require an owned private resume state")
    if (args.postgres_image and args.postgres_candidate_state) or (args.redis_image and args.redis_candidate_state):
        raise RuntimeError("Choose a fixed pin or an owned candidate, never both")
    if sys_unsafe() or os.getenv("APP_ENV") != "test" or os.getenv("TOKOAI_SYNTHETIC_ONLY") != "1":
        raise RuntimeError("Explicit non-optimized synthetic Python3.12 required")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", args.client_image):
        raise RuntimeError("Client image requires immutable identity")
    budget(shutil.disk_usage(ROOT).free)
    docker = Docker(args.context)
    allocation_guard(docker)
    source, source_root, source_image = candidate(docker, args.candidate_state)
    if source["recipe"] != "backend.alpine" or source_image["Config"].get("User") != "10001:10001":
        raise RuntimeError("This evaluation requires the reviewed Alpine candidate")
    test_image = source["image"]
    if args.application_test_image:
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", args.application_test_image):
            raise RuntimeError("Application tests require an immutable CI image")
        application_test_image(json.loads(docker.call("image", "inspect", args.application_test_image))[0], source_image)
        test_image = args.application_test_image
    client_image(json.loads(docker.call("image", "inspect", args.client_image))[0])
    if args.postgres_candidate_state:
        pg_candidate, _, _ = service_candidate(docker, args.postgres_candidate_state, "postgres")
        args.postgres_image = pg_candidate["image"]
    else:
        args.postgres_image = args.postgres_image or PINS["postgres"]
    if args.redis_candidate_state:
        redis_candidate, _, _ = service_candidate(docker, args.redis_candidate_state, "redis")
        args.redis_image = redis_candidate["image"]
    else:
        args.redis_image = args.redis_image or PINS["redis"]
    for image in (args.postgres_image, args.redis_image):
        docker.call("image", "inspect", image)
    pg_image_id = json.loads(docker.call("image", "inspect", args.postgres_image))[0]["Id"]
    # Verify application and migration bytes against the candidate's actual context.
    for folder in ("app", "alembic"):
        for current in (ROOT / folder).rglob("*.py"):
            if current.relative_to(ROOT).as_posix().startswith(("app/static/", "app/var/")):
                continue
            frozen = source_root / "context" / current.relative_to(ROOT)
            if current.is_symlink() or not frozen.is_file() or current.read_bytes() != frozen.read_bytes():
                raise RuntimeError("Candidate application/migration source drift; no rebuild authorized")
    for name in ("requirements.txt", "requirements-bootstrap.txt"):
        if (ROOT / name).read_bytes() != (source_root / "context" / name).read_bytes():
            raise RuntimeError("Candidate dependency contract drift")
    if args.resume_state:
        path = args.resume_state.resolve()
        if path.name != "integration-state.json" or not path.is_relative_to(ROOT / ".venv"):
            raise RuntimeError("Resume requires a private integration state")
        state = json.loads(path.read_text())
        root, run = Path(state["root"]).resolve(), state["run"]
        prefix = "tokoai-b6-integration-" + run
        if (root != path.parent or not re.fullmatch(r"[0-9a-f]{32}", run) or state["prefix"] != prefix
                or state["volumes"] != [prefix + "-pg", prefix + "-redis"]
                or state["candidate_image"] != source["image"] or state["client_image"] != args.client_image
                or state.get("application_test_image", source["image"]) != test_image):
            raise RuntimeError("Resume identity mismatch")
        if state.get("redis_image", BASELINE) != args.redis_image or state.get("test_selection", "full") != args.test_selection:
            raise RuntimeError("Cannot change Redis image or test scope on a retained evaluation")
        postgres_scope(state, args.postgres_image, pg_image_id)
        for role in ("postgres", "redis"):
            owned(docker, state, state[role])
        if owned(docker, state, state["postgres"])["Image"] != pg_image_id:
            raise RuntimeError("Retained PostgreSQL container image drift")
        net = json.loads(docker.call("network", "inspect", state["network"]))[0]
        if not net["Internal"] or net["Name"] != prefix or net["Labels"].get(LABEL) != run:
            raise RuntimeError("Resume network mismatch")
        for volume in state["volumes"]:
            if json.loads(docker.call("volume", "inspect", volume))[0]["Labels"].get(LABEL) != run:
                raise RuntimeError("Resume volume mismatch")
        if args.resume_from in {"worker", "backup", "restore", "client"}:
            result = json.loads((Path(state["phase_evidence"]["alpine-tests"]) / "tests-summary.json").read_text())
            if result["exit_code"] or any(result[k] for k in ("failures", "errors", "skipped")):
                raise RuntimeError("Cannot reuse a failing regression result")
        if args.resume_from in {"backup", "restore", "client"}:
            failed = Path(state["phase_evidence"]["worker-recovered"]) / "integration-error-private.log"
            if not failed.is_file():
                raise RuntimeError("Independent backup continuation requires recorded recovery failure")
            state["redis_recovery_blocked"] = True
        if args.resume_from == "client":
            verified = json.loads((Path(state["phase_evidence"]["restore"]) / "restore-summary.json").read_text())
            if not verified["catalog_and_counts_match"] or not verified["negative_tenant_fk_and_one_shop_checks"]:
                raise RuntimeError("Cannot reuse an unsuccessful restore validation")
        context_root = root / ("retry-" + uuid.uuid4().hex)
        context_root.mkdir()
        inputs = context(context_root)
    else:
        root = private_directory()
        inputs = context(root)
        run = uuid.uuid4().hex
        prefix = "tokoai-b6-integration-" + run
        state = {"run": run, "prefix": prefix, "root": str(root), "volumes": [prefix + "-pg", prefix + "-redis"],
                 "candidate_image": source["image"], "client_image": args.client_image, "redis_image": args.redis_image,
                 "application_test_image": test_image,
                 "postgres_image": args.postgres_image, "postgres_image_id": pg_image_id,
                 "test_selection": args.test_selection, "runners": []}
    def save():
        persist_state(root / "integration-state.json", state)
    save()
    print("Integration evidence: " + str(root), flush=True)
    labels = ["--label", LABEL + "=" + run, "--label", "io.tokoai.synthetic.only=true"]
    safe = ["--restart=no", "--security-opt=no-new-privileges:true", "--log-driver=none", *labels]
    if args.resume_state:
        password, redis_password = (root / "pg-password").read_text(), (root / "redis-password").read_text()
    else:
        password, redis_password = secrets.token_urlsafe(48), secrets.token_urlsafe(48)
        (root / "pg-password").write_text(password)
        (root / "redis-password").write_text(redis_password)
        (root / "redis.conf").write_text("bind 127.0.0.1\nprotected-mode yes\ndir /data\nappendonly yes\nappendfsync everysec\nmaxmemory 64mb\nmaxmemory-policy noeviction\n" + app_acl("fixture", redis_password))
    def create(role, *options):
        state[role] = docker.call("create", "--name", prefix + "-" + role + "-" + str(len(state["runners"])), *safe, *options).decode().strip()
        save()
        owned(docker, state, state[role])
    def readiness():
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            proc = subprocess.run([*docker.argv, "exec", state["postgres"], "pg_isready", "-h", "127.0.0.1", "-U", "fixture_admin"], capture_output=True, timeout=10)
            if proc.returncode == 0:
                return
            time.sleep(1)
        raise RuntimeError("New PostgreSQL readiness timed out")
    def start_runner(image, name):
        allocation_guard(docker)
        create("runner", "--network", "container:" + state["postgres"], "--read-only", "--cap-drop=ALL", "--memory=1536m", "--pids-limit=192",
               "--tmpfs", "/tmp:rw,nosuid,nodev,mode=1777,size=1073741824", "--mount", "type=bind,src=" + str(inputs) + ",dst=/input,readonly",
               "--env-file", str(root / "runner.env"), image, "python", "-c", "import signal,sys,time; signal.signal(signal.SIGTERM,lambda *_:sys.exit(0)); time.sleep(10800)")
        state["runners"].append(state["runner"])
        save()
        docker.call("start", state["runner"])
        docker.call("exec", state["runner"], "python", "-c", "import shutil; shutil.copytree('/input','/tmp/evaluation'); from pathlib import Path; Path('/tmp/evaluation/.venv').mkdir(); Path('/tmp/media').mkdir()")
        state[name] = state["runner"]
        save()
    def phase(name, action):
        owned(docker, state, state["runner"])
        run_result = subprocess.run([*docker.argv, "exec", "-w", "/tmp/evaluation", state["runner"], "python", "scripts/ci/integration_inside.py", action], capture_output=True, timeout=1800)
        (root / (name + "-private.log")).write_bytes(run_result.stdout + run_result.stderr)
        print(json.dumps({"phase": name, "exit": run_result.returncode}), flush=True)
        target = root / (name + "-" + uuid.uuid4().hex)
        target.mkdir()
        # Docker archive/cp cannot see these tmpfs contents. Stream a bounded,
        # regular-file-only archive through exec; never extract links/devices.
        export = """import pathlib,sys,tarfile
base=pathlib.Path('/tmp/evaluation/.venv'); files=[p for p in base.rglob('*') if p.is_file()]
if any(p.is_symlink() or not p.resolve().is_relative_to(base) for p in files) or sum(p.stat().st_size for p in files)>67108864:raise RuntimeError('Unsafe evidence export')
with tarfile.open(fileobj=sys.stdout.buffer,mode='w|') as archive:
 for p in files:archive.add(p,arcname=p.relative_to(base).as_posix(),recursive=False)
"""
        archive_path = target / "evidence.tar"
        with archive_path.open("xb") as output:
            copied = subprocess.run([*docker.argv, "exec", state["runner"], "python", "-c", export], stdout=output, stderr=subprocess.PIPE, timeout=90)
        (target / "copy-private.log").write_bytes(copied.stderr)
        if copied.returncode:
            raise RuntimeError("Private evidence export failed")
        extract_evidence(archive_path, target)
        state.setdefault("phase_evidence", {})[name] = str(target)
        save()
        if run_result.returncode:
            raise RuntimeError("Integration phase failed; private evidence retained: " + name)
    try:
        allocation_guard(docker)
        names = set(docker.call("volume", "ls", "-q").decode().splitlines()) if not args.resume_state else set()
        if names.intersection(state["volumes"]):
            raise RuntimeError("New volume collision")
        for volume in ([] if args.resume_state else state["volumes"]):
            docker.call("volume", "create", *labels, volume)
            if json.loads(docker.call("volume", "inspect", volume))[0]["Labels"].get(LABEL) != run:
                raise RuntimeError("Volume ownership mismatch")
        if not args.resume_state and prefix in docker.call("network", "ls", "--format", "{{.Name}}").decode().splitlines():
            raise RuntimeError("Network collision")
        if not args.resume_state:
            state["network"] = docker.call("network", "create", "--internal", *labels, prefix).decode().strip()
        save()
        net = json.loads(docker.call("network", "inspect", state["network"]))[0]
        if not net["Internal"] or net["Labels"].get(LABEL) != run:
            raise RuntimeError("Network isolation failed")
        if not args.resume_state:
            pg_hardening = (["--user=70:70", "--read-only", "--cap-drop=ALL",
                             "--tmpfs", "/var/run/postgresql:rw,nosuid,nodev,uid=70,gid=70,mode=0770,size=16777216",
                             "--tmpfs", "/tmp:rw,nosuid,nodev,uid=70,gid=70,mode=0700,size=268435456"]
                            if args.postgres_candidate_state else [])
            create("postgres", *pg_hardening, "--network", prefix, "--network-alias", "postgres", "--memory=768m", "--pids-limit=128",
               "--mount", "type=volume,src=" + state["volumes"][0] + ",dst=/var/lib/postgresql/data",
               "--mount", "type=bind,src=" + str(root / "pg-password") + ",dst=/run/secrets/pg-password,readonly",
               "-e", "POSTGRES_USER=fixture_admin", "-e", "POSTGRES_DB=tokoai_payment_test", "-e", "POSTGRES_PASSWORD_FILE=/run/secrets/pg-password",
               "-e", "POSTGRES_INITDB_ARGS=--auth-host=scram-sha-256 --auth-local=scram-sha-256", args.postgres_image, "postgres", "-c", "max_wal_size=256MB", "-c", "min_wal_size=64MB")
            create("redis", "--network", "container:" + state["postgres"], "--user=999:1000", "--entrypoint=redis-server", "--read-only", "--cap-drop=ALL", "--memory=128m", "--mount", "type=volume,src=" + state["volumes"][1] + ",dst=/data",
               "--mount", "type=bind,src=" + str(root / "redis.conf") + ",dst=/run/redis.conf,readonly", args.redis_image, "/run/redis.conf")
        for role in ("postgres", "redis"):
            owned(docker, state, state[role])
            docker.call("start", state[role])
        readiness()
        ip = owned(docker, state, state["postgres"])["NetworkSettings"]["Networks"][prefix]["IPAddress"]
        pgurl = "postgresql+asyncpg://fixture_admin:" + password + "@postgres:5432/tokoai_fixture_test"
        redisurl = "redis://fixture:" + redis_password + "@127.0.0.1:6379/"
        env = dict(APP_ENV="test", TOKOAI_SYNTHETIC_ONLY="1", DATABASE_URL=pgurl, TOKOAI_TEST_POSTGRES_URL=pgurl.replace("@postgres:", "@127.0.0.1:").replace("/tokoai_fixture_test", "/tokoai_payment_test"),
                   REDIS_URL=redisurl + "0", TOKOAI_TEST_REDIS_URL=redisurl + "15", JWT_SECRET_KEY=secrets.token_urlsafe(48), TIKTOK_APP_SECRET=secrets.token_urlsafe(48),
                   OPS_METRICS_TOKEN=secrets.token_urlsafe(48), GEMINI_API_KEY="synthetic-disabled-not-a-provider-key", BAKONG_MERCHANT_ID="synthetic-no-bank", TIKTOK_ACCESS_TOKEN="",
                   UPLOAD_ROOT="/tmp/media", READINESS_REQUIRE_WORKER="true", FRONTEND_URL="http://localhost:3000", SESSION_COOKIE_SECURE="false", TOKOAI_KEEP_TEST_SCHEMAS="1",
                   TOKOAI_CI_NETWORK="1", TOKOAI_CI_PG_IP=ip, PYTHONPATH="/tmp/evaluation/scripts/ci:/app:/tmp/evaluation", PYTHONDONTWRITEBYTECODE="1", HTTP_PROXY="", HTTPS_PROXY="", ALL_PROXY="", NO_PROXY="*")
        env["TOKOAI_EXPECT_POSTGRES_VERSION"] = "16.16" if args.postgres_candidate_state or args.postgres_image == POSTGRES_CANDIDATE else "16.15"
        (root / "runner.env").write_text("".join(k + "=" + v + "\n" for k, v in env.items()))
        start_runner(test_image, "alpine_runner")
        validation = "validate-fixture" if args.resume_from in {"restore", "client"} else ("validate" if args.resume_state else "initialize")
        phase(validation, validation)
        if args.test_selection == "postgres" or args.postgres_candidate_state:
            phase("database-runtime", "database-runtime")
        if args.resume_from == "tests":
            phase("alpine-tests", {"redis": "redis-tests", "postgres": "postgres-tests"}.get(args.test_selection, "tests"))
        if args.resume_from not in {"backup", "restore", "client"}:
            phase("worker-before", "worker")
            # Only new Redis is interrupted; preserve data and retain pending marker.
            redis_only = {**state, "runner": None, "postgres": None}
            stop(docker, redis_only)
            if owned(docker, state, state["redis"])["State"]["ExitCode"] != 0:
                raise RuntimeError("Synthetic Redis shutdown failed")
            docker.call("start", state["redis"])
            phase("worker-recovered", "worker-recovered")
        if args.resume_from not in {"restore", "client"}:
            phase("fixture", "fixture")
        # PostgreSQL16 tools run inside the pinned PostgreSQL service, not Alpine.
        shell = 'export PGPASSWORD="$(cat /run/secrets/pg-password)"; '
        began = time.monotonic()
        archive = "integration-" + run + ".dump"
        pgcmd = ["exec", state["postgres"], "sh", "-c"]
        if args.resume_from not in {"restore", "client"}:
            docker.call(*pgcmd, shell + "pg_dump -h 127.0.0.1 -U fixture_admin -d tokoai_fixture_test -Fc --no-owner --no-acl -f /tmp/" + archive)
            docker.call("exec", state["postgres"], "pg_restore", "--list", "/tmp/" + archive)
            docker.call(*pgcmd, shell + "createdb -h 127.0.0.1 -U fixture_admin -T template0 tokoai_restore_integration_test")
            docker.call(*pgcmd, shell + "pg_restore -h 127.0.0.1 -U fixture_admin --dbname=tokoai_restore_integration_test --exit-on-error --no-owner --no-acl /tmp/" + archive)
            export_dump(docker, state["postgres"], "/tmp/" + archive, root / archive)
            with (root / archive).open("rb") as stream:
                checksum = hashlib.file_digest(stream, "sha256").hexdigest()
            (root / "backup-manifest.json").write_text(json.dumps({"format": "postgres-custom", "sha256": checksum, "file": archive, "synthetic_only": True, "backup_restore_seconds": round(time.monotonic() - began, 3)}, indent=2))
        else:
            manifest = json.loads((root / "backup-manifest.json").read_text())
            with (root / archive).open("rb") as stream:
                if manifest.get("sha256") != hashlib.file_digest(stream, "sha256").hexdigest():
                    raise RuntimeError("Retained synthetic archive checksum changed")
        if args.resume_from != "client":
            phase("restore", "restore")
        # Preserve every assertion: the two PostgreSQL-client tests execute on
        # the reviewed client CI image, all remaining tests on the Alpine runtime.
        stop(docker, {**state, "postgres": None, "redis": None})
        start_runner(args.client_image, "client_runner")
        phase("client-tests", "client-tests")
        state["complete"] = not state.get("redis_recovery_blocked", False)
        save()
        if not state["complete"]:
            raise RuntimeError("Independent phases finished; Redis recovery gate remains failing")
    finally:
        stop(docker, state)
        save()


def sys_unsafe():
    import sys
    return sys.flags.optimize or sys.version_info[:2] != (3, 12)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Integration failed: " + type(error).__name__ + "; private evidence retained")
        raise SystemExit(1) from None
