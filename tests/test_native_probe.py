"""Offline policy checks; these do not certify a Linux image's native ABI."""
import importlib.util
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

spec = importlib.util.spec_from_file_location("native_probe_test", Path(__file__).parents[1] / "scripts/ci/native_probe.py")
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


@pytest.mark.parametrize("code,stdout,stderr", [
    (1, b"", b"diagnostic failed"), (0, b"library => not found", b""), (0, b"", b"library => not found"),
])
def test_failed_linkage_never_reports_compatibility(monkeypatch, tmp_path, code, stdout, stderr):
    (tmp_path / "fixture.so").write_bytes(b"not a real library")
    def run(command, **kwargs):
        assert kwargs["timeout"] == 10
        assert command[0] == "ldd"
        return SimpleNamespace(returncode=code, stdout=stdout, stderr=stderr)
    monkeypatch.setattr(probe.subprocess, "run", run)
    with pytest.raises(RuntimeError, match="could not be verified"):
        probe.check_extension_closure([tmp_path])


@pytest.mark.parametrize("missing", [False, True])
def test_missing_or_empty_native_inventory_fails(tmp_path, missing):
    with pytest.raises(RuntimeError, match="missing|empty"):
        probe.check_extension_closure([tmp_path / "absent" if missing else tmp_path])


def test_success_counts_only_verified_libraries(monkeypatch, tmp_path):
    (tmp_path / "fixture.so").write_bytes(b"fixture")
    monkeypatch.setattr(probe.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout=b"resolved", stderr=b""))
    assert probe.check_extension_closure([tmp_path]) == 1


def test_linker_timeout_does_not_become_a_pass(monkeypatch, tmp_path):
    (tmp_path / "fixture.so").write_bytes(b"fixture")
    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("ldd", 10)
    monkeypatch.setattr(probe.subprocess, "run", timeout)
    with pytest.raises(subprocess.TimeoutExpired):
        probe.check_extension_closure([tmp_path])


def test_wrong_platform_rejected_before_sdk_imports(monkeypatch):
    monkeypatch.setattr(probe.sys, "platform", "win32")
    monkeypatch.setattr(probe.importlib, "import_module", lambda *a: pytest.fail("Platform guard must run first"))
    with pytest.raises(RuntimeError, match="Linux Python3.12"):
        probe.main()


def test_probe_conditions_survive_optimized_python():
    with pytest.raises(RuntimeError, match="fixture failure"):
        probe.require(False, "fixture failure")


def test_optional_official_slim_gui_does_not_hide_application_linkage(monkeypatch, tmp_path):
    stdlib = tmp_path / "lib-dynload"
    application = tmp_path / "site-packages"
    stdlib.mkdir()
    application.mkdir()
    (stdlib / "_tkinter.fixture.so").write_bytes(b"optional GUI")
    (application / "required.so").write_bytes(b"required server extension")
    calls = []
    def run(command, **kwargs):
        calls.append(command[1])
        return SimpleNamespace(returncode=1, stdout=b"required library not found", stderr=b"")
    monkeypatch.setattr(probe.subprocess, "run", run)
    with pytest.raises(RuntimeError):
        probe.check_extension_closure([stdlib, application], optional_gui_root=stdlib)
    assert calls == [str(application / "required.so")]


@pytest.mark.parametrize("exit_code", [0, 1])
def test_musl_checks_use_python_symbol_namespace_and_reject_loader_errors(monkeypatch, tmp_path, exit_code):
    (tmp_path / "fixture.so").write_bytes(b"fixture")
    def run(command, **kwargs):
        assert command[:2] == [probe.sys.executable, "-c"]
        assert "ctypes.CDLL" in command[2] and kwargs["timeout"] == 10
        return SimpleNamespace(returncode=exit_code, stdout=b"", stderr=b"loader error" if exit_code else b"")
    monkeypatch.setattr(probe.subprocess, "run", run)
    if exit_code:
        with pytest.raises(RuntimeError):
            probe.check_extension_closure([tmp_path], python_loader=True)
    else:
        assert probe.check_extension_closure([tmp_path], python_loader=True) == 1
