"""Apply proposals only to a NEW source-only review copy, never the workspace."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PATCHES = ("postgres-production-adoption.patch", "redis-production-adoption.patch", "alpine-production-adoption.patch", "batch10-ci-alpine-adoption.patch")


def materialize(destination, source=ROOT):
    destination = Path(destination)
    if destination.exists() or destination.is_symlink():
        raise ValueError("Review requires a new destination")
    # The allowlist excludes environment files, media, Git and credentials.
    sys.path.insert(0, str(source / "scripts/ci"))
    try:
        spec = importlib.util.spec_from_file_location("adoption_context", source / "scripts/ci/synthetic.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        destination.mkdir(parents=True)
        tree = module.context(destination)
    finally:
        sys.path.pop(0)
    shutil.copyfile(source / "Dockerfile", tree / "Dockerfile")
    results = []
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    # Prevent Git from discovering the real repository above this source copy.
    env.update(GIT_CEILING_DIRECTORIES=str(destination.resolve()), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    discovered = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=tree, env=env, capture_output=True, timeout=10)
    if discovered.returncode == 0:
        raise RuntimeError("Review copy must not resolve any Git worktree")
    discovered = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=tree, env=env, capture_output=True, timeout=10)
    if discovered.returncode == 0:
        raise RuntimeError("Review copy must not resolve any Git worktree")
    for name in PATCHES:
        patch = source / "docs/development" / name
        def apply(*args):
            # Windows source copies retain CRLF; Linux copies retain LF. Git's
            # conversion handles either without ignoring substantive whitespace.
            return subprocess.run(["git", "-c", "core.autocrlf=true", "apply", *args, str(patch.resolve())], cwd=tree, env=env, capture_output=True, timeout=30)
        already_applied = False
        if apply("--check").returncode:
            if apply("--reverse", "--check").returncode:
                raise RuntimeError("Adoption proposal does not apply cleanly; no workspace changes made")
            already_applied = True
        elif apply().returncode:
            raise RuntimeError("Adoption proposal failed in isolated copy; no workspace changes made")
        results.append({"path": "docs/development/" + name, "sha256": hashlib.sha256(patch.read_bytes()).hexdigest(), "already_applied_in_source": already_applied})
    # Explicitly assert no patch replaced the data/tenant/business contracts.
    manifest = json.loads((destination / "source-manifest.json").read_text())
    for name, digest in manifest.items():
        if name.startswith(("app/", "alembic/", "frontend/")) or name.startswith("requirements"):
            if hashlib.sha256((tree / name).read_bytes()).hexdigest() != digest:
                raise RuntimeError("Proposal changed a protected business or dependency contract")
    evidence = {"review_only": True, "production_adopted": False, "patches": results, "source_files": len(manifest)}
    (destination / "review.json").write_text(json.dumps(evidence, indent=2))
    return tree, evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    # No secrets exist here; this is an isolated source copy, not infrastructure.
    folder = Path(tempfile.mkdtemp(prefix="adoption-review-", dir=ROOT / ".venv")) / "review"
    try:
        tree, evidence = materialize(folder)
    except (RuntimeError, OSError, ValueError):
        print("Adoption review failed; source-only evidence retained", file=sys.stderr)
        return 1
    print(json.dumps({"review_tree": str(tree), **evidence}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
