"""Production preflight and TLS consumers must fail closed without exposing values."""

import base64
import json
import os
from pathlib import Path
import ssl
import subprocess
import sys
from types import SimpleNamespace

from pydantic import SecretStr
import pytest

from app.core.runtime_config import production_errors, validate_runtime
from app.core.transport import arq_settings, database_options, redis_options


def production(tmp_path):
    return SimpleNamespace(
        APP_ENV="production",
        FRONTEND_URL="https://merchant.example.invalid",
        SESSION_COOKIE_SECURE=True,
        API_ALLOWED_HOSTS=["api.example.invalid"],
        JWT_SECRET_KEY=SecretStr("J7aB1cD8eF2gH9iK3mN0pQ4rS5tU6vW8"),
        OPS_METRICS_TOKEN=SecretStr("M8bC2dE9fG3hI0jL4nP1qR5sT6uV7wX9"),
        MESSAGING_CREDENTIAL_KEYS=SecretStr(
            json.dumps({"v1": base64.b64encode(bytes(range(32))).decode()})
        ),
        MESSAGING_ACTIVE_KEY="v1",
        UPLOAD_ROOT=tmp_path,
        DATABASE_URL="postgresql+asyncpg://app:testing-only@postgres.invalid/app?ssl=verify-full",
        REDIS_URL="rediss://app:testing-only@redis.invalid:6379/0",
        DATABASE_TLS_CA_FILE=None,
        REDIS_TLS_CA_FILE=None,
        READINESS_REQUIRE_WORKER=True,
        GEMINI_API_KEY="synthetic-no-provider-access",
    )


def test_complete_configuration_is_only_a_local_preflight(tmp_path):
    config = production(tmp_path)
    validate_runtime(config, {"FORWARDED_ALLOW_IPS": "127.0.0.1,::1"})
    assert production_errors(config, {"FORWARDED_ALLOW_IPS": "127.0.0.1"}) == []


@pytest.mark.parametrize(
    "field,value",
    [
        ("DATABASE_URL", "postgresql+asyncpg://app:secret@db/app"),
        ("DATABASE_URL", "postgresql+asyncpg://app:secret@db/app?ssl=require"),
        (
            "DATABASE_URL",
            "postgresql+asyncpg://app:secret@db/app?ssl=verify-full&sslmode=disable",
        ),
        ("REDIS_URL", "redis://app:secret@redis/0"),
        ("REDIS_URL", "rediss://default:secret@redis/0"),
        ("REDIS_URL", "rediss://%64efault:secret@redis/0"),
        ("REDIS_URL", "rediss://app@redis/0"),
        ("REDIS_URL", "rediss://app:secret@redis/0?ssl_cert_reqs=none"),
        ("API_ALLOWED_HOSTS", []),
        ("API_ALLOWED_HOSTS", ["*"]),
        ("API_ALLOWED_HOSTS", ["https://api.invalid"]),
        ("FRONTEND_URL", "https://*.invalid"),
        ("FRONTEND_URL", "https://x.invalid/path"),
        ("SESSION_COOKIE_SECURE", False),
        ("READINESS_REQUIRE_WORKER", False),
        ("JWT_SECRET_KEY", SecretStr("change-me-to-a-random-secret-at-least-32-bytes")),
        ("OPS_METRICS_TOKEN", SecretStr("a" * 48)),
        ("MESSAGING_CREDENTIAL_KEYS", SecretStr('{"v1":"bad"}')),
        ("MESSAGING_ACTIVE_KEY", "absent"),
        ("UPLOAD_ROOT", Path("relative/media")),
    ],
)
def test_insecure_production_fields_are_rejected_without_values(tmp_path, field, value):
    config = production(tmp_path)
    setattr(config, field, value)
    with pytest.raises(RuntimeError) as result:
        validate_runtime(config, {"FORWARDED_ALLOW_IPS": "127.0.0.1"})
    assert "testing-only" not in str(result.value)
    assert "secret@" not in str(result.value)


@pytest.mark.parametrize(
    "environment",
    [
        {},
        {"FORWARDED_ALLOW_IPS": "*"},
        {"FORWARDED_ALLOW_IPS": "10.0.0.0/8"},
        {"FORWARDED_ALLOW_IPS": "127.0.0.1", "DEBUG": "true"},
        {"FORWARDED_ALLOW_IPS": "127.0.0.1", "TOKOAI_TEST_POSTGRES_URL": "private-dsn"},
        {"FORWARDED_ALLOW_IPS": "127.0.0.1", "TOKOAI_SYNTHETIC_ONLY": "1"},
    ],
)
def test_production_rejects_unreviewed_proxy_debug_and_test_controls(
    tmp_path, environment
):
    with pytest.raises(RuntimeError):
        validate_runtime(production(tmp_path), environment)


def test_independent_secret_material_not_just_different_field_names(tmp_path):
    config = production(tmp_path)
    config.OPS_METRICS_TOKEN = config.JWT_SECRET_KEY
    assert "OPS_METRICS_TOKEN" in production_errors(config, {})
    config = production(tmp_path)
    config.MESSAGING_CREDENTIAL_KEYS = SecretStr(
        json.dumps(
            {
                "v1": base64.b64encode(
                    config.JWT_SECRET_KEY.get_secret_value().encode()
                ).decode()
            }
        )
    )
    assert "MESSAGING_CREDENTIAL_KEYS" in production_errors(config, {})


