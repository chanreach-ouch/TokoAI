"""Budgeted evaluation-only images; never replace a production tag or resource."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import uuid

from synthetic import Docker, LABEL, ROOT, context, private_directory

FLOOR = 30 * 2**30
RECIPES = ("backend.bookworm", "backend.trixie", "backend.alpine", "frontend.runtime", "postgres.alpine", "redis.zlib")


def recipe_path(name):
    if name not in RECIPES:
        raise RuntimeError("Unknown candidate recipe")
    path = (ROOT / "docs/development/Dockerfile.redis-zlib.proposed" if name == "redis.zlib"
            else ROOT / "scripts/ci/candidates" / ("Dockerfile." + name))
    if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
        raise RuntimeError("Unsafe candidate recipe source")
    return path


def storage_budget(free, projected_peak):
    if projected_peak <= 0 or free - projected_peak < FLOOR:
        raise RuntimeError("Projected peak would violate the 30 GiB remaining reserve")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", default="desktop-linux")
    parser.add_argument("--recipe", choices=RECIPES, required=True)
    parser.add_argument("--budget", type=Path, required=True, help="Reviewed JSON storage/concurrency estimate")
    parser.add_argument("--artifact-state", type=Path, help="Required only for an unchanged frontend artifact evaluation")
    args = parser.parse_args()
    plan = json.loads(args.budget.read_text())
    required = {"context", "layers_and_cache", "scanner_and_exports", "native_and_synthetic", "paging_and_safety"}
    if set(plan["incremental_bytes"]) != required or any(type(v) is not int or v < 0 for v in plan["incremental_bytes"].values()):
        raise RuntimeError("Incomplete candidate peak estimate")
    peak = sum(plan["incremental_bytes"].values())
    storage_budget(shutil.disk_usage(ROOT).free, peak)
    docker = Docker(args.context)
    extra = []
    if args.recipe == "frontend.runtime":
        if not args.artifact_state:
            raise RuntimeError("Frontend runtime evaluation requires reviewed artifact state")
        from frontend_artifact import source_image
        names = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT).decode().split("\0")
        files = [name.removeprefix("frontend/") for name in names if name.startswith("frontend/")]
        reference = source_image(docker, args.artifact_state, ROOT, files)
        extra = ["--build-arg", "SOURCE_IMAGE=" + reference]
    history = [json.loads(line) for line in docker.call("buildx", "history", "ls", "--format", "json").splitlines()]
    if any(row["status"].lower() not in {"completed", "error", "canceled", "cancelled"} for row in history):
        raise RuntimeError("Another Docker build is active or has unknown status")
    run_id = uuid.uuid4().hex
    tag = "tokoai-candidate-b6-" + run_id + ":" + args.recipe
    existing = docker.call("image", "ls", "--format", "{{.Repository}}:{{.Tag}}").decode().splitlines()
    if tag in existing:
        raise RuntimeError("Candidate tag already exists")
    root = private_directory()
    target = context(root)
    recipe = recipe_path(args.recipe)
    shutil.copyfile(recipe, target / "Candidate.Dockerfile")
    record = {"run": run_id, "tag": tag, "root": str(root), "recipe": args.recipe,
              "recipe_sha256": hashlib.sha256(recipe.read_bytes()).hexdigest(), "budget": plan,
              "free_before": shutil.disk_usage(ROOT).free, "promoted": False}
    storage_budget(record["free_before"], peak)
    state = root / "candidate-state.json"
    state.write_text(json.dumps(record, indent=2))
    print("Candidate evidence: " + str(state), flush=True)
    with (root / "build-private.log").open("xb") as log:
        # Refresh supported OS packages without reinstalling the unchanged
        # hash-locked dependency build stage or accepting a stale cached upgrade.
        refresh = ["--no-cache-filter", "runtime"] if args.recipe in {"backend.alpine", "postgres.alpine", "redis.zlib"} else []
        child = subprocess.Popen([*docker.argv, "build", "--progress=plain", *refresh, "--label", LABEL + "=" + run_id,
                                  "--label", "io.tokoai.synthetic.only=true", "--label", "io.tokoai.candidate.batch=6",
                                  "--iidfile", str(root / "image-id"), "-t", tag, "-f", str(target / "Candidate.Dockerfile"), *extra, str(target)],
                                 stdout=log, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + 1800
        minimum = record["free_before"]
        while child.poll() is None:
            free = shutil.disk_usage(ROOT).free
            minimum = min(minimum, free)
            if free < FLOOR + 4 * 2**30 or time.monotonic() > deadline:
                # Cancel only our CLI request. Never force a container/daemon or
                # assume cancellation proves BuildKit has stopped allocating.
                child.terminate()
                child.wait(timeout=30)
                record.update(blocked="owned build request canceled; engine state requires review", minimum_free=minimum)
                state.write_text(json.dumps(record, indent=2))
                raise RuntimeError("Candidate resource guard triggered; no other operation is safe")
            time.sleep(2)
    record.update(build_exit=child.returncode, minimum_free=minimum, free_after=shutil.disk_usage(ROOT).free)
    if child.returncode == 0:
        record["image"] = (root / "image-id").read_text().strip()
    state.write_text(json.dumps(record, indent=2))
    print(json.dumps({k:record[k] for k in ("tag", "build_exit", "minimum_free", "free_after")}), flush=True)
    return child.returncode


if __name__ == "__main__":
    raise SystemExit(main())
