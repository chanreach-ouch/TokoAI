"""Small test-only source layer over an exact cached backend; no adoption/pull/install."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from scripts.pilot.runtime import ci_tools
from scripts.release.rehearsal import state_from

BASE = "sha256:3bb3fa47cd1adb17138e06b7fce6789653773975dfa150379d16c90de89fa009"


def package(state_path, attempt=1):
    state = state_from(state_path)
    if state.get("normally_stopped") or not 1 <= attempt <= 10:
        raise ValueError("New active owned artifact attempt required")
    root = Path(state["root"])
    if shutil.disk_usage(root).free - 4 * 2**30 < 30 * 2**30:
        raise RuntimeError("Artifact packaging must preserve projected reserve")
    Docker, _, owned, _, LABEL, _, allocation_guard, _ = ci_tools()
    docker = Docker("desktop-linux")
    allocation_guard(docker)
    owned(docker, state, state["postgres"])
    base = json.loads(docker.call("image", "inspect", BASE))[0]
    tags = base.get("RepoTags") or []
    if len(tags) != 1 or base["Config"].get("User") != "10001:10001":
        raise RuntimeError("Cached backend identity/user changed")
    artifact = root / (
        "source-artifact" if attempt == 1 else f"source-artifact-{attempt}"
    )
    artifact.mkdir()
    source = Path(state["source"])
    hashes = {}
    for folder in ["app", "alembic"]:
        for path in (source / folder).rglob("*"):
            if path.is_file() and path.suffix in {".py", ".json"}:
                name = path.relative_to(source).as_posix()
                if path.is_symlink() or not path.resolve().is_relative_to(root):
                    raise ValueError("Unsafe artifact input")
                target = artifact / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(path.read_bytes())
                hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (artifact / "alembic.ini").write_bytes((source / "alembic.ini").read_bytes())
    hashes["alembic.ini"] = hashlib.sha256(
        (artifact / "alembic.ini").read_bytes()
    ).hexdigest()
    recipe = (
        "FROM "
        + tags[0]
        + "\nCOPY --chown=10001:10001 app /app/app\nCOPY --chown=10001:10001 alembic /app/alembic\nCOPY --chown=10001:10001 alembic.ini /app/alembic.ini\nUSER 10001:10001\n"
    )
    (artifact / "Dockerfile").write_text(recipe, encoding="utf-8")
    (artifact / "source-manifest.json").write_text(
        json.dumps(hashes, indent=2), encoding="utf-8"
    )
    tag = (
        "tokoai-batch10-"
        + state["run"][:12]
        + (":source-candidate" if attempt == 1 else f":source-candidate-{attempt}")
    )
    with (artifact / "build-private.log").open("xb") as log:
        build = subprocess.run(
            [
                *docker.argv,
                "build",
                "--pull=false",
                "--network=none",
                "--label",
                LABEL + "=" + state["run"],
                "--label",
                "io.tokoai.batch=10",
                "--label",
                "io.tokoai.synthetic.only=true",
                "-t",
                tag,
                str(artifact),
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=180,
        )
    if build.returncode:
        raise RuntimeError("Bounded cached-only packaging failed; retain evidence")
    raw = json.loads(docker.call("image", "inspect", tag))[0]
    if (
        raw["RootFS"]["Layers"][: len(base["RootFS"]["Layers"])]
        != base["RootFS"]["Layers"]
    ):
        raise RuntimeError("Candidate does not extend the exact cached base")
    if state.get("artifact"):
        state.setdefault("artifact_history", []).append(
            {
                "artifact": state["artifact"],
                "container": state.get("artifact_container"),
            }
        )
    state["artifact"] = {
        "image": raw["Id"],
        "tag": tag,
        "base": BASE,
        "status": "TEST-ONLY-NOT-ADOPTED",
        "recipe_sha256": hashlib.sha256(recipe.encode()).hexdigest(),
        "source_manifest_sha256": hashlib.sha256(
            (artifact / "source-manifest.json").read_bytes()
        ).hexdigest(),
        "bytes": raw["Size"],
    }
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    program = """import asyncio,hashlib,json,sys
from pathlib import Path
assert Path.cwd()==Path('/app')
import sitecustomize
assert sitecustomize.INSTALLED
from scripts.pilot.common import guard,install_external_stubs
guard();install_external_stubs()
import app.main
assert Path(app.main.__file__)==Path('/app/app/main.py')
manifest=json.loads(Path('/app/.venv/artifact-manifest.json').read_text())
for name,digest in manifest.items():assert hashlib.sha256((Path('/app')/name).read_bytes()).hexdigest()==digest,name
import httpx
from app.config import settings
async def verify():
 async with app.main.app.router.lifespan_context(app.main.app):
  async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app.main.app),base_url='http://pilot.test') as client:
   assert (await client.get('/health/live')).status_code==200
   ready=await client.get('/health/ready');assert ready.status_code==200
   assert (await client.get('/internal/metrics')).status_code==403
   assert (await client.get('/internal/metrics',headers={'Authorization':'Bearer '+settings.OPS_METRICS_TOKEN.get_secret_value()})).status_code==200
   assert (await client.get('/api/v1/products')).status_code==401
 print(json.dumps({'status':'PASS','packaged_source_files':len(manifest),'imported_image_app':True,'http_ready':200,'private_metrics':True,'provider_requests':0}))
asyncio.run(verify())
"""
    results = root / "results"
    program = program.replace(
        "artifact-manifest.json", f"artifact-manifest-{attempt}.json"
    )
    (results / f"artifact-manifest-{attempt}.json").write_text(
        json.dumps(hashes, indent=2), encoding="utf-8"
    )
    cid = (
        docker.call(
            "create",
            "--name",
            "tokoai-batch10-" + state["run"][:12] + f"-artifact-{attempt}",
            "--label",
            LABEL + "=" + state["run"],
            "--label",
            "io.tokoai.batch=10",
            "--label",
            "io.tokoai.synthetic.only=true",
            "--restart=no",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--log-driver=none",
            "--memory=768m",
            "--pids-limit=128",
            "--network",
            "container:" + state["postgres"],
            "--tmpfs",
            "/tmp:rw,nosuid,nodev,mode=1777,size=134217728",
            "--mount",
            "type=bind,src=" + state["source"] + ",dst=/harness,readonly",
            "--mount",
            "type=bind,src=" + str(results) + ",dst=/app/.venv",
            "--env-file",
            str(root / "runner.env"),
            "-e",
            "PYTHONPATH=/harness/scripts/ci:/app:/harness",
            "--workdir",
            "/app",
            raw["Id"],
            "python",
            "-B",
            "-c",
            program,
        )
        .decode()
        .strip()
    )
    state["artifact_container"] = cid
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    owned(docker, state, cid)
    with (artifact / "smoke-private.log").open("xb") as log:
        test = subprocess.run(
            [*docker.argv, "start", "-a", cid],
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=60,
        )
    result = owned(docker, state, cid)
    receipt = {
        **state["artifact"],
        "smoke_exit": result["State"]["ExitCode"],
        "command_exit": test.returncode,
        "running": result["State"]["Running"],
        "scanned_currently": False,
        "scope": "Current packaged Python application over cached base, ASGI private-service startup. Not canonical image adoption, frontend container, production TLS, signature or current vulnerability certification.",
    }
    (artifact / "receipt.json").write_text(
        json.dumps(receipt, indent=2), encoding="utf-8"
    )
    if test.returncode or result["State"]["ExitCode"] or result["State"]["Running"]:
        raise RuntimeError("Packaged application smoke failed")
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    package(args.state, args.attempt)
