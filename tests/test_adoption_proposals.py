"""Review proposals on disposable source copies; never touch runtime resources."""
import asyncio
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def proposed(tmp_path_factory):
    reviewer = load(ROOT / "scripts/ops/adoption_review.py", "adoption_reviewer_test")
    return reviewer.materialize(tmp_path_factory.mktemp("proposals") / "new-review")[0]


def test_review_refuses_existing_destination_without_changing_it(tmp_path):
    reviewer = load(ROOT / "scripts/ops/adoption_review.py", "adoption_reviewer_existing")
    kept = tmp_path / "retained.txt"
    kept.write_text("retained")
    with pytest.raises(ValueError):
        reviewer.materialize(tmp_path)
    assert kept.read_text() == "retained"


def test_paired_proposal_retains_client_executables_and_minimal_app(proposed):
    config = (proposed / "Dockerfile.ci").read_text()
    stages = config.split(" AS synthetic\n", 1)[1].split("# Test-only native client stage", 1)
    assert "apt-get" not in stages[0] and "pg_dump" not in stages[0]
    assert "AS pgclients" in stages[1] and '"--clients"' in stages[1]
    assert config.rstrip().endswith("FROM synthetic AS tests")
    assert "pg_dump" in stages[1] and "pg_restore" in stages[1]
    assert "apk add" in stages[1] and "FROM ${PG_IMAGE} AS pgtools" in config
    app = (proposed / "Dockerfile.backend").read_text()
    assert "pg_dump" not in app and "apt-get" not in app
    assert "--require-hashes" in app and "USER 10001:10001" in app


@pytest.mark.parametrize("mode", [[], ["--clients"]])
def test_proposed_runner_executes_both_groups_without_duplicate_bootstrap(proposed, monkeypatch, tmp_path, mode):
    monkeypatch.syspath_prepend(str(proposed / "scripts/ci"))
    runner = load(proposed / "scripts/ci/inside.py", "proposed_inside_test")
    native = load(proposed / "scripts/ci/native_probe.py", "proposed_native_test")
    monkeypatch.setitem(sys.modules, "native_probe", native)
    monkeypatch.setattr(native, "main", lambda: {"synthetic_native_probe": True})
    integrity = load(proposed / "scripts/ci/dependency_integrity.py", "proposed_integrity_test")
    monkeypatch.setitem(sys.modules, "dependency_integrity", integrity)
    monkeypatch.setattr(integrity, "check", lambda: {"dependency_errors": 0})
    called = []
    async def initialize():
        called.append("initialize")
        return {"head": "20261109_0006"}
    async def clients():
        called.append("clients")
        return {"head": "20261109_0006"}
    runner.RESULTS = tmp_path / "results"
    runner.RESULTS.mkdir()
    (runner.RESULTS / "pytest.xml").write_text('<testsuites><testsuite tests="2" failures="0" errors="0" skipped="0"/></testsuites>')
    monkeypatch.setattr(runner, "initialize", initialize)
    monkeypatch.setattr(runner, "validate_client_target", clients)
    monkeypatch.setattr(runner.sys, "argv", ["inside.py", *mode])
    monkeypatch.setattr(runner.subprocess, "check_output", lambda *a, **k: "pg_tool (PostgreSQL) 16.15")
    commands = []
    def run(args, **kwargs):
        commands.append(args)
        return SimpleNamespace(returncode=0, stdout=b"")
    monkeypatch.setattr(runner.subprocess, "run", run)
    monkeypatch.chdir(proposed)
    assert runner.main() == 0
    assert called == (["clients"] if mode else ["initialize"])
    command = commands[-1]
    assert ("tests/test_backup_rehearsal.py" in command) is bool(mode)
    assert ("--ignore=tests/test_backup_rehearsal.py" in command) is not bool(mode)


@pytest.mark.parametrize("change", ["production", "old-db", "no-retention", "wrong-ip", "nonempty"])
def test_client_scope_checks_fail_closed(proposed, monkeypatch, change):
    monkeypatch.syspath_prepend(str(proposed / "scripts/ci"))
    runner = load(proposed / "scripts/ci/inside.py", "proposed_scope_test")
    runner.sitecustomize = SimpleNamespace(INSTALLED=True)
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("TOKOAI_SYNTHETIC_ONLY", "1")
    monkeypatch.setenv("TOKOAI_KEEP_TEST_SCHEMAS", "1")
    monkeypatch.setenv("TOKOAI_TEST_POSTGRES_URL", "postgresql://fixture_admin:synthetic-only@127.0.0.1/tokoai_payment_test")
    monkeypatch.setenv("TOKOAI_CI_PG_IP", "127.0.0.1")
    if change == "production":
        monkeypatch.setenv("APP_ENV", "production")
    elif change == "old-db":
        monkeypatch.setenv("TOKOAI_TEST_POSTGRES_URL", "postgresql://fixture_admin:synthetic-only@127.0.0.1/tokoai")
    elif change == "no-retention":
        monkeypatch.delenv("TOKOAI_KEEP_TEST_SCHEMAS")
    calls = []
    class Connection:
        async def fetchval(self, sql):
            return ("127.0.0.2" if change == "wrong-ip" else "127.0.0.1") if "inet_server_addr" in sql else 1
        async def close(self):
            calls.append("closed")
    async def connect(*a, **k):
        calls.append("connect")
        return Connection()
    monkeypatch.setattr(runner.asyncpg, "connect", connect)
    monkeypatch.chdir(proposed)
    with pytest.raises(RuntimeError):
        asyncio.run(runner.validate_client_target())
    assert ("connect" in calls) is (change in {"wrong-ip", "nonempty"})
    if "connect" in calls:
        assert calls[-1] == "closed"