def test_postgres_context_checks_certificate_and_hostname(tmp_path):
    url, options = database_options(production(tmp_path))
    assert not url.query
    assert options["ssl"].verify_mode == ssl.CERT_REQUIRED
    assert options["ssl"].check_hostname
    assert options["ssl"].minimum_version >= ssl.TLSVersion.TLSv1_2


def test_both_redis_clients_verify_hostname_and_share_ca(tmp_path):
    config = production(tmp_path)
    config.REDIS_TLS_CA_FILE = tmp_path / "reviewed.pem"
    options = redis_options(config)
    arq = arq_settings(config)
    assert options["ssl_cert_reqs"] == arq.ssl_cert_reqs == "required"
    assert options["ssl_check_hostname"] and arq.ssl_check_hostname
    assert options["ssl_ca_certs"] == arq.ssl_ca_certs == str(config.REDIS_TLS_CA_FILE)


def test_arq_uri_credentials_match_redis_py_decoding(tmp_path):
    config = production(tmp_path)
    config.REDIS_URL = "rediss://team%2Dapp:temporary%40value%3A1@redis.invalid/0"
    arq = arq_settings(config)
    assert arq.username == "team-app" and arq.password == "temporary@value:1"


def test_test_transport_keeps_owned_plaintext_fixture_support(tmp_path):
    config = production(tmp_path)
    config.APP_ENV = "test"
    config.DATABASE_URL = "postgresql+asyncpg://fixture:fake@postgres/test"
    config.REDIS_URL = "redis://fixture:fake@redis/0"
    validate_runtime(config, {"TOKOAI_SYNTHETIC_ONLY": "1"})
    assert database_options(config) == (config.DATABASE_URL, {})
    assert redis_options(config) == {}
    assert not arq_settings(config).ssl


def test_actual_production_app_hides_docs_rejects_foreign_hosts_and_adds_headers(
    tmp_path,
):
    config = production(tmp_path)
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {
            "PATH",
            "SYSTEMROOT",
            "WINDIR",
            "TEMP",
            "TMP",
            "COMSPEC",
            "PATHEXT",
            "PYTHONPATH",
            "TOKOAI_CI_NETWORK",
            "TOKOAI_CI_PG_IP",
        }
    }
    # Keep an existing synthetic egress guard in an isolated Linux test process,
    # but it is not a permitted production startup control. No requests use I/O.
    env.pop("TOKOAI_CI_NETWORK", None)
    env.update(
        APP_ENV="production",
        DATABASE_URL=config.DATABASE_URL,
        REDIS_URL=config.REDIS_URL,
        JWT_SECRET_KEY=config.JWT_SECRET_KEY.get_secret_value(),
        OPS_METRICS_TOKEN=config.OPS_METRICS_TOKEN.get_secret_value(),
        MESSAGING_CREDENTIAL_KEYS=config.MESSAGING_CREDENTIAL_KEYS.get_secret_value(),
        MESSAGING_ACTIVE_KEY="v1",
        FRONTEND_URL=config.FRONTEND_URL,
        SESSION_COOKIE_SECURE="true",
        API_ALLOWED_HOSTS='["api.example.invalid"]',
        UPLOAD_ROOT=str(tmp_path),
        FORWARDED_ALLOW_IPS="127.0.0.1",
        GEMINI_API_KEY=config.GEMINI_API_KEY,
        PYTHONDONTWRITEBYTECODE="1",
    )
    program = """
import asyncio,httpx
from app.main import app
async def verify():
 async with app.router.lifespan_context(app):
  async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='https://api.example.invalid') as client:
   assert (await client.get('/health/live')).status_code==200
   for path in ['/docs','/redoc','/openapi.json']:assert (await client.get(path)).status_code==404
   assert (await client.get('/health/live',headers={'Host':'foreign.invalid'})).status_code==400
   response=await client.get('/api/v1/not-a-route')
   assert response.headers['x-frame-options']=='DENY'
   assert response.headers['cache-control']=='no-store'
   assert "frame-ancestors 'none'" in response.headers['content-security-policy']
asyncio.run(verify())
"""
    result = subprocess.run(
        [sys.executable, "-B", "-c", program], env=env, capture_output=True, timeout=30
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-1000:]


def test_preflight_missing_required_input_is_redacted_structured_failure():
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {
            "PATH",
            "SYSTEMROOT",
            "WINDIR",
            "TEMP",
            "TMP",
            "COMSPEC",
            "PATHEXT",
            "PYTHONPATH",
        }
    }
    env.update(
        APP_ENV="production",
        JWT_SECRET_KEY="DO-NOT-ECHO-BATCH10",
        PYTHONDONTWRITEBYTECODE="1",
    )
    result = subprocess.run(
        [sys.executable, "-B", "-m", "app.ops.validate_config"],
        env=env,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 1 and json.loads(result.stdout)["status"] == "FAIL"
    assert b"DO-NOT-ECHO" not in result.stdout + result.stderr
    assert b"Traceback" not in result.stderr


def test_preflight_refuses_development_without_connecting():
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {
            "PATH",
            "SYSTEMROOT",
            "WINDIR",
            "TEMP",
            "TMP",
            "COMSPEC",
            "PATHEXT",
            "PYTHONPATH",
        }
    }
    env.update(
        APP_ENV="development",
        DATABASE_URL="postgresql+asyncpg://fake:fake@127.0.0.1:1/unused",
        PYTHONDONTWRITEBYTECODE="1",
    )
    result = subprocess.run(
        [sys.executable, "-B", "-m", "app.ops.validate_config"],
        env=env,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 1 and json.loads(result.stdout)["status"] == "FAIL"
