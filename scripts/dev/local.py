"""One-command fresh synthetic preview. Never resumes originals or old data."""

import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/ci"))


def owned_session(raw):
    if not raw:
        raise ValueError("Provide the private session path printed at startup")
    path = Path(raw).resolve()
    if not path.is_relative_to((ROOT / ".venv").resolve()) or not path.name.startswith(
        "tokoai-ci-"
    ):
        raise ValueError("Expected the exact private session path printed at startup")
    receipt = json.loads((path / "local-dev.json").read_text(encoding="utf-8"))
    if receipt.get("kind") != "tokoai-fresh-local-preview-v2" or receipt.get(
        "root"
    ) != str(path):
        raise ValueError("Not a local-preview ownership receipt")
    return path


def stop_request(path):
    root = owned_session(path)
    marker = root / "owner-stop-request"
    if not marker.exists():
        marker.write_text("stop", encoding="utf-8")
    print(
        "Stop requested. The foreground launcher will close only its own preview and synthetic services; all data/evidence remain."
    )


def health(url):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(url, timeout=3) as response:
        return response.status == 200


def wait_health(url, processes, timeout=45):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        exited = next((p for p in processes if p.poll() is not None), None)
        if exited is not None:
            raise RuntimeError(
                f"Owned preview process exited. Private log: {getattr(exited, 'tokoai_log', 'see session logs')}"
            )
        try:
            if health(url):
                return
        except (OSError, ValueError):
            pass
        time.sleep(0.25)
    raise RuntimeError("Owned preview health check timed out; read private logs")


