"""Prevent optimistic release reports, omitted blockers and stale source manifests."""

import json

import pytest

from scripts.release import blockers, manifest
from scripts.release.check import assess


def test_all_inherited_gates_preserve_exact_identity_status_and_evidence():
    register = blockers.build()
    inherited = [r for r in register["entries"] if r["source_batch"] != 10]
    assert len(inherited) == 18
    expected = {
        g["id"]: g
        for _, _, g in blockers.source_gates(blockers.ROOT)
        if g["status"] != "PASS"
    }
    assert {r["id"]: r["original_gate"] for r in inherited} == expected
    assert register["counts"] == {
        "inherited_blockers": 18,
        "new_release_blockers": 3,
        "total": 21,
    }
    assert assess(register, {"status": "DRAFT-NO-GO"})["decision"] == "NO-GO"


@pytest.mark.parametrize(
    "mutation", ["remove", "resolve", "change-evidence", "drop-new"]
)
def test_gate_or_evidence_drift_rejects_synthetic_closure(mutation):
    register = blockers.build()
    if mutation == "remove":
        register["entries"].pop(0)
    elif mutation == "resolve":
        register["entries"][0]["status"] = "PASS"
    elif mutation == "change-evidence":
        register["entries"][0]["original_gate"]["evidence"] = []
    else:
        register["entries"].pop()
    with pytest.raises(ValueError):
        blockers.validate(register)


def test_blocker_dependencies_are_resolvable_not_circular():
    register = blockers.build()
    graph = {r["id"]: r["dependencies"] for r in register["entries"]}

    def visit(node, parents):
        assert node not in parents
        for dep in graph[node]:
            assert dep in graph
            visit(dep, parents | {node})

    for node in graph:
        visit(node, set())


def fixture_root(tmp_path):
    for name in manifest.REQUIRED:
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("bounded test source", encoding="utf-8")
    return tmp_path


def test_manifest_detects_recipe_lock_and_source_changes(tmp_path):
    root = fixture_root(tmp_path)
    code = root / "app/main.py"
    code.parent.mkdir()
    code.write_text("version=1")
    before = manifest.build(root)
    manifest.validate(before, root)
    code.write_text("version=2")
    with pytest.raises(ValueError):
        manifest.validate(before, root)
    assert before["production_images"]["status"] == "BLOCKED"
    assert not before["deployment_authorized"]


def test_missing_source_refuses_manifest(tmp_path):
    root = fixture_root(tmp_path)
    (root / "uv.lock").unlink()
    with pytest.raises(ValueError):
        manifest.build(root)


def test_manifest_never_reads_environment_or_private_data(tmp_path):
    root = fixture_root(tmp_path)
    (root / ".env").write_text("VERY_PRIVATE_VALUE=do-not-read")
    private = root / ".venv/private"
    private.mkdir(parents=True)
    (private / "secret.json").write_text("do-not-read")
    data = manifest.build(root)
    assert ".env" not in data["source_sha256"]
    assert "do-not-read" not in json.dumps(data)
    assert all(not p.startswith(".venv/") for p in data["source_sha256"])


def test_draft_artifacts_never_grant_go_even_if_a_caller_omits_blockers():
    assert assess({"entries": []}, {"status": "DRAFT-NO-GO"})["decision"] == "NO-GO"
