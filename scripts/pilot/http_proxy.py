"""Loopback transport relay to the real owned HTTP API over docker exec.

Docker Desktop does not publish ports from the retained internal networks.
This relay preserves that isolation, and forwards real HTTP without mocking it.
No data port, external route, credential copy or host setting is required.
"""

import argparse
import base64
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import threading
import time

from scripts.pilot.runtime import ci_tools, owned_http

BRIDGE = r"""
import base64,json,sys,httpx
with httpx.Client(base_url='http://127.0.0.1:8080',trust_env=False,timeout=25) as client:
 for line in sys.stdin:
  try:
   value=json.loads(line)
   client.cookies.clear()  # Session authority belongs only to this request's browser.
   response=client.request(value['method'],value['path'],headers=value['headers'],content=base64.b64decode(value['body']))
   result={'status':response.status_code,'headers':list(response.headers.multi_items()),'body':base64.b64encode(response.content).decode()}
  except Exception:
   result={'status':502,'headers':[['Content-Type','application/json']],'body':base64.b64encode(b'{"detail":"Owned synthetic API transport unavailable"}').decode()}
  print(json.dumps(result),flush=True)
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--stop-file", type=Path, required=True)
    parser.add_argument("--attempt", default="1")
    args = parser.parse_args()
    state = json.loads(args.state.read_text())
    root = Path(state["root"]).resolve()
    assert args.stop_file.resolve().is_relative_to(root) and not args.stop_file.exists()
    Docker, *_rest = ci_tools()
    docker = Docker("desktop-linux")
    assert owned_http(docker, state)["State"]["Running"]
    lock = threading.Lock()
    assert args.attempt.isdigit()
    with (root / ("http-relay-" + args.attempt + "-private.log")).open("xb") as errors:
        child = subprocess.Popen(
            [
                *docker.argv,
                "exec",
                "-i",
                state["api"],
                "python",
                "-B",
                "-u",
                "-c",
                BRIDGE,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=errors,
            text=True,
            encoding="utf-8",
        )

        class Handler(BaseHTTPRequestHandler):
            def relay(self):
                if not self.path.startswith(
                    ("/api/v1/", "/health/", "/internal/metrics")
                ) or self.path.startswith("//"):
                    self.send_error(404)
                    return
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 <= size <= 6 * 1024 * 1024:
                    self.send_error(413)
                    return
                headers = {
                    k: v
                    for k, v in self.headers.items()
                    if k.lower()
                    not in {
                        "host",
                        "connection",
                        "content-length",
                        "transfer-encoding",
                        "accept-encoding",
                    }
                }
                headers["Accept-Encoding"] = "identity"
                value = {
                    "method": self.command,
                    "path": self.path,
                    "headers": headers,
                    "body": base64.b64encode(self.rfile.read(size)).decode(),
                }
                try:
                    with lock:
                        child.stdin.write(json.dumps(value) + "\n")
                        child.stdin.flush()
                        line = child.stdout.readline()
                    result = json.loads(line)
                    body = base64.b64decode(result["body"])
                    self.send_response(result["status"])
                    for key, value in result["headers"]:
                        if key.lower() not in {
                            "content-length",
                            "transfer-encoding",
                            "connection",
                            "content-encoding",
                        }:
                            self.send_header(key, value)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except OSError:
                    return

            do_GET = relay
            do_POST = relay
            do_PUT = relay
            do_PATCH = relay
            do_DELETE = relay
            do_OPTIONS = relay

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", state["http_port"]), Handler)

        def stop():
            while not args.stop_file.exists():
                time.sleep(0.2)
            server.shutdown()

        threading.Thread(target=stop, daemon=True).start()
        try:
            server.serve_forever(poll_interval=0.2)
        finally:
            server.server_close()
            child.stdin.close()
            child.wait(timeout=15)
            (root / ("http-relay-stopped-" + args.attempt + ".json")).write_text(
                json.dumps(
                    {
                        "graceful_stop": True,
                        "docker_exec_exit": child.returncode,
                        "no_application_mock": True,
                        "session_cookie_jar_disabled": True,
                    }
                )
            )


if __name__ == "__main__":
    main()
