"""Migration evaluation must refuse ambiguous resources before any connection."""
import importlib.util
import io
from pathlib import Path
from types import SimpleNamespace
import sys
import tarfile

import pytest


@pytest.fixture
def modules(monkeypatch):
    root = Path(__file__).parents[1]
    monkeypatch.syspath_prepend(str(root / "scripts/ci"))
    result = []
    for name in ("integration", "integration_inside"):
        spec = importlib.util.spec_from_file_location("evaluation_test_" + name, root / "scripts/ci" / (name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result.append(module)
    return result


@pytest.mark.parametrize("size", [0, -1, 64 * 2**20 + 1])
def test_dump_export_rejects_empty_or_excessive_archives_before_read(modules, tmp_path, size):
    docker = SimpleNamespace(call=lambda *a: str(size).encode())
    with pytest.raises(RuntimeError):
        modules[0].export_dump(docker, "owned", "/tmp/fixture.dump", tmp_path / "new.dump")
    assert not (tmp_path / "new.dump").exists()


@pytest.mark.parametrize("actual", [99, 100, 101])
def test_dump_stream_is_bounded_and_detects_changes(modules, monkeypatch, tmp_path, actual):
    module = modules[0]
    docker = SimpleNamespace(argv=["docker"], call=lambda *a: b"100")
    def run(args, **kwargs):
        assert args[-4:] == ["head", "-c", "101", "/tmp/fixture.dump"]
        kwargs["stdout"].write(b"x" * actual)
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr(module.subprocess, "run", run)
    target = tmp_path / "new.dump"
    if actual == 100:
        module.export_dump(docker, "owned", "/tmp/fixture.dump", target)
    else:
        with pytest.raises(RuntimeError):
            module.export_dump(docker, "owned", "/tmp/fixture.dump", target)
    assert target.stat().st_size == actual  # Failed evidence is retained.


def test_dump_export_never_overwrites_retained_evidence(modules, tmp_path):
    docker = SimpleNamespace(call=lambda *a: b"100")
    target = tmp_path / "retained.dump"
    target.write_bytes(b"retained")
    with pytest.raises(FileExistsError):
        modules[0].export_dump(docker, "owned", "/tmp/fixture.dump", target)
    assert target.read_bytes() == b"retained"


@pytest.mark.parametrize("free,allowed", [(35 * 2**30, True), (35 * 2**30 - 1, False), (30 * 2**30, False)])
def test_incremental_forecast_preserves_reserve(modules, free, allowed):
    if allowed:
        modules[0].budget(free)
    else:
        with pytest.raises(RuntimeError):
            modules[0].budget(free)


@pytest.mark.parametrize("state_kind", ["historical", "different-pin", "different-image"])
def test_postgres_resume_never_relabels_retained_old_server(modules, state_kind):
    module = modules[0]
    state = {"postgres_image": module.POSTGRES_CANDIDATE, "postgres_image_id": "new-image"}
    if state_kind == "historical":
        state = {}
    elif state_kind == "different-pin":
        state["postgres_image"] = module.POSTGRES_BASELINE
    else:
        state["postgres_image_id"] = "old-image"
    with pytest.raises(RuntimeError, match="Cannot change PostgreSQL"):
        module.postgres_scope(state, module.POSTGRES_CANDIDATE, "new-image")


def test_postgres_resume_accepts_exact_saved_identity(modules):
    module = modules[0]
    module.postgres_scope({"postgres_image": module.POSTGRES_CANDIDATE, "postgres_image_id": "same"}, module.POSTGRES_CANDIDATE, "same")


@pytest.mark.parametrize("status,allowed", [("completed", True), ("error", True), ("running", False), ("unrecognized", False)])
def test_allocation_refuses_concurrent_or_unknown_builds(modules, monkeypatch, status, allowed):
    import json
    module = modules[0]
    monkeypatch.setattr(module.shutil, "disk_usage", lambda _: SimpleNamespace(free=36 * 2**30))
    class Docker:
        def call(self, *args):
            return (json.dumps({"status": status}) + "\n").encode()
    if allowed:
        module.allocation_guard(Docker())
    else:
        with pytest.raises(RuntimeError, match="Concurrent or unknown"):
            module.allocation_guard(Docker())


def test_postgres_selection_preserves_migrations_business_and_client_split(modules, monkeypatch, tmp_path):
    module = modules[1]
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv/pytest.xml").write_text('<testsuites><testsuite tests="1" failures="0" errors="0" skipped="0"/></testsuites>')
    calls = []
    def run(args, **kwargs):
        calls.append(args)
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr(module.subprocess, "run", run)
    result = module.tests(postgres_only=True)
    assert result["selection"] == "postgres-integration"
    command = calls[0]
    assert "tests/test_schema_reconciliation.py" in command
    assert "tests/test_orders_postgres.py" in command
    assert "tests/test_payments_postgres.py" in command
    assert "tests/test_backup_rehearsal.py" not in command
    assert "tests/" not in command


@pytest.mark.parametrize("stage", ["worker", "backup", "restore", "client"])
def test_noninitial_stage_cannot_bypass_full_test_gate_without_resume(modules, monkeypatch, stage):
    monkeypatch.setattr(sys, "argv", ["integration.py", "--candidate-state", "missing.json", "--client-image", "sha256:" + "a" * 64, "--resume-from", stage])
    with pytest.raises(RuntimeError, match="Noninitial stages"):
        modules[0].main()


@pytest.mark.parametrize("field,value", [("User", "0"), ("Labels", {}), ("RepoTags", ["tokoai_backend:latest"])])
def test_client_image_rejects_legacy_root_and_unowned_inputs(modules, field, value):
    image = {"Config": {"User": "10001:10001", "Labels": {"io.tokoai.ci.run": "a" * 32}}, "RepoTags": ["tokoai-ci-" + "a" * 12 + "-tests:test"]}
    if field == "RepoTags":
        image[field] = value
    else:
        image["Config"][field] = value
    with pytest.raises(RuntimeError):
        modules[0].client_image(image)


@pytest.mark.parametrize("mutation", [None, "different-base", "wrong-parent-receipt"])
def test_application_tools_layer_requires_exact_production_parent(modules, mutation):
    module = modules[0]
    base = {"Id": "sha256:" + "c" * 64, "RootFS": {"Layers": ["base", "application"]}}
    raw = {"Config": {"User": "10001:10001", "Labels": {module.LABEL: "a" * 32,
            "io.tokoai.ci.application.image": base["Id"]}},
           "RepoTags": ["tokoai-ci-" + "a" * 12 + "-tests:test"],
           "RootFS": {"Layers": ["base", "application", "git-and-test-tools"]}}
    if mutation == "different-base":
        raw["RootFS"]["Layers"][0] = "unreviewed"
    elif mutation == "wrong-parent-receipt":
        raw["Config"]["Labels"]["io.tokoai.ci.application.image"] = "unreviewed"
    if mutation:
        with pytest.raises(RuntimeError, match="exact reviewed"):
            module.application_test_image(raw, base)
    else:
        module.application_test_image(raw, base)


@pytest.mark.parametrize("change", ["production", "no-opt-in", "remote", "legacy-db", "wrong-user", "no-egress-guard"])
def test_migration_scope_fails_before_database_io(modules, monkeypatch, change):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("TOKOAI_SYNTHETIC_ONLY", "1")
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://fixture_admin:unused@postgres/tokoai_fixture_test")
    monkeypatch.setitem(sys.modules, "sitecustomize", SimpleNamespace(INSTALLED=True))
    if change == "production":
        monkeypatch.setenv("APP_ENV", "production")
    elif change == "no-opt-in":
        monkeypatch.delenv("TOKOAI_SYNTHETIC_ONLY")
    elif change == "remote":
        monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://fixture_admin:unused@remote.invalid/tokoai_fixture_test")
    elif change == "legacy-db":
        monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://fixture_admin:unused@postgres/tokoai")
    elif change == "wrong-user":
        monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://postgres:unused@postgres/tokoai_fixture_test")
    else:
        monkeypatch.setitem(sys.modules, "sitecustomize", SimpleNamespace(INSTALLED=False))
    with pytest.raises(RuntimeError):
        modules[1].require_scope()


@pytest.mark.parametrize("kind", ["traversal", "symlink", "device", "overwrite"])
def test_evidence_extraction_rejects_unsafe_members(modules, tmp_path, kind):
    archive = tmp_path / "fixture.tar"
    target = tmp_path / "private"
    target.mkdir()
    with tarfile.open(archive, "w") as stream:
        member = tarfile.TarInfo("../escape" if kind == "traversal" else "output")
        if kind == "symlink":
            member.type, member.linkname = tarfile.SYMTYPE, "../escape"
        elif kind == "device":
            member.type = tarfile.CHRTYPE
        else:
            member.size = 1
        stream.addfile(member, io.BytesIO(b"x") if member.isfile() else None)
    if kind == "overwrite":
        (target / "output").write_text("preserved")
    with pytest.raises((RuntimeError, FileExistsError)):
        modules[0].extract_evidence(archive, target)
    assert not (tmp_path / "escape").exists()
    if kind == "overwrite":
        assert (target / "output").read_text() == "preserved"
