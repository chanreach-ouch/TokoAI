"""Fresh cached-image pilot resources only; no Compose, old env, build or pull.

Use an already private evidence directory as --root. Retain every resource.
"""

import argparse
import base64
import json
import ipaddress
import os
from pathlib import Path
import secrets
import socket
import shutil
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/ci"))


def ci_tools():
    from synthetic import Docker, context, owned, stop, LABEL
    from redis_policy import app_acl
    from integration import allocation_guard, client_image

    return Docker, context, owned, stop, LABEL, app_acl, allocation_guard, client_image


IMAGES = {
    "runner": "sha256:d6caf66cc13bc7d668e05a29145212ea215d6f7467dd67f5cb3a0586cd5a3517",
    "postgres": "sha256:ca09e8f9d64114c2eb0a454b6946849f85aacd7abba12849924a698c00fff597",
    "redis": "sha256:cadcd1bab92fad78c8303b8301bdce1452c73ae1f0af9cd9794c253d85957b10",
}


def unused_subnet(networks, routes):
    allocated = [
        ipaddress.ip_network(value, strict=False)
        for value in [*networks, *routes]
        if ":" not in value and value != "0.0.0.0/0"
    ]
    for candidate in ipaddress.ip_network("10.253.0.0/16").subnets(new_prefix=28):
        if not any(candidate.overlaps(existing) for existing in allocated):
            return str(candidate)
    raise RuntimeError(
        "No verified unused pilot subnet; existing networks remain protected"
    )


def private_subnet(docker):
    ids = docker.call("network", "ls", "-q").decode().split()
    rows = json.loads(docker.call("network", "inspect", *ids)) if ids else []
    allocated = [
        config["Subnet"]
        for row in rows
        for config in (row["IPAM"].get("Config") or [])
        if config.get("Subnet")
    ]
    if os.name == "nt":
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                "Get-NetRoute -AddressFamily IPv4 | Select-Object -ExpandProperty DestinationPrefix | ConvertTo-Json",
            ],
            capture_output=True,
            check=True,
            timeout=20,
        )
        routes = json.loads(result.stdout)
    else:
        result = subprocess.run(
            ["ip", "-json", "-4", "route"], capture_output=True, check=True, timeout=10
        )
        routes = [
            row["dst"]
            for row in json.loads(result.stdout)
            if row.get("dst") and row["dst"] != "default"
        ]
    return unused_subnet(allocated, routes)


