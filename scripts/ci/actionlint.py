"""Download one pinned actionlint binary and verify official release SHA256."""
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def main():
    assert platform.machine().lower() in {"amd64", "x86_64"}
    pins = json.loads((ROOT / "scripts/ci/pins.json").read_text())["actionlint"]
    target = "windows_amd64.zip" if os.name == "nt" else "linux_amd64.tar.gz"
    url = f"https://github.com/rhysd/actionlint/releases/download/v{pins['version']}/actionlint_{pins['version']}_{target}"
    with urllib.request.urlopen(url, timeout=60) as response:
        payload = response.read()
    assert hashlib.sha256(payload).hexdigest() == pins[target], "actionlint checksum mismatch"
    name = "actionlint.exe" if os.name == "nt" else "actionlint"
    if os.name == "nt":
        binary = zipfile.ZipFile(io.BytesIO(payload)).read(name)
    else:
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
            member = archive.getmember(name)
            assert member.isfile()
            binary = archive.extractfile(member).read()
    with tempfile.TemporaryDirectory(prefix="tokoai-actionlint-") as temp:
        executable = Path(temp) / name
        executable.write_bytes(binary)
        executable.chmod(0o700)
        subprocess.run([str(executable), "-shellcheck=", str(ROOT / ".github/workflows/ci.yml")], check=True, cwd=ROOT)
    print("Pinned actionlint passed (separate shellcheck not enabled)")


if __name__ == "__main__":
    main()
