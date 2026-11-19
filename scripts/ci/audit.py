"""Audit every locked distribution, including other-platform conditional wheels."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", help="Optional local JSON evidence; never uploaded by CI")
    args = parser.parse_args()
    packages = tomllib.loads((ROOT / "uv.lock").read_text())["package"]
    requirements = []
    for package in packages:
        if "virtual" in package["source"]:
            continue
        assert package["source"] == {"registry": "https://pypi.org/simple"}
        hashes = sorted({item["hash"] for item in package.get("wheels", []) + ([package["sdist"]] if "sdist" in package else [])})
        assert hashes and all(value.startswith("sha256:") for value in hashes)
        requirements.append(package["name"] + "==" + package["version"] + " " + " ".join("--hash=" + value for value in hashes))
    with tempfile.TemporaryDirectory(prefix="tokoai-all-lock-audit-") as temp:
        path = Path(temp) / "all-platforms.txt"
        path.write_text("\n".join(requirements) + "\n")
        command = ["pip-audit", "--strict", "--disable-pip", "--require-hashes", "--timeout", "60", "-r", str(path)]
        if args.output:
            command += ["--format", "json", "--output", str(Path(args.output).resolve())]
        subprocess.run(command, check=True, cwd=ROOT)
    print(f"Audited {len(requirements)} locked distributions across supported platform markers")


if __name__ == "__main__":
    main()
