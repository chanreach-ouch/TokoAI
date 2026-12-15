"""Create NEW private synthetic Docker resources; never use Compose or local .env.

Local and GitHub-hosted runners use the same entry point. State/evidence is kept
under a private, uniquely named .venv directory. No database ports are published.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

from redis_policy import app_acl

ROOT = Path(__file__).resolve().parents[2]
LABEL = "io.tokoai.ci.run"
PINS = json.loads((ROOT / "scripts/ci/pins.json").read_text())


class Docker:
    def __init__(self, context=None):
        self.argv = ["docker"] + (["--context", context] if context else [])
        context_args = ["docker", "context", "inspect"] + ([context] if context else [])
        current = subprocess.run(context_args, capture_output=True, check=True, timeout=15)
        endpoint = json.loads(current.stdout)[0]["Endpoints"]["docker"]["Host"]
        for value in (endpoint, os.environ.get("DOCKER_HOST", endpoint)):
            if not value.startswith(("unix://", "npipe://")):
                raise RuntimeError("Synthetic CI requires a local Docker endpoint")

    def call(self, *args, timeout=60):
        run = subprocess.run([*self.argv, *args], capture_output=True, timeout=timeout)
        if run.returncode:
            raise RuntimeError("Scoped synthetic Docker operation failed; details withheld")
        return run.stdout

    def inspect(self, container):
        return json.loads(self.call("inspect", container))[0]


def private_directory():
    (ROOT / ".venv").mkdir(exist_ok=True)
    path = Path(tempfile.mkdtemp(prefix="tokoai-ci-", dir=ROOT / ".venv"))
    if os.name == "nt":
        # Change only the newly created directory; use SID objects, not name mapping.
        script = """param([string]$Target)
