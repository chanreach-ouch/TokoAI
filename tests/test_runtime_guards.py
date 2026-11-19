"""Production cannot accidentally inherit synthetic controls or test bootstrap."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.core.runtime_config import validate_test_controls


@pytest.mark.parametrize("environment", ["production", "staging", "development"])
@pytest.mark.parametrize("name", ["TOKOAI_SYNTHETIC_ONLY", "TOKOAI_CI_NETWORK", "TOKOAI_TEST_POSTGRES_URL", "TOKOAI_SIMULATOR_ENABLED", "TOKOAI_RUNTIME_FIXTURE"])
def test_non_test_runtime_rejects_active_fixture_controls(environment, name):
    with pytest.raises(RuntimeError, match="Test-only"):
        validate_test_controls(environment, {name: "synthetic-only-value"})


def test_test_runtime_has_no_authorization_bypass_and_can_use_explicit_fixtures():
    validate_test_controls("test", {"TOKOAI_SYNTHETIC_ONLY": "1"})
    validate_test_controls("production", {"TOKOAI_SYNTHETIC_ONLY": "0"})
    validate_test_controls("production", {"UNRELATED_SETTING": "1"})


def test_bootstrap_requires_explicit_test_marker_before_database_io(monkeypatch):
    from app.ops import bootstrap_test
    monkeypatch.setattr(bootstrap_test, "settings", SimpleNamespace(APP_ENV="test", DATABASE_URL="postgresql+asyncpg://unused@postgres/tokoai_payment_test"))
    monkeypatch.delenv("TOKOAI_SYNTHETIC_ONLY", raising=False)
    with pytest.raises(RuntimeError, match="only permitted"):
        bootstrap_test.main()


def test_infrastructure_generator_refuses_implicit_or_production_mode(monkeypatch, tmp_path):
    path = Path(__file__).resolve().parents[1] / "scripts/prepare_infra_test.py"
    spec = importlib.util.spec_from_file_location("prepare_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("TOKOAI_SYNTHETIC_ONLY", "1")
    with pytest.raises(RuntimeError, match="explicit synthetic"):
        module.main()
    assert list(tmp_path.iterdir()) == []


def test_alembic_has_no_static_credential_url():
    path = Path(__file__).resolve().parents[1] / "alembic.ini"
    assert not any(line.lstrip().startswith("sqlalchemy.url") for line in path.read_text().splitlines())
