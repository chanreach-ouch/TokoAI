"""Scan local synthetic runtime images; no registry upload or raw report output."""
import argparse
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile
import shutil

from synthetic import Docker, PINS, ROOT
from runtime_policy import load_state, verify_container

MAX_ARCHIVE_BYTES = 128 * 2**20
MAX_BINARY_BYTES = 256 * 2**20


def scanner_environment():
    # Ambient TRIVY_IGNORE_*/SEVERITY/config/token settings cannot weaken a gate.
    keep = {"PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP", "HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "PATHEXT"}
    return {k:v for k,v in os.environ.items() if k.upper() in keep}


def scanner_payload(pin, suffix, local_archive=None):
    """Allow reuse of an existing archive only after the same pinned hash check."""
    if local_archive:
        with Path(local_archive).open("rb") as stream:
            payload = stream.read(MAX_ARCHIVE_BYTES + 1)
    else:
        url = f"https://github.com/aquasecurity/trivy/releases/download/v{pin['version']}/trivy_{pin['version']}_{suffix}"
        with urllib.request.urlopen(url, timeout=120) as response:
            payload = response.read(MAX_ARCHIVE_BYTES + 1)
    if len(payload) > MAX_ARCHIVE_BYTES or hashlib.sha256(payload).hexdigest() != pin[suffix]:
        raise RuntimeError("Scanner archive size or integrity mismatch")
    return payload


def install_scanner(payload, destination, windows):
    name = "trivy.exe" if windows else "trivy"
    if windows:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            member = archive.getinfo(name)
            if member.is_dir() or not 0 < member.file_size <= MAX_BINARY_BYTES:
                raise RuntimeError("Unexpected scanner archive entry")
            binary = archive.read(member)
    else:
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
            member = archive.getmember(name)
            if not member.isfile() or not 0 < member.size <= MAX_BINARY_BYTES:
                raise RuntimeError("Unexpected scanner archive entry")
            binary = archive.extractfile(member).read(MAX_BINARY_BYTES + 1)
    executable = destination / name
    with executable.open("xb") as stream:
        stream.write(binary)
    executable.chmod(0o700)
    return executable


def summarize(report):
    if not isinstance(report, dict) or not isinstance(report.get("Results"), list) or not report["Results"]:
        raise RuntimeError("Image scanner returned no verifiable results")
    findings = [v for result in report["Results"] for v in (result.get("Vulnerabilities") or [])]
    if any(v.get("Severity") not in {"UNKNOWN", "LOW", "MEDIUM", "HIGH", "CRITICAL"} for v in findings):
        raise RuntimeError("Image scanner returned an invalid severity")
    counts = Counter(v["Severity"] for v in findings)
    secrets = sum(len(result.get("Secrets") or []) for result in report["Results"])
    return {"vulnerabilities": dict(counts), "secret_findings": secrets,
            "blocked": bool(counts["HIGH"] or counts["CRITICAL"] or secrets)}


def verified_summary(report):
    # A truncated/stale-looking empty JSON object must never turn the gate green.
    # Trivy's ImageID may be the OCI config ID rather than Docker's manifest ID;
    # record both, without incorrectly equating the two digest namespaces.
    if (report.get("SchemaVersion") != 2
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", report.get("Metadata", {}).get("ImageID", ""))
            or not report.get("Results")
            or any(not isinstance(r.get("Target"), str) or not r["Target"] for r in report["Results"])):
        raise RuntimeError("Image report schema or inventory metadata is incomplete")
    return {"scanner_image_id": report["Metadata"]["ImageID"], **summarize(report)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context")
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--scanner-archive", type=Path, help="Existing official archive; pinned SHA256 still required")
    args = parser.parse_args()
    if os.environ.get("APP_ENV") != "test" or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1":
        raise RuntimeError("Image scan requires explicit synthetic mode")
    _, state = load_state(args.state, ROOT)
    root = Path(state["root"]).resolve()
    if platform.machine().lower() not in {"amd64", "x86_64"}:
        raise RuntimeError("Scanner pin supports x86_64 only")
    pin = PINS["trivy"]
    suffix = "Windows-64bit.zip" if os.name == "nt" else "Linux-64bit.tar.gz"
    docker = Docker(args.context)
    containers = {}
    for role in ("backend", "worker", "frontend"):
        containers[role] = verify_container(docker.inspect(state[role]), state["project"], role, state["secrets"], state[role], root)
    if shutil.disk_usage(root).free < 12 * 2**30:
        raise RuntimeError("At least 12 GiB free is required before image scan allocation")
    # Never overwrite retained reports, archives, logs or a prior scanner binary.
    root = Path(tempfile.mkdtemp(prefix="image-scan-", dir=root))
    payload = scanner_payload(pin, suffix, args.scanner_archive)
    executable = install_scanner(payload, root, os.name == "nt")
    summaries = {}
    for role, container in containers.items():
        image = container["Image"]
        image_bytes = json.loads(docker.call("image", "inspect", "--format", "{{json .Size}}", image))
        if not isinstance(image_bytes, int) or image_bytes < 0:
            raise RuntimeError("Image size metadata is invalid")
        if shutil.disk_usage(root).free < 12 * 2**30 + 2 * image_bytes:
            raise RuntimeError("Insufficient image export headroom; no archive was written")
        archive = root / (role + "-image.tar")
        report = root / (role + "-scan-private.json")
        try:
            docker.call("image", "save", "--output", str(archive), image, timeout=180)
            run = subprocess.run([str(executable), "image", "--input", str(archive),
                                  "--cache-dir", str(root / "trivy-cache"), "--scanners", "vuln,secret",
                                  "--severity", "UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL",
                                  "--format", "json", "--output", str(report), "--timeout", "10m"],
                                 capture_output=True, timeout=660, cwd=root, env=scanner_environment())
            (root / (role + "-scan-private.log")).write_bytes(run.stdout + run.stderr)
            if run.returncode:
                raise RuntimeError("Image scan failed; private diagnostics retained")
            summaries[role] = {"image": image, **verified_summary(json.loads(report.read_text()))}
        finally:
            # Only this newly created tar, never any database/image/volume resource.
            archive.unlink(missing_ok=True)
    (root / "image-scan-summary.json").write_text(json.dumps(summaries, indent=2))
    print(json.dumps(summaries))
    return 1 if any(result["blocked"] for result in summaries.values()) else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print("Image security gate failed: " + type(error).__name__ + (": " + str(error) if isinstance(error, RuntimeError) else "") + "; private diagnostics retained")
        raise SystemExit(1) from None
