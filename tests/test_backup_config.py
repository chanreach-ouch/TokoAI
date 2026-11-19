"""Backup configuration must fail closed before filesystem or database effects."""
import json
import asyncio
from unittest.mock import AsyncMock

import pytest

from app.ops import backup as module

DSN = "postgresql+asyncpg://fixture:fixture-only@127.0.0.1:55439/tokoai_payment_test"


@pytest.mark.parametrize("dsn", [
    "sqlite:///fixture", "postgresql:///fixture", "postgresql://fixture@localhost/",
    "postgresql://localhost/fixture", DSN + "?host=other", DSN + "?service=other",
    DSN + "?sslmode=require&ssl=disable", DSN + "?sslmode=invalid",
])
def test_ambiguous_targets_and_options_are_rejected(dsn):
    with pytest.raises(ValueError):
        module.pg_environment(dsn)


def test_inherited_libpq_settings_cannot_override_explicit_target(monkeypatch):
    for name in ("PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE", "PGOPTIONS", "PGPASSFILE", "PGSSLMODE", "PGSSLROOTCERT"):
        monkeypatch.setenv(name, "unrelated-fixture-setting")
    env = module.pg_environment(DSN)
    assert env["PGHOST"] == "127.0.0.1" and env["PGDATABASE"] == "tokoai_payment_test"
    assert not any(env.get(name) == "unrelated-fixture-setting" for name in env if name.startswith("PG"))
    assert env["PGPASSWORD"] == "fixture-only"


def test_explicit_tls_configuration_is_preserved():
    env = module.pg_environment(DSN + "?sslmode=verify-full&sslrootcert=fixture-ca")
    assert env["PGSSLMODE"] == "verify-full" and env["PGSSLROOTCERT"] == "fixture-ca"


@pytest.mark.asyncio
async def test_invalid_target_has_no_file_or_subprocess_effects(monkeypatch, tmp_path):
    run = AsyncMock()
    monkeypatch.setattr(module, "run_tool", run)
    with pytest.raises(ValueError):
        await module.backup("postgresql:///unspecified", tmp_path / "new/archive.dump")
    run.assert_not_awaited()
    assert not (tmp_path / "new").exists()


@pytest.mark.asyncio
async def test_retained_manifest_is_not_overwritten_or_queried(monkeypatch, tmp_path):
    archive = tmp_path / "archive.dump"
    manifest = tmp_path / "archive.dump.json"
    manifest.write_text("retained metadata")
    run = AsyncMock()
    monkeypatch.setattr(module, "run_tool", run)
    with pytest.raises(FileExistsError):
        await module.backup(DSN, archive)
    run.assert_not_awaited()
    assert not archive.exists() and manifest.read_text() == "retained metadata"


@pytest.mark.asyncio
async def test_restore_rejects_unknown_format_before_connection(monkeypatch, tmp_path):
    archive = tmp_path / "archive.dump"
    archive.write_bytes(b"synthetic fixture")
    (tmp_path / "archive.dump.json").write_text(json.dumps({"format": "unknown"}))
    connect = AsyncMock()
    monkeypatch.setattr(module.asyncpg, "connect", connect)
    with pytest.raises(ValueError, match="format"):
        await module.restore_disposable(DSN, archive)
    connect.assert_not_awaited()


@pytest.mark.asyncio
async def test_stalled_tool_is_bounded_and_only_owned_client_is_terminated(monkeypatch):
    class Child:
        returncode = None
        killed = False
        async def communicate(self):
            await asyncio.Event().wait()
        def kill(self):
            self.killed = True
        async def wait(self):
            self.returncode = 1
    child = Child()
    monkeypatch.setattr(module, "tool", lambda _: "unused-fixture-pg-dump")
    monkeypatch.setattr(module.asyncio, "create_subprocess_exec", AsyncMock(return_value=child))
    with pytest.raises(TimeoutError):
        await module.run_tool("pg_dump", [], DSN, timeout=0.01)
    assert child.killed and child.returncode == 1
