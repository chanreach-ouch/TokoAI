"""Minimal runtime checks detect missing/incompatible active requirements."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest


def checker():
    spec = importlib.util.spec_from_file_location("integrity_test", Path(__file__).parents[1] / "scripts/ci/dependency_integrity.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


def package(name, version, requires=()):
    return SimpleNamespace(metadata={"Name": name}, version=version, requires=requires)


@pytest.mark.parametrize("dependencies", [[], [package("child", "1.9")]])
def test_missing_or_incompatible_requirements_fail(dependencies):
    with pytest.raises(RuntimeError, match="inconsistent"):
        checker()([package("parent", "1", ["child>=2"]), *dependencies])


def test_platform_markers_and_normalized_names_are_honored():
    result = checker()([package("parent", "1", ["Child_Package>=2", 'optional; extra == "unselected"', 'foreign; python_version < "2.0"']), package("child-package", "2.1")])
    assert result == {"checked_distributions": 2, "dependency_errors": 0}
