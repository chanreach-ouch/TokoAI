"""Check installed runtime requirements without adding pip to a minimal image."""
import importlib.metadata
import json

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


def check(distributions=None):
    installed = list(importlib.metadata.distributions() if distributions is None else distributions)
    versions = {canonicalize_name(d.metadata["Name"]): d.version for d in installed}
    issues = []
    for distribution in installed:
        for value in distribution.requires or ():
            requirement = Requirement(value)
            if requirement.marker and not requirement.marker.evaluate({"extra": ""}):
                continue
            version = versions.get(canonicalize_name(requirement.name))
            if version is None or not requirement.specifier.contains(version, prereleases=True):
                issues.append(distribution.metadata["Name"] + ": " + requirement.name)
    if issues:
        raise RuntimeError("Runtime dependency requirements are inconsistent: " + ", ".join(sorted(issues)))
    return {"checked_distributions": len(installed), "dependency_errors": 0}


if __name__ == "__main__":
    print(json.dumps(check()))
