"""Fresh private Redis replay gate. Retain everything; never touch prior resources."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import uuid

from redis_policy import BASELINE, FIXED, app_acl, operator_acl
from runtime_policy import persist_state
from synthetic import Docker, LABEL, ROOT, owned, private_directory, stop
from candidate_scan import service_candidate

BACKEND = "sha256:029f88e1a2d44f5c5f9c4e14688dfbd21483267a5444116ccc430a93dfbbb4c1"


def reviewed_redis(raw):
    labels = raw["Config"].get("Labels") or {}
    run = labels.get(LABEL, "")
    recipe = ROOT / "docs/development/Dockerfile.redis-zlib.proposed"
    if (not re.fullmatch(r"[0-9a-f]{32}", run)
            or "tokoai-ci-" + run[:12] + "-redis:test" not in (raw.get("RepoTags") or [])
            or labels.get("io.tokoai.synthetic.only") != "true"
            or labels.get("io.tokoai.source.recipe.sha256") != hashlib.sha256(recipe.read_bytes()).hexdigest()
            or raw["Config"].get("User") != "999:1000"
            or raw["Config"].get("Entrypoint") != ["redis-server"]):
        raise RuntimeError("Replay requires the source-verified private Redis image")


def reviewed_backend(raw):
    labels = raw["Config"].get("Labels") or {}
    run = labels.get(LABEL, "")
    candidate = labels.get("io.tokoai.candidate.batch") == "6" and labels.get("io.tokoai.synthetic.only") == "true"
    ci_image = "tokoai-ci-" + run[:12] + "-backend:test" in (raw.get("RepoTags") or [])
    if raw["Config"].get("User") != "10001:10001" or not re.fullmatch(r"[0-9a-f]{32}", run) or not (candidate or ci_image):
        raise RuntimeError("Replay client image is not a reviewed non-root test image")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["baseline", "fixed"], required=True)
    parser.add_argument("--context", help="Explicit local context; hosted CI uses Docker's default")
    parser.add_argument("--backend-image", default=BACKEND, help="Immutable owned client image; CI reuses its freshly built backend")
    parser.add_argument("--candidate-state", type=Path, help="Source-verified patched Redis candidate, fixed case only")
    parser.add_argument("--redis-image", help="Immutable source-verified private CI Redis image, fixed case only")
    args = parser.parse_args()
    if sys.flags.optimize or os.getenv("APP_ENV") != "test" or os.getenv("TOKOAI_SYNTHETIC_ONLY") != "1":
        raise RuntimeError("Explicit synthetic mode required")
    if (args.candidate_state or args.redis_image) and args.case != "fixed":
        raise RuntimeError("A candidate cannot replace the historical baseline")
    if args.candidate_state and args.redis_image:
        raise RuntimeError("Choose one immutable Redis source")
    if shutil.disk_usage(ROOT).free - 2 * 2**30 < 30 * 2**30:
        raise RuntimeError("Replay allocation violates reserve")
    docker = Docker(args.context)
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", args.backend_image):
        raise RuntimeError("Immutable replay client identity required")
    reviewed_backend(json.loads(docker.call("image", "inspect", args.backend_image))[0])
    image = BASELINE if args.case == "baseline" else FIXED
    if args.candidate_state:
        state, _, _ = service_candidate(docker, args.candidate_state, "redis")
        image = state["image"]
    if args.redis_image:
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", args.redis_image):
            raise RuntimeError("Immutable private Redis identity required")
        reviewed_redis(json.loads(docker.call("image", "inspect", args.redis_image))[0])
        image = args.redis_image
    for ref in (image, args.backend_image):
        docker.call("image", "inspect", ref)
    root = private_directory()
    run = uuid.uuid4().hex
    prefix = "tokoai-b6-redis-" + run
    state = {"run": run, "root": str(root), "prefix": prefix, "volumes": [prefix + "-data"], "image": image, "case": args.case, "runners": []}
    def save():
        persist_state(root / "redis-state.json", state)
    save()
    print("Replay evidence: " + str(root), flush=True)
    inputs = root / "input"
    inputs.mkdir()
    for name in ("redis_replay_inside.py", "sitecustomize.py"):
        shutil.copyfile(ROOT / "scripts/ci" / name, inputs / name)
    password, ops_password = secrets.token_urlsafe(48), secrets.token_urlsafe(48)
    policy = app_acl("fixture", password)
    if args.case == "baseline":
        # Exact old fixture policy, in a NEW isolated server only.
        policy = "user default off\nuser fixture on >" + password + " ~* +@all\n"
    (root / "redis.conf").write_text("bind 127.0.0.1\nprotected-mode yes\ndir /data\nappendonly yes\nappendfsync everysec\nmaxmemory 64mb\nmaxmemory-policy noeviction\n" + policy + operator_acl(ops_password))
    (root / "runner.env").write_text("APP_ENV=test\nTOKOAI_SYNTHETIC_ONLY=1\nTOKOAI_CI_NETWORK=1\nTOKOAI_CI_PG_IP=127.0.0.1\nPYTHONPATH=/input:/app\nREDIS_URL=redis://fixture:" + password + "@127.0.0.1:6379/0\nOPS_REDIS_URL=redis://inspection:" + ops_password + "@127.0.0.1:6379/0\nPOLICY=" + ("restricted" if args.case == "fixed" else "baseline") + "\n")
    if os.name != "nt":
        (root / "redis.conf").chmod(0o444)
    labels = ["--label", LABEL + "=" + run, "--label", "io.tokoai.synthetic.only=true"]
    safe = ["--restart=no", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges:true", "--log-driver=none", *labels]
    try:
        if state["volumes"][0] in docker.call("volume", "ls", "-q").decode().splitlines():
            raise RuntimeError("New volume collision")
        docker.call("volume", "create", *labels, state["volumes"][0])
        if json.loads(docker.call("volume", "inspect", state["volumes"][0]))[0]["Labels"].get(LABEL) != run:
            raise RuntimeError("Volume ownership failed")
        core_only = ["--entrypoint=redis-server"] if args.case == "fixed" else []
        command = ["/run/redis.conf"] if args.case == "fixed" else ["redis-server", "/run/redis.conf"]
        state["redis"] = docker.call("create", "--name", prefix + "-redis", *safe, *core_only, "--network=none", "--user=999:1000", "--memory=128m", "--pids-limit=64",
                                     "--mount", "type=volume,src=" + state["volumes"][0] + ",dst=/data", "--mount", "type=bind,src=" + str(root / "redis.conf") + ",dst=/run/redis.conf,readonly",
                                     image, *command).decode().strip()
        save()
        owned(docker, state, state["redis"])
        docker.call("start", state["redis"])
        for phase in ("before", "after"):
            if phase == "after":
                stop(docker, {**state, "runner": None})
                if owned(docker, state, state["redis"])["State"]["ExitCode"] != 0:
                    raise RuntimeError("Normal Redis shutdown failed")
                docker.call("start", state["redis"])
            state["runner"] = docker.call("create", "--name", prefix + "-" + phase, *safe, "--network", "container:" + state["redis"], "--memory=512m", "--pids-limit=128",
                                          "--env-file", str(root / "runner.env"), "--mount", "type=bind,src=" + str(inputs) + ",dst=/input,readonly", args.backend_image, "python", "/input/redis_replay_inside.py", phase).decode().strip()
            state["runners"].append(state["runner"])
            save()
            owned(docker, state, state["runner"])
            result = subprocess.run([*docker.argv, "start", "--attach", state["runner"]], capture_output=True, timeout=90)
            (root / (phase + "-private.log")).write_bytes(result.stdout + result.stderr)
            lines = [line for line in result.stdout.decode().splitlines() if line.startswith("{")]
            summary = json.loads(lines[-1]) if lines else {"blocked": True, "no_summary": True}
            (root / (phase + "-summary.json")).write_text(json.dumps(summary, indent=2))
            print(json.dumps(summary), flush=True)
            if result.returncode:
                return 1
        return 0
    finally:
        stop(docker, state)
        save()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print("Replay gate failed: " + type(error).__name__ + "; evidence retained")
        raise SystemExit(1) from None
