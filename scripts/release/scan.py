"""Bounded current test-candidate scan, reusing an existing checksum-pinned archive."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from scripts.pilot.runtime import ci_tools
from scripts.release.rehearsal import state_from


def main(state_path, archive, role="source"):
    state = state_from(state_path)
    root = Path(state["root"])
    if shutil.disk_usage(root).free - 2 * 2**30 < 30 * 2**30:
        raise RuntimeError("Scanner forecast must preserve disk reserve")
    Docker, *_ = ci_tools()
    from image_scan import (
        scanner_payload,
        install_scanner,
        scanner_environment,
        verified_summary,
    )
    from synthetic import PINS

    docker = Docker("desktop-linux")
    image = state["tls_artifact" if role == "tls" else "artifact"]["image"]
    raw = json.loads(docker.call("image", "inspect", image))[0]
    assert raw["Config"]["Labels"]["io.tokoai.ci.run"] == state["run"]
    assert raw["Config"]["Labels"]["io.tokoai.batch"] == "10"
    scan = root / (
        "current-tls-candidate-scan" if role == "tls" else "current-candidate-scan"
    )
    scan.mkdir()
    binary = install_scanner(
        scanner_payload(PINS["trivy"], "Windows-64bit.zip", archive), scan, True
    )
    tar = scan / "candidate-image.tar"
    docker.call("image", "save", "--output", str(tar), image, timeout=120)
    report = scan / "scan-private.json"
    cache = scan / "cache"
    if role == "tls":
        shutil.copytree(root / "current-candidate-scan/cache/db", cache / "db")
    args = [
        str(binary),
        "image",
        "--input",
        str(tar),
        "--cache-dir",
        str(cache),
        "--scanners",
        "vuln,secret",
        "--severity",
        "UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL",
        "--format",
        "json",
        "--output",
        str(report),
        "--timeout",
        "3m",
    ]
    if role == "tls":
        args.append("--skip-db-update")
    result = subprocess.run(
        args, cwd=scan, env=scanner_environment(), capture_output=True, timeout=210
    )
    (scan / "scan-private.log").write_bytes(result.stdout + result.stderr)
    summary = {
        "image": image,
        "scanner": PINS["trivy"]["version"],
        "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "scanner_binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "command_exit": result.returncode,
        "scan_scope": "Exact local test-only candidate; no production adoption/hosted/frontend approval",
        "status": "BLOCKED",
    }
    if result.returncode == 0:
        summary.update(verified_summary(json.loads(report.read_text(encoding="utf-8"))))
        metadata = cache / "db/metadata.json"
        if metadata.is_file():
            db = json.loads(metadata.read_text())
            summary["advisory_db_metadata"] = db
            stamp = db.get("UpdatedAt", "")
            updated = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            summary["advisory_age_hours"] = round(
                (datetime.now(timezone.utc) - updated).total_seconds() / 3600, 3
            )
            summary["status"] = (
                "FAIL"
                if summary["blocked"]
                else "PASS"
                if 0 <= summary["advisory_age_hours"] <= 24
                else "BLOCKED_STALE_DB"
            )
    (scan / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary), flush=True)
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--scanner-archive", type=Path, required=True)
    parser.add_argument("--role", choices=["source", "tls"], default="source")
    args = parser.parse_args()
    raise SystemExit(main(args.state, args.scanner_archive, args.role))
