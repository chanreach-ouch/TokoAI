"""Resource exhaustion must stop a rehearsal before any Docker/data mutation."""
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("phase", ["prepare", "build", "start", "probe", "recover", "resume", "all"])
def test_low_capacity_saved_state_cannot_bypass_storage_gate(monkeypatch, phase):
    monkeypatch.syspath_prepend(str(ROOT / "scripts/ci"))
    spec = importlib.util.spec_from_file_location("runtime_capacity_test", ROOT / "scripts/ci/runtime.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("TOKOAI_SYNTHETIC_ONLY", "1")
    monkeypatch.setattr(sys, "argv", ["runtime", "--phase", phase, "--state", "unopened-test-state.json"])
    monkeypatch.setattr(module.shutil, "disk_usage", lambda _: SimpleNamespace(free=11 * 2**30))
    def forbidden(*args, **kwargs):
        pytest.fail("Low-capacity rehearsal attempted a Docker operation")
    monkeypatch.setattr(module, "Docker", forbidden)
    monkeypatch.setattr(module, "private_directory", forbidden)
    expected = 30 if phase in {"prepare", "build", "all"} else 12
    with pytest.raises(RuntimeError, match=f"At least {expected} GiB"):
        module.main()


@pytest.mark.parametrize("phase,free,blocked", [
    ("prepare", 29, True), ("build", 29, True), ("all", 29, True),
    ("build", 30, False), ("probe", 12, False), ("resume", 11, True),
    ("stop", 0, False),
])
def test_phase_storage_budget(monkeypatch, phase, free, blocked):
    monkeypatch.syspath_prepend(str(ROOT / "scripts/ci"))
    spec = importlib.util.spec_from_file_location("runtime_budget_test", ROOT / "scripts/ci/runtime.py")
    runtime = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runtime)
    monkeypatch.setattr(runtime.shutil, "disk_usage", lambda _: SimpleNamespace(free=free * 2**30))
    if blocked:
        with pytest.raises(RuntimeError, match="GiB"):
            runtime.require_capacity(phase)
    else:
        runtime.require_capacity(phase)


def test_stop_signals_owned_service_without_writing_state_on_full_disk(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "scripts/ci"))
    spec = importlib.util.spec_from_file_location("runtime_stop_test", ROOT / "scripts/ci/runtime.py")
    runtime = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runtime)
    project = "tokoai-ci-compose-" + "a" * 32
    cid = "b" * 64
    root = tmp_path / ".venv/fresh"
    secrets = root / "private"
    secrets.mkdir(parents=True)
    path = root / "runtime-state.json"
    original = json.dumps({"root": str(root), "secrets": str(secrets), "project": project, "backend": cid})
    path.write_text(original)
    running = True
    signals = []
    class Docker:
        argv = ["mock-docker"]
        def __init__(self, _):
            pass
        def inspect(self, value):
            assert value == cid
            return {"Id": cid, "Config": {"Labels": {"com.docker.compose.project": project, "com.docker.compose.service": "backend"}},
                    "HostConfig": {"RestartPolicy": {"Name": "no"}, "PortBindings": {}, "Privileged": False},
                    "Mounts": [], "State": {"Running": running}}
        def call(self, *args):
            nonlocal running
            signals.append(args)
            running = False
    def compose(command, **kwargs):
        if command[-3:] == ["config", "--format", "json"]:
            output = b"{}"
        else:
            assert command[-3:-1] == ["ps", "-aq"]
            output = cid.encode() if command[-1] == "backend" else b""
        return SimpleNamespace(returncode=0, stdout=output, stderr=b"")
    import compose_policy
    monkeypatch.setattr(compose_policy, "validate", lambda _: None)
    monkeypatch.setattr(runtime, "ROOT", tmp_path)
    monkeypatch.setattr(runtime, "Docker", Docker)
    monkeypatch.setattr(runtime, "persist_state", lambda *a: pytest.fail("Stop must not require state allocation"))
    monkeypatch.setattr(runtime.subprocess, "run", compose)
    monkeypatch.setattr(runtime.shutil, "disk_usage", lambda _: SimpleNamespace(free=0))
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("TOKOAI_SYNTHETIC_ONLY", "1")
    monkeypatch.setattr(sys, "argv", ["runtime", "--phase", "stop", "--state", str(path)])
    runtime.main()
    assert signals == [("kill", "--signal=SIGTERM", cid)]
    assert path.read_text() == original
