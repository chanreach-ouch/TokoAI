"""Check the universal lock and its hash-checked pip exports without changing them."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
EXPORTS = {
    "requirements.txt": ["--no-default-groups"],
    "requirements-tools.txt": ["--only-group", "ci"],
    "requirements-bootstrap.txt": ["--only-group", "bootstrap"],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Export an already reviewed uv.lock")
    args = parser.parse_args()
    os.chdir(ROOT)
    frontend = json.loads((ROOT / "frontend/package.json").read_text())
    npm_lock = json.loads((ROOT / "frontend/package-lock.json").read_text())
    assert npm_lock["lockfileVersion"] == 3
    for field in ("dependencies", "devDependencies", "engines"):
        assert frontend[field] == npm_lock["packages"][""][field], "Stale npm root contract"
    assert frontend["packageManager"] == "npm@" + frontend["engines"]["npm"] == "npm@11.19.1"
    for name, package in npm_lock["packages"].items():
        if not name:
            continue
        source = urlparse(package["resolved"])
        assert source.scheme == "https" and source.hostname == "registry.npmjs.org" and not source.username and not source.password
        assert package["integrity"].startswith(("sha512-", "sha256-")) and not package.get("link")
    version = subprocess.check_output(["uv", "--version"], text=True).split()[1]
    assert version == "0.13.4", "Use the hash-locked CI tool environment"
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    assert lock["requires-python"] == "==3.12.*"
    for package in lock["package"]:
        source = package["source"]
        assert source == {"virtual": "."} or source == {"registry": "https://pypi.org/simple"}
        if package["name"] == "sqlalchemy":
            assert package["version"].startswith("2.0.")
    subprocess.run(["uv", "lock", "--check", "--offline", "--no-python-downloads"], check=True)
    with tempfile.TemporaryDirectory(prefix="tokoai-lock-check-") as temp:
        for name, groups in EXPORTS.items():
            destination = Path(temp) / name
            subprocess.run([
                "uv", "export", "--locked", "--offline", *groups,
                "--no-emit-project", "--no-header", "--no-annotate",
                "--output-file", str(destination), "--quiet",
            ], check=True)
            payload = destination.read_text()
            if args.write:
                (ROOT / name).write_text(payload, encoding="utf-8", newline="\n")
            elif payload != (ROOT / name).read_text():
                raise SystemExit(f"Stale {name}; review uv.lock and run python scripts/ci/locks.py --write")
    print("Universal Python 3.12 lock/hashed exports and npm registry/SRI contracts agree")


if __name__ == "__main__":
    main()
