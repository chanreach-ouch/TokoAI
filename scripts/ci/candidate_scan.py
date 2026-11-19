"""Scan only a labeled local evaluation image, reusing the required image gate."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from synthetic import Docker, LABEL, PINS, ROOT
from candidate_build import storage_budget, recipe_path
from image_scan import scanner_environment, scanner_payload, install_scanner, verified_summary


def cache_directory(path, root=ROOT):
    path = Path(path).absolute()
    if any(p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(root)):
        raise RuntimeError("Unsafe scanner cache path")
    path = path.resolve()
    if not path.is_relative_to((root / ".venv").resolve()):
        raise RuntimeError("Shared scanner cache must remain in private workspace evidence")
    marker = path / "tokoai-cache-owner.json"
    expected = {"protocol": 1, "scanner_version": PINS["trivy"]["version"], "path": str(path)}
    if path.exists():
        if not marker.is_file() or marker.is_symlink() or json.loads(marker.read_text()) != expected:
            raise RuntimeError("Refusing an unknown or differently versioned scanner cache")
    else:
        path.mkdir()
        marker.write_text(json.dumps(expected))
    return path


def candidate(docker, state_path):
    path = state_path.resolve()
    if path.name != "candidate-state.json" or not path.is_relative_to(ROOT / ".venv"):
        raise RuntimeError("Candidate state must belong to the private workspace")
    state = json.loads(path.read_text())
    root = Path(state["root"]).resolve()
    if (path.parent != root or not root.is_relative_to(ROOT / ".venv") or path.name != "candidate-state.json"
            or not re.fullmatch(r"[0-9a-f]{32}", state["run"])
            or not state["tag"].startswith("tokoai-candidate-b6-" + state["run"] + ":")
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", state["image"])):
        raise RuntimeError("Unexpected candidate ownership")
    raw = json.loads(docker.call("image", "inspect", state["image"]))[0]
    labels = raw["Config"].get("Labels") or {}
    if labels.get(LABEL) != state["run"] or labels.get("io.tokoai.candidate.batch") != "6" or state["tag"] not in raw["RepoTags"]:
        raise RuntimeError("Candidate image identity/labels changed")
    return state, root, raw


def service_candidate(docker, state_path, role):
    state, root, raw = candidate(docker, state_path)
    expected = {"postgres": ("postgres.alpine", "70:70"), "redis": ("redis.zlib", "999:1000")}
    if role not in expected:
        raise RuntimeError("Unknown candidate service role")
    recipe, user = expected[role]
    if (state["recipe"] != recipe or raw["Config"].get("User") != user
            or state.get("recipe_sha256") != hashlib.sha256(recipe_path(recipe).read_bytes()).hexdigest()
            or (raw["Config"].get("Labels") or {}).get("io.tokoai.synthetic.only") != "true"):
        raise RuntimeError("Service candidate recipe, user or source identity mismatch")
    if role == "redis" and raw["Config"].get("Entrypoint") != ["redis-server"]:
        raise RuntimeError("Redis candidate must use core-only startup")
    return state, root, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", default="desktop-linux")
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--scanner-archive", type=Path, help="Reuse a local archive after the same pinned SHA256 verification")
    parser.add_argument("--cache-dir", type=Path, help="Explicit current-session owned advisory cache; every report/export remains separate")
    args = parser.parse_args()
    docker = Docker(args.context)
    state, root, raw = candidate(docker, args.state)
    storage_budget(shutil.disk_usage(root).free, 2 * raw["Size"] + 3 * 2**30)
    scan = Path(tempfile.mkdtemp(prefix="candidate-scan-", dir=root))
    cache = cache_directory(args.cache_dir) if args.cache_dir else scan / "trivy-cache"
    suffix = "Windows-64bit.zip" if os.name == "nt" else "Linux-64bit.tar.gz"
    binary = install_scanner(scanner_payload(PINS["trivy"], suffix, args.scanner_archive), scan, os.name == "nt")
    archive = scan / "candidate-image.tar"
    report = scan / "scan-private.json"
    docker.call("image", "save", "--output", str(archive), state["image"], timeout=180)
    result = subprocess.run([str(binary), "image", "--input", str(archive), "--cache-dir", str(cache),
                             "--scanners", "vuln,secret", "--severity", "UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL",
                             "--format", "json", "--output", str(report), "--timeout", "10m"],
                            cwd=scan, env=scanner_environment(), capture_output=True, timeout=660)
    (scan / "scan-private.log").write_bytes(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError("Candidate scanner failed; protected evidence retained")
    summary = {"image": state["image"], "scanner": PINS["trivy"]["version"], "evidence": str(scan), **verified_summary(json.loads(report.read_text()))}
    (scan / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary), flush=True)
    return 1 if summary["blocked"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