def start():
    from synthetic import private_directory

    free = shutil.disk_usage(ROOT).free
    if free - 8 * 1024**3 < 30 * 1024**3:
        raise RuntimeError(
            "Need8GiB forecast plus30GiB projected C: reserve. No cleanup will run."
        )
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", 3100)) == 0:
            raise RuntimeError(
                "Loopback port3100 is occupied. Close your own prior preview first; nothing was stopped."
            )
    pin = (ROOT / "frontend/.nvmrc").read_text().strip().removeprefix("v")
    nodes = list(
        (ROOT / ".venv").glob(f"node-v{pin}-isolated-*/node-v{pin}-win-x64/node.exe")
    )
    if not nodes or not (ROOT / "frontend/node_modules/next/dist/bin/next").is_file():
        raise RuntimeError(
            "Pinned cached Node or frontend dependencies are unavailable. No install/download will run."
        )
    node = nodes[0]
    if (
        subprocess.check_output([str(node), "--version"], text=True).strip()
        != "v" + pin
    ):
        raise RuntimeError("Cached Node does not match the project pin")
    root = private_directory()
    print(f"Private session: {root}", flush=True)
    print(
        "Preflight may wake Docker's existing BuildKit helper. Application images are cached; originals are never started.",
        flush=True,
    )
    logs = []
    children = []
    state = None
    relay = None
    frontend = None
    receipt = {
        "kind": "tokoai-fresh-local-preview-v2",
        "root": str(root),
        "status": "starting",
        "frontend_url": "http://127.0.0.1:3100",
        "credentials_printed": False,
    }

    def save():
        (root / "local-dev.json").write_text(
            json.dumps(receipt, indent=2), encoding="utf-8"
        )

    save()

    def launch(args, label, env=None, cwd=ROOT):
        log = (root / (label + ".log")).open("x", encoding="utf-8")
        logs.append(log)
        process = subprocess.Popen(
            args,
            cwd=cwd,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        process.tokoai_log = str(root / (label + ".log"))
        children.append(process)
        return process

    def run(args, label, **kwargs):
        process = launch(args, label, **kwargs)
        try:
            while process.poll() is None:
                time.sleep(0.25)
        except KeyboardInterrupt:
            print(
                "Finishing the active owned setup step before shutdown; no forced data-service termination.",
                flush=True,
            )
            (root / "owner-stop-request").write_text("stop", encoding="utf-8")
            while process.poll() is None:
                time.sleep(0.25)
        if process.returncode:
            raise RuntimeError(
                f"{label} failed. Private log: {root / (label + '.log')}"
            )
        if (root / "owner-stop-request").exists():
            raise KeyboardInterrupt()

    try:
        print(
            "Preparing fresh five-merchant database, Redis and worker fixtures…",
            flush=True,
        )
        run(
            [
                sys.executable,
                "-B",
                "-m",
                "scripts.pilot.runtime",
                "--root",
                str(root / "pilot"),
                "--keep-running",
            ],
            "provision",
        )
        state = root / "pilot/state.json"
        data = json.loads(state.read_text(encoding="utf-8"))
        if data.get("pilot_exit") != 0:
            raise RuntimeError("Synthetic workflow checks failed; evidence retained")
        run(
            [
                sys.executable,
                "-B",
                "-m",
                "scripts.pilot.runtime",
                "--http-api",
                str(state),
            ],
            "api-start",
        )
        data = json.loads(state.read_text(encoding="utf-8"))
        api = f"http://127.0.0.1:{data['http_port']}"
        relay = launch(
            [
                sys.executable,
                "-B",
                "-m",
                "scripts.pilot.http_proxy",
                "--state",
                str(state),
                "--stop-file",
                str(root / "pilot/relay-stop"),
                "--attempt",
                "1",
            ],
            "relay",
        )
        wait_health(api + "/health/ready", [relay])
        print(
            "API/database health passed. Starting the development frontend against this private API…",
            flush=True,
        )
        env = dict(
            os.environ,
            NEXT_PUBLIC_API_URL=api + "/api/v1",
            NEXT_TELEMETRY_DISABLED="1",
            PATH=str(node.parent) + os.pathsep + os.environ.get("PATH", ""),
        )
        frontend = launch(
            [
                str(node),
                str(ROOT / "frontend/node_modules/next/dist/bin/next"),
                "dev",
                "--hostname",
                "127.0.0.1",
                "--port",
                "3100",
            ],
            "frontend",
            env=env,
            cwd=ROOT / "frontend",
        )
        wait_health("http://127.0.0.1:3100/login", [frontend, relay])
        receipt.update(
            status="ready",
            state=str(state),
            api_health="passed",
            frontend_health="passed",
            frontend_pid=frontend.pid,
            relay_pid=relay.pid,
        )
        save()
        print("Ready: http://127.0.0.1:3100/login", flush=True)
        print(
            f"Synthetic demo accounts: open locally {root / 'pilot/results/pilot/merchant-state-private.json'}. Never share this credential file.",
            flush=True,
        )
        print(
            "Try Test assistant, Products & answers, Inbox and Orders. Preview is deterministic; live providers/Gemini are disabled.",
            flush=True,
        )
        print(
            f'Ctrl+C to stop, or in another terminal: .\\scripts\\dev\\start.ps1 -Stop -Session "{root}"',
            flush=True,
        )
        while not (root / "owner-stop-request").exists():
            if frontend.poll() is not None or relay.poll() is not None:
                raise RuntimeError("Owned preview exited; inspect retained logs")
            time.sleep(0.25)
    except KeyboardInterrupt:
        print("Stopping owned local preview…", flush=True)
    finally:
        # Node is an owned preview process. Data services use their existing
        # verified normal-signal shutdown; no prune/remove/restart operation.
        if frontend and frontend.poll() is None:
            try:
                if os.name == "nt":
                    # next dev owns a child server. Target this still-live Popen
                    # tree by PID, never a process name or unrelated listener.
                    subprocess.run(
                        ["taskkill", "/PID", str(frontend.pid), "/T", "/F"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        check=False,
                    )
                else:
                    frontend.terminate()
                frontend.wait(timeout=15)
            except (OSError, subprocess.SubprocessError) as error:
                receipt["frontend_shutdown_error"] = type(error).__name__
        if relay and relay.poll() is None:
            try:
                (root / "pilot/relay-stop").write_text("stop", encoding="utf-8")
                relay.wait(timeout=30)
            except (OSError, subprocess.SubprocessError) as error:
                receipt["relay_shutdown_error"] = type(error).__name__
        # Provisioning can fail after creating resources; use only this new state.
        state = root / "pilot/state.json"
        if state.exists():
            stopped = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "scripts.pilot.runtime",
                    "--stop",
                    str(state),
                ],
                cwd=ROOT,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            receipt["data_shutdown_exit"] = stopped.returncode
        for log in logs:
            log.close()
        with socket.socket() as probe:
            receipt["frontend_port_closed"] = probe.connect_ex(("127.0.0.1", 3100)) != 0
        receipt["status"] = (
            "stopped"
            if receipt.get("data_shutdown_exit", 0) == 0
            and receipt["frontend_port_closed"]
            and not receipt.get("frontend_shutdown_error")
            and not receipt.get("relay_shutdown_error")
            else "stop_needs_review"
        )
        save()
        print(
            f"Preview status: {receipt['status']}; data and evidence retained at {root}",
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=["start", "stop"], default="start", nargs="?"
    )
    parser.add_argument("--session")
    args = parser.parse_args()
    try:
        if args.command == "stop":
            stop_request(args.session)
        else:
            start()
    except (OSError, ValueError, RuntimeError) as error:
        raise SystemExit(str(error)) from None
