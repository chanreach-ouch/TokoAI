"""A stop request must never become an arbitrary process/container operation."""

import json
import pytest
from scripts.dev import local


def test_stop_rejects_unowned_paths_and_receipts(tmp_path, monkeypatch):
    monkeypatch.setattr(local, "ROOT", tmp_path)
    folder = tmp_path / ".venv/tokoai-ci-preview"
    folder.mkdir(parents=True)
    (folder / "local-dev.json").write_text(
        json.dumps({"kind": "another-task", "root": str(folder)})
    )
    with pytest.raises(ValueError):
        local.stop_request(folder)
    assert not (folder / "owner-stop-request").exists()
    with pytest.raises(ValueError):
        local.stop_request(tmp_path)


def test_stop_signals_only_the_validated_session_marker(tmp_path, monkeypatch):
    monkeypatch.setattr(local, "ROOT", tmp_path)
    folder = tmp_path / ".venv/tokoai-ci-preview"
    folder.mkdir(parents=True)
    (folder / "local-dev.json").write_text(
        json.dumps(
            {"kind": "tokoai-fresh-local-preview-v2", "root": str(folder.resolve())}
        )
    )
    local.stop_request(folder)
    assert (folder / "owner-stop-request").read_text() == "stop"
    local.stop_request(folder)  # Idempotent signal, no child/Docker command.
