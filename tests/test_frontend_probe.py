"""The standalone candidate probe must not become a public/privileged service."""
import importlib.util
from pathlib import Path

import pytest


@pytest.mark.parametrize("change", [None, "writable", "network", "capabilities", "privilege-gain"])
def test_frontend_isolation_required_before_start(monkeypatch, change):
    folder = Path(__file__).parents[1] / "scripts/ci"
    monkeypatch.syspath_prepend(str(folder))
    spec = importlib.util.spec_from_file_location("frontend_probe_test", folder / "frontend_probe.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    raw = {"HostConfig": {"ReadonlyRootfs": True, "NetworkMode": "none", "CapDrop": ["ALL"], "SecurityOpt": ["no-new-privileges:true"]}}
    host = raw["HostConfig"]
    if change == "writable":
        host["ReadonlyRootfs"] = False
    elif change == "network":
        host["NetworkMode"] = "host"
    elif change == "capabilities":
        host["CapDrop"] = []
    elif change == "privilege-gain":
        host["SecurityOpt"] = []
    if change:
        with pytest.raises(RuntimeError):
            module.verify_security(raw)
    else:
        module.verify_security(raw)
