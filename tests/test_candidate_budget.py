"""The reserve applies to projected peak, not merely starting capacity."""
import importlib.util
from pathlib import Path

import pytest


@pytest.mark.parametrize("free,peak,passes", [(30, 1, False), (40, 20, False), (60, 25, True), (55, 25, True), (60, 0, False)])
def test_peak_estimate_must_preserve_thirty_gib(monkeypatch, free, peak, passes):
    root = Path(__file__).parents[1]
    monkeypatch.syspath_prepend(str(root / "scripts/ci"))
    spec = importlib.util.spec_from_file_location("candidate_budget", root / "scripts/ci/candidate_build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if passes:
        module.storage_budget(free * 2**30, peak * 2**30)
    else:
        with pytest.raises(RuntimeError):
            module.storage_budget(free * 2**30, peak * 2**30)
