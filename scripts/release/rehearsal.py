"""Owned cached client tooling; never install clients into the application image."""

import argparse
import json
from pathlib import Path

from scripts.pilot.runtime import ROOT, ci_tools

CLIENT_IMAGE = "sha256:3bb26645d1f7c1b26f53b39b6b34c822b0e22b21a5701baa6dcc18aa581a15f5"


def migration_postgres(path):
    import secrets
    import shutil

    state = state_from(path)
    if state.get("normally_stopped") or state.get("migration_postgres"):
        raise ValueError("New active migration fixture required")
    root = Path(state["root"])
    if shutil.disk_usage(root).free - 2 * 2**30 < 30 * 2**30:
        raise RuntimeError("Migration fixture exceeds projected reserve")
    Docker, _, owned, _, LABEL, *_ = ci_tools()
    docker = Docker("desktop-linux")
    owned(docker, state, state["postgres"])
    password = secrets.token_urlsafe(48)
    (root / "migration-password").write_text(password, encoding="utf-8")
    name = "tokoai-batch10-" + state["run"][:12] + "-migration-pg"
    labels = [
        "--label",
        LABEL + "=" + state["run"],
        "--label",
        "io.tokoai.batch=10",
        "--label",
        "io.tokoai.synthetic.only=true",
    ]
    volume = name + "-data"
    if volume in docker.call("volume", "ls", "-q").decode().split():
        raise ValueError("New volume collision")
    docker.call("volume", "create", *labels, volume)
    state["volumes"].append(volume)
    state["migration_postgres"] = (
        docker.call(
            "create",
            "--name",
            name,
            *labels,
            "--restart=no",
            "--user=70:70",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--log-driver=none",
            "--memory=512m",
            "--pids-limit=128",
            "--network",
            "container:" + state["postgres"],
            "--tmpfs",
            "/tmp:rw,nosuid,nodev,uid=70,gid=70,size=134217728",
            "--tmpfs",
            "/var/run/postgresql:rw,nosuid,nodev,uid=70,gid=70,size=16777216",
            "--mount",
            "type=volume,src=" + volume + ",dst=/var/lib/postgresql/data",
            "--mount",
            "type=bind,src="
            + str(root / "migration-password")
            + ",dst=/run/secrets/pg-password,readonly",
            "-e",
            "POSTGRES_USER=fixture_admin",
            "-e",
            "POSTGRES_DB=tokoai_payment_test",
            "-e",
            "POSTGRES_PASSWORD_FILE=/run/secrets/pg-password",
            "-e",
            "POSTGRES_INITDB_ARGS=--auth-host=scram-sha-256 --auth-local=scram-sha-256",
            state["images"]["postgres"],
            "postgres",
            "-p",
            "5433",
            "-c",
            "max_wal_size=128MB",
            "-c",
            "min_wal_size=32MB",
        )
        .decode()
        .strip()
    )
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    owned(docker, state, state["migration_postgres"])
    docker.call("start", state["migration_postgres"])
    (root / "migration-tests.env").write_text(
        "TOKOAI_TEST_POSTGRES_URL=postgresql+asyncpg://fixture_admin:"
        + password
        + "@127.0.0.1:5433/tokoai_payment_test\n",
        encoding="utf-8",
    )
    return state


def state_from(path):
    path = path.resolve()
    if not path.is_relative_to(ROOT / ".venv") or path.name != "state.json":
        raise ValueError("New private release state required")
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("batch") != 10 or Path(state["root"]).resolve() != path.parent:
        raise ValueError("Batch10 owned scope required")
    return state


def clients(path):
    state = state_from(path)
    if state.get("normally_stopped") or state.get("clients"):
        raise ValueError("Only a fresh active release fixture can add client tooling")
    Docker, _, owned, _, LABEL, _, allocation_guard, client_image = ci_tools()
    docker = Docker("desktop-linux")
    allocation_guard(docker)
    owned(docker, state, state["postgres"])
    raw = json.loads(docker.call("image", "inspect", CLIENT_IMAGE))[0]
    client_image(raw)
    if (
        raw["Config"]["Labels"].get("io.tokoai.ci.application.image")
        != "sha256:3bb3fa47cd1adb17138e06b7fce6789653773975dfa150379d16c90de89fa009"
    ):
        raise ValueError("Unexpected cached client base")
    root = Path(state["root"])
    wait = "import signal,sys;signal.signal(signal.SIGTERM,lambda *a:sys.exit(0));signal.pause()"
    state["clients"] = (
        docker.call(
            "create",
            "--name",
            "tokoai-batch10-" + state["run"][:12] + "-clients",
            "--label",
            LABEL + "=" + state["run"],
            "--label",
            "io.tokoai.synthetic.only=true",
            "--label",
            "io.tokoai.batch=10",
            "--restart=no",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--log-driver=none",
            "--memory=1536m",
            "--pids-limit=192",
            "--network",
            "container:" + state["postgres"],
            "--tmpfs",
            "/tmp:rw,nosuid,nodev,mode=1777,size=1073741824",
            "--mount",
            "type=bind,src=" + state["source"] + ",dst=/source,readonly",
            "--mount",
            "type=bind,src=" + str(root / "results") + ",dst=/app/.venv",
            "--env-file",
            str(root / "runner.env"),
            "--workdir",
            "/source",
            CLIENT_IMAGE,
            "python",
            "-B",
            "-c",
            wait,
        )
        .decode()
        .strip()
    )
    state["client_image"] = CLIENT_IMAGE
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    owned(docker, state, state["clients"])
    docker.call("start", state["clients"])
    return state


def stop_clients(path):
    state = state_from(path)
    if state.get("clients"):
        Docker, _, _, stop, *_ = ci_tools()
        isolated = dict(
            state,
            runner=state["clients"],
            redis=None,
            postgres=state.get("migration_postgres"),
        )
        stop(Docker("desktop-linux"), isolated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--stop-clients", action="store_true")
    args = parser.parse_args()
    if args.stop_clients:
        stop_clients(args.state)
    else:
        clients(args.state)
