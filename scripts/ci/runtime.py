"""Full disposable application rehearsal; no existing project or data is reused."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

from synthetic import Docker, ROOT, PINS, context, private_directory
from runtime_policy import current_containers, load_state, persist_state, require_local_images, verify_container


def require_capacity(phase):
    # Full builds need the post-incident 30 GiB reserve, including saved states.
    # Do not prevent normal shutdown when the disk is already exhausted.
    minimum = 30 if phase in {"prepare", "build", "all"} else 12
    if phase != "stop" and shutil.disk_usage(ROOT).free < minimum * 2**30:
        raise RuntimeError(f"At least {minimum} GiB free is required before runtime validation; stop remains available")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context")
    parser.add_argument("--scan", action="store_true", help="Fail on runtime image HIGH/CRITICAL or embedded secrets")
    parser.add_argument("--phase", choices=["prepare", "build", "start", "probe", "recover", "resume", "stop", "all"], default="all")
    parser.add_argument("--state", type=Path, help="Only an existing private rehearsal state")
    args = parser.parse_args()
    if os.environ.get("APP_ENV") != "test" or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1" or sys.flags.optimize:
        raise RuntimeError("Rehearsal requires explicit non-optimized synthetic test mode")
    # Resuming a saved state must not bypass the pre-allocation storage floor.
    # Shutdown remains available even when capacity is critically low.
    require_capacity(args.phase)
    docker = Docker(args.context)
    if args.state:
        path, state = load_state(args.state, ROOT)
        root = Path(state["root"]).resolve()
    else:
        if args.phase not in {"prepare", "all"}:
            raise RuntimeError("New rehearsal needs prepare/all and 30 GiB free")
        root = private_directory()
        path = root / "runtime-state.json"
        state = {"root": str(root), "project": "tokoai-ci-compose-" + uuid.uuid4().hex}
        target = context(root)
        # Frontend/build inputs only; never copy .env, dependencies or old evidence.
        names = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT).decode().split("\0")
        for name in names + ["Dockerfile.frontend", "docker-compose.yml", "compose.ci.yml", "ops/redis.conf", ".dockerignore"]:
            if not name or (not name.startswith("frontend/") and name not in {"Dockerfile.frontend", "docker-compose.yml", "compose.ci.yml", "ops/redis.conf", ".dockerignore"}):
                continue
            source = ROOT / name
            if source.is_symlink() or not source.resolve().is_relative_to(ROOT) or source.name.startswith(".env"):
                raise RuntimeError("Unsafe runtime build source")
            destination = target / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
        env = {**os.environ, "APP_ENV": "test", "TOKOAI_SYNTHETIC_ONLY": "1"}
        prepared = subprocess.run([sys.executable, str(ROOT / "scripts/prepare_infra_test.py")], cwd=root, env=env, capture_output=True, check=True)
        state["secrets"] = str((root / prepared.stdout.decode().strip()).resolve())
        # Pin test data images; bind no application/data host ports.
        (target / "runtime-pins.yml").write_text("services:\n  postgres:\n    image: " + state["project"] + "-postgres\n  redis:\n    image: " + state["project"] + "-redis\n")
        print("Private rehearsal state: " + str(path), flush=True)
    def save():
        if args.phase != "stop":
            persist_state(path, state)

    save()
    target = root / "context"
    environment = {**os.environ, "APP_ENV": "test", "TOKOAI_SYNTHETIC_ONLY": "1", "TOKOAI_SECRETS_DIR": state["secrets"], "POSTGRES_USER": "postgres", "POSTGRES_DB": "tokoai_payment_test", "FRONTEND_URL": "http://localhost:3000", "NEXT_PUBLIC_API_URL": "http://localhost:8000/api/v1", "SESSION_COOKIE_SECURE": "false", "REDIS_MAXMEMORY_BYTES": "67108864", "REDIS_CONTAINER_MEMORY": "128m", "TOKOAI_POSTGRES_IMAGE": state["project"] + "-postgres", "TOKOAI_REDIS_IMAGE": state["project"] + "-redis"}
    base = [*docker.argv, "compose", "--project-name", state["project"], "--env-file", str(Path(state["secrets"]) / "compose.env"), "-f", "docker-compose.yml", "-f", "compose.ci.yml", "-f", "runtime-pins.yml"]

    def compose(*argv, timeout=120, log=None):
        run = subprocess.run([*base, *argv], cwd=target, env=environment, capture_output=True, timeout=timeout)
        if log:
            destination = root / log
            if destination.exists():
                index = 1
                while (root / (log + ".previous-" + str(index))).exists():
                    index += 1
                shutil.copyfile(destination, root / (log + ".previous-" + str(index)))
            destination.write_bytes(run.stdout + run.stderr)
        if run.returncode:
            raise RuntimeError("Private Compose operation failed; inspect protected evidence")
        return run.stdout

    from compose_policy import validate
    configuration = json.loads(compose("config", "--format", "json"))
    validate(configuration)

    def ids(persist=True):
        current = current_containers(docker, state, lambda role: compose("ps", "-aq", role))
        if persist:
            save()
        return current

    def shutdown():
        # Recovery signals must remain possible when no state/log allocation fits.
        current = ids(persist=False)
        for role in ("frontend", "backend", "worker", "redis", "postgres"):
            if role not in current:
                continue
            cid = current[role]["Id"]
            raw = verify_container(docker.inspect(cid), state["project"], role, state["secrets"], cid, root)
            if not raw["State"]["Running"]:
                continue
            docker.call("kill", "--signal=" + ("SIGINT" if role == "postgres" else "SIGTERM"), cid)
            deadline = time.monotonic() + 330
            while docker.inspect(cid)["State"]["Running"]:
                if time.monotonic() > deadline:
                    raise RuntimeError("Normal shutdown timeout; no force was applied")
                time.sleep(0.5)

    phases = ["build", "start", "probe", "recover", "stop"] if args.phase == "all" else [args.phase]
    try:
        for phase in phases:
            require_capacity(phase)
            if phase == "build":
                # Network acquisition belongs only to the explicit build phase.
                compose("build", "postgres", "redis", timeout=1800, log="data-build-private.log")
                require_capacity("build")
                compose("build", timeout=1800, log="build-private.log")
            elif phase == "start":
                if state.get("initialized"):
                    raise RuntimeError("Fresh initialization is one-shot")
                require_local_images(docker, configuration)
                compose("up", "--no-build", "--pull", "never", "-d", "--wait", "postgres", "redis", timeout=180, log="data-start.log")
                compose("run", "--pull", "never", "--rm", "--no-deps", "backend", "python", "-m", "app.ops.bootstrap_test", timeout=120, log="bootstrap.log")
                state["initialized"] = True
                save()
                compose("up", "--no-build", "--pull", "never", "-d", "--wait", "--wait-timeout", "180", timeout=240, log="application-start.log")
                ids()
            elif phase == "resume":
                if not state.get("initialized"):
                    raise RuntimeError("Resume requires this already-initialized disposable project")
                require_local_images(docker, configuration)
                ids()
                compose("up", "--no-build", "--pull", "never", "-d", "--wait", "--wait-timeout", "180", timeout=240, log="resume-start.log")
                ids()
            elif phase in {"probe", "recover"}:
                ids()
                if phase == "recover":
                    require_local_images(docker, configuration)
                    shutdown()
                    compose("up", "--no-build", "--pull", "never", "-d", "--wait", "--wait-timeout", "180", timeout=240, log="recovery-start.log")
                    ids()
                code = (ROOT / "scripts/ci/runtime_probe.py").read_bytes()
                run = subprocess.run([*docker.argv, "exec", "-i", state["backend"], "python", "-", phase], input=code, capture_output=True, timeout=180)
                (root / (phase + "-private.log")).write_bytes(run.stdout + run.stderr)
                if run.returncode:
                    raise RuntimeError("Runtime probe failed; private diagnostics retained")
                summary = json.loads(run.stdout)
                (root / (phase + "-summary.json")).write_text(json.dumps(summary, indent=2))
                print(json.dumps(summary), flush=True)
            elif phase == "stop":
                shutdown()
        if args.scan:
            command = [sys.executable, str(ROOT / "scripts/ci/image_scan.py"), "--state", str(path)]
            if args.context:
                command += ["--context", args.context]
            subprocess.run(command, check=True)
    except BaseException:
        shutdown()
        raise
    finally:
        failing = sys.exc_info()[0] is not None
        try:
            save()
        except OSError:
            if not failing:
                raise
            print("Rehearsal metadata could not be saved; previous state retained", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Runtime rehearsal failed: " + type(error).__name__ + "; private diagnostics retained", file=sys.stderr)
        raise SystemExit(1) from None
