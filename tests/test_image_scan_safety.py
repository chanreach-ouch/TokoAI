"""Image gate tests use tiny fake archives and no Docker or network services."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import zipfile

import pytest


@pytest.fixture
def scan(monkeypatch):
    folder = Path(__file__).parents[1] / "scripts/ci"
    monkeypatch.syspath_prepend(str(folder))
    spec = importlib.util.spec_from_file_location("image_scan_safety", folder / "image_scan.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def payload():
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("trivy.exe", b"fixture-only-not-executable")
    return stream.getvalue()


def test_existing_archive_is_hash_checked_without_network(scan, monkeypatch, tmp_path):
    data = payload()
    source = tmp_path / "tool.zip"
    source.write_bytes(data)
    monkeypatch.setattr(scan.urllib.request, "urlopen", lambda *a, **k: pytest.fail("Must reuse supplied archive"))
    pin = {"Windows-64bit.zip": hashlib.sha256(data).hexdigest()}
    assert scan.scanner_payload(pin, "Windows-64bit.zip", source) == data
    pin["Windows-64bit.zip"] = "0" * 64
    with pytest.raises(RuntimeError, match="integrity"):
        scan.scanner_payload(pin, "Windows-64bit.zip", source)


def test_archive_read_has_a_hard_size_limit(scan, monkeypatch, tmp_path):
    source = tmp_path / "large.zip"
    source.write_bytes(b"x" * 65)
    monkeypatch.setattr(scan, "MAX_ARCHIVE_BYTES", 64)
    with pytest.raises(RuntimeError, match="size"):
        scan.scanner_payload({"Windows-64bit.zip": hashlib.sha256(source.read_bytes()).hexdigest()}, "Windows-64bit.zip", source)


def test_scanner_extraction_never_overwrites_existing_evidence(scan, tmp_path):
    executable = tmp_path / "trivy.exe"
    executable.write_bytes(b"retained")
    with pytest.raises(FileExistsError):
        scan.install_scanner(payload(), tmp_path, True)
    assert executable.read_bytes() == b"retained"


def test_unpacked_binary_size_is_bounded(scan, monkeypatch, tmp_path):
    monkeypatch.setattr(scan, "MAX_BINARY_BYTES", 4)
    with pytest.raises(RuntimeError, match="entry"):
        scan.install_scanner(payload(), tmp_path, True)
    assert not (tmp_path / "trivy.exe").exists()


@pytest.mark.parametrize("report", [{}, {"Results": None}, {"Results": []}, {"Results": [{"Vulnerabilities": [{"Severity": "unexpected"}]}]}])
def test_invalid_or_missing_scan_results_never_pass(scan, report):
    with pytest.raises(RuntimeError):
        scan.summarize(report)


def test_unfixed_high_and_secrets_still_block(scan):
    report = {"Results": [{"Vulnerabilities": [{"Severity": "HIGH", "FixedVersion": ""}], "Secrets": [{}]}]}
    assert scan.summarize(report) == {"vulnerabilities": {"HIGH": 1}, "secret_findings": 1, "blocked": True}


def test_ambient_scanner_overrides_and_credentials_are_not_inherited(scan, monkeypatch):
    for name in ("TRIVY_IGNORE_UNFIXED", "TRIVY_SEVERITY", "TRIVY_CONFIG", "TRIVY_TOKEN", "GITHUB_TOKEN"):
        monkeypatch.setenv(name, "synthetic-do-not-inherit")
    env = scan.scanner_environment()
    assert not any(name.startswith("TRIVY_") for name in env)
    assert "GITHUB_TOKEN" not in env


@pytest.mark.parametrize("change", [None, "schema", "image-id", "inventory"])
def test_image_report_requires_real_inventory_metadata(scan, change):
    report = {"SchemaVersion": 2, "Metadata": {"ImageID": "sha256:" + "f" * 64},
              "Results": [{"Target": "fixture-image", "Vulnerabilities": []}]}
    if change == "schema":
        report["SchemaVersion"] = 0
    elif change == "image-id":
        report["Metadata"]["ImageID"] = "not-a-digest"
    elif change == "inventory":
        report["Results"] = [{}]
    if change:
        with pytest.raises(RuntimeError):
            scan.verified_summary(report)
    else:
        assert scan.verified_summary(report)["blocked"] is False


def prepare(scan, monkeypatch, tmp_path):
    root = tmp_path / ".venv/fresh"
    secrets = root / "private"
    secrets.mkdir(parents=True)
    project = "tokoai-ci-compose-" + "a" * 32
    state = {"root": str(root), "secrets": str(secrets), "project": project,
             **{role: char * 64 for role, char in zip(("backend", "worker", "frontend"), "bcd")}}
    state_path = root / "runtime-state.json"
    state_path.write_text(json.dumps(state))
    calls = []
    class Docker:
        def __init__(self, _):
            pass
        def inspect(self, cid):
            role = next(role for role in ("backend", "worker", "frontend") if state[role] == cid)
            return {"Id": cid, "Config": {"Labels": {"com.docker.compose.project": project, "com.docker.compose.service": role}},
                    "HostConfig": {"RestartPolicy": {"Name": "no"}, "PortBindings": {}, "Privileged": False},
                    "Mounts": [], "Image": "sha256:" + "e" * 64}
        def call(self, *args, **kwargs):
            calls.append(args)
            if args[:2] == ("image", "inspect"):
                return b"1024"
            assert args[:2] == ("image", "save")
            Path(args[args.index("--output") + 1]).write_bytes(b"new disposable tar")
    monkeypatch.setattr(scan, "ROOT", tmp_path)
    monkeypatch.setattr(scan, "Docker", Docker)
    monkeypatch.setattr(scan.platform, "machine", lambda: "amd64")
    monkeypatch.setattr(scan.shutil, "disk_usage", lambda _: SimpleNamespace(free=32 * 2**30))
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("TOKOAI_SYNTHETIC_ONLY", "1")
    monkeypatch.setattr(sys, "argv", ["scan", "--state", str(state_path)])
    monkeypatch.setattr(scan, "scanner_payload", lambda *a: b"mock")
    monkeypatch.setattr(scan, "install_scanner", lambda *a: root / "unused-mocked-scanner")
    return root, Docker, calls


def test_all_container_ownership_is_verified_before_allocating(scan, monkeypatch, tmp_path):
    root, docker, calls = prepare(scan, monkeypatch, tmp_path)
    inspect = docker.inspect
    def foreign(self, cid):
        raw = inspect(self, cid)
        if cid == "c" * 64:
            raw["Config"]["Labels"]["com.docker.compose.project"] = "tokoai"
        return raw
    monkeypatch.setattr(docker, "inspect", foreign)
    monkeypatch.setattr(scan, "scanner_payload", lambda *a: pytest.fail("Ownership must precede downloads"))
    with pytest.raises(RuntimeError, match="ownership"):
        scan.main()
    assert not list(root.glob("image-scan-*")) and not calls


def test_repeated_scans_keep_prior_evidence_and_fail_the_high_gate(scan, monkeypatch, tmp_path):
    root, _, calls = prepare(scan, monkeypatch, tmp_path)
    previous = root / "backend-scan-private.json"
    previous.write_text("retained evidence")
    def run(command, **kwargs):
        assert command[command.index("--scanners") + 1] == "vuln,secret"
        report = Path(command[command.index("--output") + 1])
        report.write_text(json.dumps({"SchemaVersion": 2, "Metadata": {"ImageID": "sha256:" + "f" * 64},
                                      "Results": [{"Target": "fixture", "Vulnerabilities": [{"Severity": "HIGH", "FixedVersion": ""}]}]}))
        return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
    monkeypatch.setattr(scan.subprocess, "run", run)
    assert scan.main() == 1
    assert scan.main() == 1
    assert previous.read_text() == "retained evidence"
    roots = list(root.glob("image-scan-*"))
    assert len(roots) == 2
    assert all((p / "image-scan-summary.json").is_file() for p in roots)
    assert not list(root.rglob("*.tar"))
    assert sum(c[:2] == ("image", "save") for c in calls) == 6


def test_export_reserves_space_before_writing_tar(scan, monkeypatch, tmp_path):
    root, _, calls = prepare(scan, monkeypatch, tmp_path)
    monkeypatch.setattr(scan.shutil, "disk_usage", lambda _: SimpleNamespace(free=12 * 2**30 + 1000))
    with pytest.raises(RuntimeError, match="headroom"):
        scan.main()
    assert not any(c[:2] == ("image", "save") for c in calls)
    assert not list(root.rglob("*.tar"))