def launch(root, *, keep_running=False, batch=9):
    if batch not in {9, 10}:
        raise ValueError("Only explicitly authorized synthetic pilot/release batches are supported")
    Docker, context, owned, stop, LABEL, app_acl, allocation_guard, client_image = (
        ci_tools()
    )
    root = root.resolve()
    assert root.is_relative_to((ROOT / ".venv").resolve()) and not root.exists()
    assert shutil.disk_usage(ROOT).free - 8 * 2**30 >= 30 * 2**30
    docker = Docker("desktop-linux")
    allocation_guard(docker)
    subnet = private_subnet(docker)
    for image in IMAGES.values():
        docker.call("image", "inspect", image)
    client_image(json.loads(docker.call("image", "inspect", IMAGES["runner"]))[0])
    root.mkdir()
    results = root / "results"
    results.mkdir()
    source = context(root)
    run = uuid.uuid4().hex
    prefix = f"tokoai-batch{batch}-" + run[:12]
    state = {
        "batch": batch,
        "run": run,
        "root": str(root),
        "volumes": [prefix + "-pg", prefix + "-redis"],
        "images": IMAGES,
        "source": str(source),
        "loopback_http_only": False,
        "private_subnet": subnet,
    }

    def save():
        (root / "state.json").write_text(json.dumps(state, indent=2))

    labels = [
        "--label",
        LABEL + "=" + run,
        "--label",
        "io.tokoai.synthetic.only=true",
        "--label",
        f"io.tokoai.batch={batch}",
    ]
    safe = [
        "--restart=no",
        "--security-opt=no-new-privileges:true",
        "--log-driver=none",
        *labels,
    ]
    try:
        state["network"] = (
            docker.call(
                "network",
                "create",
                "--internal",
                "--subnet",
                subnet,
                *labels,
                prefix + "-private",
            )
            .decode()
            .strip()
        )
        state["network_name"] = prefix + "-private"
        save()
        for volume in state["volumes"]:
            assert (
                volume
                not in docker.call("volume", "ls", "--format", "{{.Name}}")
                .decode()
                .splitlines()
            )
            docker.call("volume", "create", *labels, volume)
        password = secrets.token_urlsafe(48)
        redis_password = secrets.token_urlsafe(48)
        (root / "pg-password").write_text(password)
        (root / "redis.conf").write_text(
            "bind 0.0.0.0\nprotected-mode yes\ndir /data\nappendonly yes\nappendfsync everysec\nmaxmemory 64mb\nmaxmemory-policy noeviction\n"
            + app_acl("fixture_user", redis_password)
        )
        state["postgres"] = (
            docker.call(
                "create",
                "--name",
                prefix + "-postgres",
                *safe,
                "--user=70:70",
                "--read-only",
                "--cap-drop=ALL",
                "--tmpfs",
                "/tmp:rw,nosuid,nodev,uid=70,gid=70,size=268435456",
                "--tmpfs",
                "/var/run/postgresql:rw,nosuid,nodev,uid=70,gid=70,size=16777216",
                "--network",
                prefix + "-private",
                "--network-alias",
                "postgres",
                "--memory=512m",
                "--pids-limit=128",
                "--mount",
                "type=volume,src="
                + state["volumes"][0]
                + ",dst=/var/lib/postgresql/data",
                "--mount",
                "type=bind,src="
                + str(root / "pg-password")
                + ",dst=/run/secrets/pg-password,readonly",
                "-e",
                "POSTGRES_USER=fixture_admin",
                "-e",
                "POSTGRES_DB=tokoai_payment_test",
                "-e",
                "POSTGRES_PASSWORD_FILE=/run/secrets/pg-password",
                "-e",
                "POSTGRES_INITDB_ARGS=--auth-host=scram-sha-256 --auth-local=scram-sha-256",
                IMAGES["postgres"],
                "postgres",
                "-c",
                "max_wal_size=256MB",
                "-c",
                "min_wal_size=64MB",
                "-c",
                "shared_buffers=64MB",
            )
            .decode()
            .strip()
        )
        save()
        state["redis"] = (
            docker.call(
                "create",
                "--name",
                prefix + "-redis",
                *safe,
                "--network",
                "container:" + state["postgres"],
                "--user=999:1000",
                "--read-only",
                "--cap-drop=ALL",
                "--memory=128m",
                "--mount",
                "type=volume,src=" + state["volumes"][1] + ",dst=/data",
                "--mount",
                "type=bind,src="
                + str(root / "redis.conf")
                + ",dst=/run/redis.conf,readonly",
                "--entrypoint",
                "redis-server",
                IMAGES["redis"],
                "/run/redis.conf",
            )
            .decode()
            .strip()
        )
        save()
        for role in ["postgres", "redis"]:
            owned(docker, state, state[role])
            docker.call("start", state[role])
        deadline = time.monotonic() + 60
        while subprocess.run(
            [
                *docker.argv,
                "exec",
                state["postgres"],
                "pg_isready",
                "-h",
                "127.0.0.1",
                "-U",
                "fixture_admin",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).returncode:
            if time.monotonic() > deadline:
                raise RuntimeError("New pilot PG readiness timed out")
            time.sleep(0.25)
        ip = owned(docker, state, state["postgres"])["NetworkSettings"]["Networks"][
            prefix + "-private"
        ]["IPAddress"]
        pg = (
            "postgresql+asyncpg://fixture_admin:"
            + password
            + "@postgres:5432/tokoai_payment_test"
        )
        redis = "redis://fixture_user:" + redis_password + "@127.0.0.1:6379/"
        env = {
            "APP_ENV": "test",
            "TOKOAI_SYNTHETIC_ONLY": "1",
            "TOKOAI_PILOT_RUN": run,
            "DATABASE_URL": pg,
            "TOKOAI_TEST_POSTGRES_URL": pg.replace("@postgres:", "@127.0.0.1:"),
            "REDIS_URL": redis + "0",
            "TOKOAI_TEST_REDIS_URL": redis + "15",
            "JWT_SECRET_KEY": secrets.token_urlsafe(48),
            "TIKTOK_APP_SECRET": secrets.token_urlsafe(48),
            "OPS_METRICS_TOKEN": secrets.token_urlsafe(48),
            "MESSAGING_ACTIVE_KEY": "pilot",
            "MESSAGING_CREDENTIAL_KEYS": json.dumps(
                {"pilot": base64.urlsafe_b64encode(os.urandom(32)).decode()}
            ),
            "GEMINI_API_KEY": "synthetic-only-no-provider-key",
            "BAKONG_MERCHANT_ID": "synthetic-no-bank",
            "UPLOAD_ROOT": "/app/.venv/media",
            "TOKOAI_KEEP_TEST_SCHEMAS": "1",
            "TOKOAI_CI_NETWORK": "1",
            "TOKOAI_CI_PG_IP": ip,
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPATH": "/source/scripts/ci:/source:/source/tests",
            "HTTP_PROXY": "",
            "HTTPS_PROXY": "",
            "ALL_PROXY": "",
            "NO_PROXY": "*",
            "READINESS_REQUIRE_WORKER": "false",
            "FRONTEND_URL": "http://127.0.0.1:3100",
        }
        (root / "runner.env").write_text(
            "".join(k + "=" + v + "\n" for k, v in env.items())
        )
        wait = "import signal,sys,time;signal.signal(signal.SIGTERM,lambda *a:sys.exit(0));signal.pause()"
        state["runner"] = (
            docker.call(
                "create",
                "--name",
                prefix + "-runner",
                *safe,
                "--network",
                "container:" + state["postgres"],
                "--read-only",
                "--cap-drop=ALL",
                "--memory=1536m",
                "--pids-limit=192",
                "--tmpfs",
                "/tmp:rw,nosuid,nodev,mode=1777,size=1073741824",
                "--mount",
                "type=bind,src=" + str(source) + ",dst=/source,readonly",
                "--mount",
                "type=bind,src=" + str(results) + ",dst=/app/.venv",
                "--env-file",
                str(root / "runner.env"),
                "--workdir",
                "/source",
                IMAGES["runner"],
                "python",
                "-B",
                "-c",
                wait,
            )
            .decode()
            .strip()
        )
        save()
        owned(docker, state, state["runner"])
        docker.call("start", state["runner"])
        for module, filename, args in [
            ("scripts.pilot.initialize", "initialize-private.log", []),
            (
                "scripts.pilot.execute",
                "pilot-private.log",
                ["--output", "/app/.venv/pilot"],
            ),
        ]:
            with (root / filename).open("xb") as log:
                result = subprocess.run(
                    [
                        *docker.argv,
                        "exec",
                        state["runner"],
                        "python",
                        "-B",
                        "-m",
                        module,
                        *args,
                    ],
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=1000,
                )
            if module.endswith("initialize"):
                state["initialize_exit"] = result.returncode
                if result.returncode:
                    raise RuntimeError(
                        "Fresh migration initialization failed; private log retained"
                    )
            else:
                state["pilot_exit"] = result.returncode
            save()
        summary = results / "pilot/summary.json"
        if summary.exists():
            print(summary.read_text(), flush=True)
        else:
            print("Pilot failed before summary; private evidence retained", flush=True)
        if keep_running:
            state["retained_running_for_browser"] = True
            save()
            return state
    finally:
        if not keep_running or "pilot_exit" not in state:
            stop(docker, state)
            state["normally_stopped"] = True
            save()
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--stop", type=Path)
    parser.add_argument("--keep-running", action="store_true")
    parser.add_argument("--http-api", type=Path)
    args = parser.parse_args()
    if args.http_api:
        create_http_api(args.http_api)
        return
    if args.stop:
        Docker, _context, _owned, stop, *_rest = ci_tools()
        state = json.loads(args.stop.read_text())
        stop_http_api(Docker("desktop-linux"), state)
        stop(Docker("desktop-linux"), state)
        state["normally_stopped"] = True
        args.stop.write_text(json.dumps(state, indent=2))
        return
    if not args.root:
        parser.error("--root is required")
    launch(args.root, keep_running=args.keep_running)


def owned_http(docker, state, *, identity=None, port=None):
    raw = docker.inspect(identity or state["api"])
    assert raw["Config"]["Labels"].get("io.tokoai.ci.run") == state["run"]
    assert (
        raw["HostConfig"]["RestartPolicy"]["Name"] == "no"
        and raw["HostConfig"]["ReadonlyRootfs"]
        and not raw["HostConfig"]["Privileged"]
    )
    assert raw["HostConfig"]["PortBindings"] == {
        "8080/tcp": [
            {"HostIp": "127.0.0.1", "HostPort": str(port or state["http_port"])}
        ]
    }
    assert list(raw["NetworkSettings"]["Networks"]) == [state["network_name"]]
    for mount in raw["Mounts"]:
        assert mount["Type"] == "bind" and mount["Destination"] in {
            "/source",
            "/app/.venv",
        }
        source = mount["Source"].replace("/run/desktop/mnt/host/c/", "C:/")
        assert Path(source).resolve().is_relative_to(Path(state["root"]).resolve())
        if mount["Destination"] == "/source":
            assert mount["RW"] is False
    return raw


def create_http_api(state_path):
    Docker, _context, owned, _stop, LABEL, *_rest = ci_tools()
    state = json.loads(state_path.read_text())
    docker = Docker("desktop-linux")
    assert not state.get("normally_stopped")
    if state.get("api"):
        prior = owned_http(docker, state)
        assert not prior["State"]["Running"], "Existing owned API is still running"
        state.setdefault("api_history", []).append(
            {
                "id": state.pop("api"),
                "port": state["http_port"],
                "exit_code": prior["State"]["ExitCode"],
            }
        )
    root = Path(state["root"]).resolve()
    assert root.is_relative_to((ROOT / ".venv").resolve())
    for role in ["postgres", "redis", "runner"]:
        assert owned(docker, state, state[role])["State"]["Running"]
    with socket.socket() as probe:
        if state.get("http_port"):
            assert probe.connect_ex(("127.0.0.1", state["http_port"])) != 0, (
                "Stop the owned loopback relay first"
            )
            port = state["http_port"]
        else:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
    env = (
        (root / "runner.env").read_text().replace("@127.0.0.1:6379/", "@postgres:6379/")
    )
    attempt = len(state.get("api_history", [])) + 1
    env += "TOKOAI_PILOT_HTTP_ATTEMPT=" + str(attempt) + "\n"
    entry = root / "results" / ("server-http-" + str(attempt) + ".py")
    entry.write_bytes((ROOT / "scripts/pilot/server.py").read_bytes())
    (root / "api.env").write_text(env)
    state["http_port"] = port
    state["loopback_http_only"] = True
    state["api"] = (
        docker.call(
            "create",
            "--name",
            "tokoai-batch9-" + state["run"][:12] + "-api-" + str(attempt),
            "--label",
            LABEL + "=" + state["run"],
            "--label",
            "io.tokoai.synthetic.only=true",
            "--label",
            "io.tokoai.batch=9",
            "--restart=no",
            "--security-opt=no-new-privileges:true",
            "--log-driver=none",
            "--network",
            state["network_name"],
            "--publish",
            f"127.0.0.1:{port}:8080/tcp",
            "--read-only",
            "--cap-drop=ALL",
            "--memory=768m",
            "--pids-limit=128",
            "--tmpfs",
            "/tmp:rw,nosuid,nodev,mode=1777,size=268435456",
            "--mount",
            "type=bind,src=" + state["source"] + ",dst=/source,readonly",
            "--mount",
            "type=bind,src=" + str(root / "results") + ",dst=/app/.venv",
            "--env-file",
            str(root / "api.env"),
            "--workdir",
            "/source",
            state["images"]["runner"],
            "python",
            "-B",
            "/app/.venv/" + entry.name,
        )
        .decode()
        .strip()
    )
    state_path.write_text(json.dumps(state, indent=2))
    owned_http(docker, state)
    docker.call("start", state["api"])
    print(
        json.dumps(
            {
                "api_url": f"http://127.0.0.1:{port}",
                "data_ports_published": False,
                "external_mocks_only": True,
            }
        ),
        flush=True,
    )


def stop_http_api(docker, state):
    if not state.get("api"):
        return
    raw = owned_http(docker, state)
    if raw["State"]["Running"]:
        docker.call("kill", "--signal=SIGTERM", state["api"])
        deadline = time.monotonic() + 60
        while owned_http(docker, state)["State"]["Running"]:
            if time.monotonic() > deadline:
                raise RuntimeError("Owned API normal stop timed out; no force applied")
            time.sleep(0.25)


if __name__ == "__main__":
    main()