$acl = New-Object System.Security.AccessControl.DirectorySecurity
$acl.SetAccessRuleProtection($true,$false)
foreach($sid in @([System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value,'S-1-5-18','S-1-5-32-544')) {
 $id=New-Object System.Security.Principal.SecurityIdentifier($sid)
 $rule=New-Object System.Security.AccessControl.FileSystemAccessRule($id,'FullControl','ContainerInherit,ObjectInherit','None','Allow')
 $acl.AddAccessRule($rule)
}
Set-Acl -LiteralPath $Target -AclObject $acl
if(-not (Get-Acl -LiteralPath $Target).AreAccessRulesProtected){throw 'Private ACL verification failed'}
"""
        helper = path / "private-acl.ps1"
        helper.write_text(script)
        run = subprocess.run(["powershell.exe", "-NoProfile", "-File", str(helper), "-Target", str(path)], capture_output=True)
        if run.returncode:
            raise RuntimeError("Private synthetic directory ACL failed before writing secrets")
    else:
        path.chmod(0o700)
        assert path.stat().st_mode & 0o077 == 0
    return path


def context(path):
    """An allowlist, rather than the repository directory, is the build context."""
    target = path / "context"
    target.mkdir()
    names = ["Dockerfile.backend", "Dockerfile.ci", "Dockerfile.frontend", "frontend/.nvmrc", "frontend/package.json", "frontend/package-lock.json", "requirements.txt", "requirements-bootstrap.txt", "alembic.ini", "pytest.ini", "simulate_tiktok_chat.py", "recreate_db.py", "local_fix_db.py", "app/core/logging.json", "ops/alerts.yml", "ops/prometheus.proposed.yml", "ops/tls/nginx.conf.template", "scripts/create_admin.py", "scripts/prepare_infra_test.py", "scripts/ci/pins.json", ".github/workflows/ci.yml"]
    names += [p.relative_to(ROOT).as_posix() for folder in ("app", "alembic", "tests", "scripts/ci", "scripts/ops", "scripts/ai_quality", "scripts/pilot", "scripts/release", "scripts/dev") for p in (ROOT / folder).rglob("*.py") if not p.relative_to(ROOT).as_posix().startswith(("app/static/", "app/var/"))]
    names += [p.relative_to(ROOT).as_posix() for p in (ROOT/'tests/fixtures/ai_quality').glob('*.json')]
    names += [p.relative_to(ROOT).as_posix() for p in (ROOT/'scripts/pilot/fixtures').glob('*.json')]
    names += [p.relative_to(ROOT).as_posix() for p in (ROOT/'scripts/ai_quality').glob('*.json')]
    names += ["Dockerfile", "docker-compose.yml", "compose.ci.yml", "docs/development/redis-production-adoption.patch", "docs/development/alpine-production-adoption.patch", "docs/development/batch7-ci-alpine-adoption.patch", "docs/development/batch8-ci-alpine-adoption.patch"]
    names += ["ops/alerts.test.yml"]
    names += ["docs/development/postgres-production-adoption.patch"]
    names += ["docs/development/batch9-ci-alpine-adoption.patch"]
    names += ["docs/development/batch10-ci-alpine-adoption.patch"]
    names += ["scripts/ci/candidates/Dockerfile.postgres.alpine", "docs/development/Dockerfile.redis-zlib.proposed"]
    names += ["ops/production.env.example", "ops/release/compose.proposed.yml"]
    names += [f"docs/development/batch{batch}-acceptance.json" for batch in range(6, 10)]
    names += ["docs/development/release-blockers.json", "docs/development/release-readiness.md"]
    names += [p.relative_to(ROOT).as_posix() for p in (ROOT / "docs/operations").glob("*.md")]
    manifest = {}
    for name in sorted(set(names)):
        source = ROOT / name
        if source.is_symlink() or not source.resolve().is_relative_to(ROOT):
            raise RuntimeError("Build allowlist contains an unsafe source path")
        payload = source.read_bytes()
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
        manifest[name] = hashlib.sha256(payload).hexdigest()
    # The current env.py exclusively uses generated settings; no static legacy URL.
    import configparser
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(target / "alembic.ini")
    ini.remove_option("alembic", "sqlalchemy.url")
    with (target / "alembic.ini").open("w") as stream:
        ini.write(stream)
    (path / "source-manifest.json").write_text(json.dumps(manifest, indent=2))
    return target


def owned(docker, state, container):
    raw = docker.inspect(container)
    assert raw["Config"]["Labels"][LABEL] == state["run"]
    assert raw["HostConfig"]["RestartPolicy"]["Name"] == "no"
    assert not raw["HostConfig"]["Privileged"] and not raw["HostConfig"].get("PortBindings")
    for mount in raw["Mounts"]:
        assert mount.get("Name") not in {"tokoai_postgres_data", "tokoai_redis_data"}
        assert "docker.sock" not in mount["Destination"]
        if mount["Type"] == "volume":
            assert mount["Name"] in state["volumes"]
        elif mount["Type"] == "bind":
            source = mount["Source"].replace("/run/desktop/mnt/host/c/", "C:/")
            assert Path(source).resolve().is_relative_to(Path(state["root"]).resolve())
    return raw


def stop(docker, state):
    # Normal signals, no deadline that can automatically fall back to SIGKILL.
    for role, signal in (("runner", "SIGTERM"), ("redis", "SIGTERM"), ("postgres", "SIGINT")):
        cid = state.get(role)
        if not cid:
            continue
        raw = owned(docker, state, cid)
        if not raw["State"]["Running"]:
            continue
        docker.call("kill", "--signal=" + signal, cid)
        deadline = time.monotonic() + 300
        while owned(docker, state, cid)["State"]["Running"]:
            if time.monotonic() > deadline:
                raise RuntimeError("Synthetic normal shutdown timed out; no force applied")
            time.sleep(0.5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", help="Explicit local Docker context; hosted CI uses default")
    args = parser.parse_args()
    os.chdir(ROOT)
    if sys.flags.optimize or sys.version_info[:2] != (3, 12):
        raise SystemExit("Synthetic orchestrator requires Python 3.12")
    if shutil.disk_usage(ROOT).free - 10 * 2**30 < 30 * 2**30:
        raise SystemExit("Disposable build/test forecast requires 10 GiB plus a 30 GiB reserve")
    docker = Docker(args.context)
    root = private_directory()
    results = root / "results"
    results.mkdir()
    # The private 0700 parent protects access; the bind-mounted child must permit UID 10001.
    if os.name != "nt":
        results.chmod(0o777)
    run_id = uuid.uuid4().hex
    prefix = "tokoai-ci-" + run_id[:12]
    state = {"run": run_id, "prefix": prefix, "volumes": [prefix + "-pgdata", prefix + "-redisdata"], "root": str(root)}
    state_path = root / "state.json"

    def save():
        state_path.write_text(json.dumps(state, indent=2))

    labels = ["--label", LABEL + "=" + run_id, "--label", "io.tokoai.synthetic.only=true"]
    save()
    print("Synthetic run: " + prefix + "; private evidence: " + str(root), flush=True)
    try:
        assert prefix + "-private" not in docker.call("network", "ls", "--format", "{{.Name}}").decode().splitlines()
        build_context = context(root)
        # Build fresh private data images from the reviewed immutable recipes.
        for role, recipe in (("postgres", "scripts/ci/candidates/Dockerfile.postgres.alpine"), ("redis", "docs/development/Dockerfile.redis-zlib.proposed")):
            with (root / ("build-" + role + ".log")).open("wb") as log:
                built = subprocess.run([*docker.argv, "build", "--label", LABEL + "=" + run_id,
                    "--label", "io.tokoai.synthetic.only=true", "--label", "io.tokoai.source.recipe.sha256=" + hashlib.sha256((build_context / recipe).read_bytes()).hexdigest(),
                    "-t", prefix + "-" + role + ":test", "-f", str(build_context / recipe), str(build_context)], stdout=log, stderr=subprocess.STDOUT)
            if built.returncode:
                raise RuntimeError("Synthetic data image build failed; private evidence retained")
        for name, recipe, extra in (("backend", "Dockerfile.backend", []), ("tests", "Dockerfile.ci", ["--target", "tests", "--build-arg", "BACKEND_IMAGE=" + prefix + "-backend:test", "--build-arg", "PG_IMAGE=" + prefix + "-postgres:test"]), ("clients", "Dockerfile.ci", ["--target", "pgclients", "--build-arg", "BACKEND_IMAGE=" + prefix + "-backend:test", "--build-arg", "PG_IMAGE=" + prefix + "-postgres:test"])):
            with (root / ("build-" + name + ".log")).open("wb") as log:
                run = subprocess.run([*docker.argv, "build", "--label", LABEL + "=" + run_id, "-t", prefix + "-" + name + ":test", "-f", str(build_context / recipe), *extra, str(build_context)], stdout=log, stderr=subprocess.STDOUT)
            if run.returncode:
                raise RuntimeError("Synthetic image build failed; private build log retained")
        # Mandatory persistence regression, using our built client image rather
        # than a workstation-only tag or a second dependency installation.
        backend_id = json.loads(docker.call("image", "inspect", prefix + "-backend:test"))[0]["Id"]
        replay_args = [sys.executable, str(ROOT / "scripts/ci/redis_replay.py"), "--case", "fixed", "--backend-image", backend_id, "--redis-image", json.loads(docker.call("image", "inspect", prefix + "-redis:test"))[0]["Id"]]
        if args.context:
            replay_args += ["--context", args.context]
        with (root / "redis-replay-private.log").open("wb") as log:
            replay = subprocess.run(replay_args, env={**os.environ, "APP_ENV": "test", "TOKOAI_SYNTHETIC_ONLY": "1"}, stdout=log, stderr=subprocess.STDOUT, timeout=300)
        if replay.returncode:
            raise RuntimeError("Mandatory Redis transaction/ARQ replay gate failed")
        state["network"] = docker.call("network", "create", "--internal", *labels, prefix + "-private").decode().strip()
        network = json.loads(docker.call("network", "inspect", state["network"]))[0]
        assert network["Internal"] and network["Labels"][LABEL] == run_id
        for name in state["volumes"]:
            assert name not in docker.call("volume", "ls", "--format", "{{.Name}}").decode().splitlines()
            docker.call("volume", "create", *labels, name)
            assert json.loads(docker.call("volume", "inspect", name))[0]["Labels"][LABEL] == run_id
        password, redis_password = secrets.token_urlsafe(48), secrets.token_urlsafe(48)
        (root / "pg-password").write_text(password)
        (root / "redis.conf").write_text("bind 0.0.0.0\nprotected-mode yes\ndir /data\nappendonly yes\nappendfsync everysec\nmaxmemory 64mb\nmaxmemory-policy noeviction\n" + app_acl("fixture_user", redis_password))
        for name in ("pg-password", "redis.conf"):
            if os.name != "nt":
                (root / name).chmod(0o444)
        safe = ["--restart=no", "--security-opt=no-new-privileges:true", "--log-driver=none", *labels]
        state["postgres"] = docker.call("create", "--name", prefix + "-postgres", *safe, "--user=70:70", "--read-only", "--cap-drop=ALL", "--tmpfs", "/var/run/postgresql:rw,nosuid,nodev,uid=70,gid=70,mode=0770,size=16777216", "--tmpfs", "/tmp:rw,nosuid,nodev,uid=70,gid=70,mode=0700,size=268435456", "--network", prefix + "-private", "--network-alias", "postgres", "--memory=512m", "--pids-limit=128", "--mount", "type=volume,src=" + state["volumes"][0] + ",dst=/var/lib/postgresql/data", "--mount", "type=bind,src=" + str(root / "pg-password") + ",dst=/run/secrets/pg-password,readonly", "-e", "POSTGRES_USER=fixture_admin", "-e", "POSTGRES_DB=tokoai_payment_test", "-e", "POSTGRES_PASSWORD_FILE=/run/secrets/pg-password", "-e", "POSTGRES_INITDB_ARGS=--auth-host=scram-sha-256 --auth-local=scram-sha-256", prefix + "-postgres:test", "postgres", "-c", "max_wal_size=256MB", "-c", "min_wal_size=64MB", "-c", "shared_buffers=64MB").decode().strip()
        save()
        state["redis"] = docker.call("create", "--name", prefix + "-redis", *safe, "--network", "container:" + state["postgres"], "--user=999:1000", "--entrypoint=redis-server", "--read-only", "--cap-drop=ALL", "--memory=128m", "--mount", "type=volume,src=" + state["volumes"][1] + ",dst=/data", "--mount", "type=bind,src=" + str(root / "redis.conf") + ",dst=/run/redis.conf,readonly", prefix + "-redis:test", "/run/redis.conf").decode().strip()
        save()
        for role in ("postgres", "redis"):
            owned(docker, state, state[role])
            docker.call("start", state[role])
        deadline = time.monotonic() + 90
        while subprocess.run([*docker.argv, "exec", state["postgres"], "pg_isready", "-h", "127.0.0.1", "-U", "fixture_admin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            if time.monotonic() > deadline:
                raise RuntimeError("Fresh PostgreSQL readiness timed out")
            time.sleep(1)
        pg = owned(docker, state, state["postgres"])
        ip = pg["NetworkSettings"]["Networks"][prefix + "-private"]["IPAddress"]
        pgurl = "postgresql+asyncpg://fixture_admin:" + password + "@postgres:5432/tokoai_payment_test"
        redisurl = "redis://fixture_user:" + redis_password + "@127.0.0.1:6379/"
        env = {"APP_ENV": "test", "TOKOAI_SYNTHETIC_ONLY": "1", "DATABASE_URL": pgurl, "TOKOAI_TEST_POSTGRES_URL": pgurl.replace("@postgres:", "@127.0.0.1:"), "REDIS_URL": redisurl + "0", "TOKOAI_TEST_REDIS_URL": redisurl + "15", "JWT_SECRET_KEY": secrets.token_urlsafe(48), "TIKTOK_APP_SECRET": secrets.token_urlsafe(48), "OPS_METRICS_TOKEN": secrets.token_urlsafe(48), "TIKTOK_ACCESS_TOKEN": "", "GEMINI_API_KEY": "synthetic-not-a-provider-key-" + run_id, "BAKONG_MERCHANT_ID": "synthetic-no-bank-" + run_id, "UPLOAD_ROOT": "/tmp/media", "FRONTEND_URL": "http://localhost:3000", "SESSION_COOKIE_SECURE": "false", "READINESS_REQUIRE_WORKER": "false", "TOKOAI_KEEP_TEST_SCHEMAS": "1", "TOKOAI_CI_NETWORK": "1", "TOKOAI_CI_PG_IP": ip, "HTTP_PROXY": "", "HTTPS_PROXY": "", "ALL_PROXY": "", "NO_PROXY": "*"}
        env_path = root / "runner.env"
        env_path.write_text("".join(k + "=" + v + "\n" for k, v in env.items()))
        if os.name != "nt":
            env_path.chmod(0o600)
        state["runner"] = docker.call("create", "--name", prefix + "-runner", *safe, "--network", "container:" + state["postgres"], "--read-only", "--cap-drop=ALL", "--memory=1g", "--pids-limit=128", "--tmpfs", "/tmp:rw,nosuid,nodev,mode=1777,size=268435456", "--mount", "type=bind,src=" + str(results) + ",dst=/app/.venv", "--env-file", str(env_path), prefix + "-tests:test").decode().strip()
        save()
        owned(docker, state, state["runner"])
        run = subprocess.run([*docker.argv, "start", "--attach", state["runner"]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (root / "runner-private.log").write_bytes(run.stdout)
        summary_path = results / "summary.json"
        if summary_path.exists():
            summary = json.loads(summary_path.read_text())
            print(json.dumps({k: summary[k] for k in ("head", "tests", "failures", "errors", "skipped", "pytest_exit_code")}))
        state["exit_code"] = run.returncode
        save()
        if run.returncode:
            return run.returncode
        # A stopped first runner cannot leave a stale signal target while the
        # isolated glibc client runner tests the same newly created server.
        if owned(docker, state, state["runner"])["State"]["Running"]:
            raise RuntimeError("Application test runner did not exit")
        client_results = root / "client-results"
        client_results.mkdir()
        if os.name != "nt":
            client_results.chmod(0o777)
        state["application_runner"] = state["runner"]
        state["runner"] = docker.call("create", "--name", prefix + "-client-runner", *safe, "--network", "container:" + state["postgres"], "--read-only", "--cap-drop=ALL", "--memory=1g", "--pids-limit=128", "--tmpfs", "/tmp:rw,nosuid,nodev,mode=1777,size=268435456", "--mount", "type=bind,src=" + str(client_results) + ",dst=/app/.venv", "--env-file", str(env_path), prefix + "-clients:test").decode().strip()
        save()
        owned(docker, state, state["runner"])
        client_run = subprocess.run([*docker.argv, "start", "--attach", state["runner"]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (root / "client-runner-private.log").write_bytes(client_run.stdout)
        state["exit_code"] = client_run.returncode
        save()
        return client_run.returncode
    finally:
        stop(docker, state)
        save()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print("Synthetic validation failed: " + type(error).__name__ + "; inspect private run directory", file=sys.stderr)
        raise SystemExit(1) from None
