"""Acceptance must reject false completion and irrelevant or changed evidence."""
import copy
from datetime import date
import hashlib
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("batch6_acceptance_test", Path(__file__).parents[1] / "scripts/ops/batch6_acceptance.py")
acceptance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acceptance)


@pytest.fixture
def checklist(tmp_path):
    (tmp_path / "proof.txt").write_text("synthetic proof")
    evidence = {"path": "proof.txt", "kind": "current", "scope": "synthetic fixture only", "verified_on": "2026-11-16", "sha256": hashlib.sha256((tmp_path / "proof.txt").read_bytes()).hexdigest()}
    return {"schema_version": 1, "batch": 6, "timezone": "Asia/Bangkok", "evaluated_on": "2026-11-16", "commit_baseline": "a" * 40, "batch_status": "PARTIAL", "deployment_authorized": False, "roadmap_batch7_started": False,
            "gates": [{"id": key, "requirement": value, "mandatory": True, "status": "BLOCKED", "evidence": [copy.deepcopy(evidence)], "last_verification_date": None, "remaining_blocker": "fixture unavailable", "required_approval": "owner", "next_action": "verify actual infrastructure"} for key, value in acceptance.REQUIREMENTS.items()]}


def check(document, root):
    return acceptance.validate(document, root, date(2026, 11, 16))


def test_valid_blocked_package_does_not_grant_release(checklist, tmp_path):
    result = check(checklist, tmp_path)
    assert not result["release_accepted"] and result["counts"] == {"BLOCKED": 27}


@pytest.mark.parametrize("change", ["complete", "omit", "optional", "duplicate", "rename", "deployment", "batch7", "future", "future-evidence", "unknown-status"])
def test_acceptance_criteria_cannot_be_weakened(checklist, tmp_path, change):
    if change == "complete":
        checklist["batch_status"] = "COMPLETE"
    elif change == "omit":
        checklist["gates"].pop()
    elif change == "optional":
        checklist["gates"][0]["mandatory"] = False
    elif change == "duplicate":
        checklist["gates"][-1] = checklist["gates"][0]
    elif change == "rename":
        checklist["gates"][0]["requirement"] = "easier condition"
    elif change in {"deployment", "batch7"}:
        checklist["deployment_authorized" if change == "deployment" else "roadmap_batch7_started"] = True
    elif change == "future":
        checklist["evaluated_on"] = "2099-01-01"
    elif change == "future-evidence":
        checklist["gates"][0]["evidence"][0]["verified_on"] = "2099-01-01"
    else:
        checklist["gates"][0]["status"] = "PREPARED"
    with pytest.raises(ValueError):
        check(checklist, tmp_path)


@pytest.mark.parametrize("kind", ["proposal", "reference", "no-evidence", "dated-wrong", "with-blocker"])
def test_plans_and_references_cannot_pass_operational_gates(checklist, tmp_path, kind):
    gate = checklist["gates"][0]
    gate.update(status="PASS", last_verification_date="2026-11-16", remaining_blocker="")
    if kind == "no-evidence":
        gate["evidence"] = []
    elif kind == "dated-wrong":
        gate["last_verification_date"] = "2026-11-15"
    elif kind == "with-blocker":
        gate["remaining_blocker"] = "still blocked"
    else:
        gate["evidence"][0]["kind"] = kind
    with pytest.raises(ValueError):
        check(checklist, tmp_path)


@pytest.mark.parametrize("path", ["../proof.txt", "/proof.txt", "C:/proof.txt", ".git/config", "missing.txt", "..\\proof.txt"])
def test_unsafe_or_missing_evidence_paths_fail(checklist, tmp_path, path):
    checklist["gates"][0]["evidence"][0]["path"] = path
    with pytest.raises(ValueError):
        check(checklist, tmp_path)


def test_changed_hashed_evidence_invalidates_acceptance(checklist, tmp_path):
    (tmp_path / "proof.txt").write_text("changed")
    with pytest.raises(ValueError):
        check(checklist, tmp_path)


def test_all_mandatory_verified_passes_are_required(checklist, tmp_path):
    for gate in checklist["gates"]:
        gate.update(status="PASS", last_verification_date="2026-11-16", remaining_blocker="")
    checklist["batch_status"] = "COMPLETE"
    assert check(checklist, tmp_path)["release_accepted"]
    checklist["gates"][-1].update(status="NOT_TESTED", remaining_blocker="not run")
    with pytest.raises(ValueError):
        check(checklist, tmp_path)
