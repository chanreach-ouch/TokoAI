"""No implicit provider credential or SDK construction from missing settings."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from google import genai
import pytest

from app.config import Settings, settings


def load_rag():
    path = Path(__file__).parents[1] / "app/agent/rag.py"
    spec = importlib.util.spec_from_file_location("isolated_model_credential_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_model_key_has_no_nonempty_source_default():
    assert Settings.model_fields["GEMINI_API_KEY"].default == ""


@pytest.mark.parametrize("key", ["", " ", "\t\n"])
def test_missing_explicit_key_never_constructs_sdk_or_uses_ambient_credentials(monkeypatch, key):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", key)
    monkeypatch.setenv("GOOGLE_API_KEY", "synthetic-ambient-must-not-be-used")
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", "synthetic-path-must-not-be-opened")
    constructor = Mock(side_effect=AssertionError("SDK must not be constructed"))
    monkeypatch.setattr(genai, "Client", constructor)
    with pytest.raises(RuntimeError, match="must be explicitly configured"):
        load_rag()
    constructor.assert_not_called()


def test_explicit_key_preserves_native_sdk_configuration(monkeypatch):
    key = "synthetic-explicit-configuration"
    monkeypatch.setattr(settings, "GEMINI_API_KEY", key)
    client = SimpleNamespace()
    constructor = Mock(return_value=client)
    monkeypatch.setattr(genai, "Client", constructor)
    assert load_rag().client is client
    constructor.assert_called_once_with(api_key=key, http_options={"api_version": "v1beta", "timeout": 12000, "retry_options": {"attempts": 1}})
