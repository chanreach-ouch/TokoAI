"""Serve only a verified frontend candidate with no network, ports or data mounts."""
import argparse
import json
from pathlib import Path
import subprocess
import time
import uuid

from candidate_scan import candidate
from synthetic import Docker, LABEL, owned, private_directory, stop


def verify_security(raw):
    host = raw["HostConfig"]
    options = host.get("SecurityOpt") or []
    if (not host["ReadonlyRootfs"] or host["NetworkMode"] != "none" or host["CapDrop"] != ["ALL"]
            or not any(v in {"no-new-privileges", "no-new-privileges:true"} for v in options)):
        raise RuntimeError("Unexpected frontend isolation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", default="desktop-linux")
    parser.add_argument("--state", type=Path, required=True)
    args = parser.parse_args()
    docker = Docker(args.context)
    source, _, raw = candidate(docker, args.state)
    if source["recipe"] != "frontend.runtime" or raw["Config"]["User"] not in {"node", "1000", "1000:1000"}:
        raise RuntimeError("Only the non-root reviewed frontend runtime is allowed")
    root = private_directory()
    run = uuid.uuid4().hex
    state = {"root": str(root), "run": run, "volumes": []}
    cid = docker.call("create", "--name", "tokoai-b6-frontend-probe-" + run, "--label", LABEL + "=" + run,
                      "--label", "io.tokoai.synthetic.only=true", "--restart=no", "--network=none", "--read-only",
                      "--cap-drop=ALL", "--security-opt=no-new-privileges:true", "--memory=512m", "--log-driver=none",
                      "--tmpfs", "/tmp:rw,nosuid,nodev,size=67108864", "--tmpfs", "/app/.next/cache:rw,nosuid,nodev,uid=1000,gid=1000,mode=0700,size=67108864",
                      source["image"]).decode().strip()
    state["runner"] = cid
    (root / "frontend-state.json").write_text(json.dumps(state, indent=2))
    try:
        raw = owned(docker, state, cid)
        verify_security(raw)
        docker.call("start", cid)
        script = "(async()=>{const r=await fetch('http://127.0.0.1:3000/login');if(process.version!=='v24.22.3'||process.getuid()!==1000||r.status!==200)process.exit(1);console.log(JSON.stringify({node:process.version,uid:process.getuid(),login_status:r.status}))})().catch(()=>process.exit(1))"
        deadline = time.monotonic() + 45
        while True:
            result = subprocess.run([*docker.argv, "exec", cid, "node", "-e", script], capture_output=True, timeout=10)
            if result.returncode == 0:
                break
            if time.monotonic() > deadline:
                raise RuntimeError("Frontend candidate did not become ready")
            time.sleep(1)
        summary = {"image": source["image"], **json.loads(result.stdout), "network": "none", "published_ports": False,
                   "read_only": True, "cap_drop_all": True, "no_new_privileges": True}
        (root / "summary.json").write_text(json.dumps(summary, indent=2))
        print(json.dumps(summary), flush=True)
    finally:
        stop(docker, state)


if __name__ == "__main__":
    main()
