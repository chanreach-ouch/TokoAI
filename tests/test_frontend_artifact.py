"""A runtime-only candidate cannot silently reuse an outdated app/dependency tree."""
import importlib.util
import json
from pathlib import Path

import pytest


@pytest.mark.parametrize("change", ["engine-only", "dependency", "source", "private-env", "test-only"])
def test_frozen_artifact_requires_unchanged_application_and_packages(tmp_path, monkeypatch, change):
    folder = Path(__file__).parents[1] / "scripts/ci"
    monkeypatch.syspath_prepend(str(folder))
    spec = importlib.util.spec_from_file_location("frontend_artifact_test", folder / "frontend_artifact.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    current, baseline = tmp_path / "current", tmp_path / "baseline"
    for root in (current, baseline):
        root.mkdir()
        (root / "package.json").write_text(json.dumps({"engines": {"node": "old"}, "dependencies": {"fixture": "1"}}))
        (root / "page.js").write_text("fixture source")
    (current / "package.json").write_text(json.dumps({"engines": {"node": "patched"}, "dependencies": {"fixture": "2" if change == "dependency" else "1"}}))
    files = ["package.json", "page.js"]
    if change == "source":
        (current / "page.js").write_text("changed source")
    elif change == "private-env":
        files.append(".env")
    elif change == "test-only":
        (current / "tests").mkdir()
        (current / "tests/probe.cjs").write_text("changed test-only harness")
        files.append("tests/probe.cjs")
    if change in {"engine-only", "test-only"}:
        module.validate_sources(current, baseline, files)
    else:
        with pytest.raises(RuntimeError):
            module.validate_sources(current, baseline, files)
