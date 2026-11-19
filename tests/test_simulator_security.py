"""Fixture-only simulator checks: no actual webhook/model/provider is contacted."""

import ast
import hashlib
import hmac
import importlib
import json
from pathlib import Path
import secrets

import httpx
import pytest

import simulate_tiktok_chat as simulator


@pytest.fixture
def configuration():
    return {
        "APP_ENV": "test",
        "TOKOAI_SIMULATOR_ENABLED": "1",
        "TOKOAI_SIMULATOR_SECRET": secrets.token_urlsafe(48),
        "TOKOAI_SIMULATOR_URL": "http://127.0.0.1:8000/api/v1/webhooks/tiktok/",
        "TOKOAI_SIMULATOR_BUYER_ID": "test-buyer",
        "TOKOAI_SIMULATOR_RECIPIENT_ID": "test-shop",
    }


@pytest.mark.parametrize(
    "name",
    [
        "APP_ENV",
        "TOKOAI_SIMULATOR_ENABLED",
        "TOKOAI_SIMULATOR_SECRET",
        "TOKOAI_SIMULATOR_URL",
        "TOKOAI_SIMULATOR_BUYER_ID",
        "TOKOAI_SIMULATOR_RECIPIENT_ID",
    ],
)
def test_missing_explicit_configuration_fails_without_runtime_secret_fallback(
    configuration, name
):
    configuration.pop(name)
    configuration["TIKTOK_APP_SECRET"] = secrets.token_urlsafe(48)
    with pytest.raises(simulator.SimulatorConfigurationError):
        simulator.load_config(configuration)


@pytest.mark.parametrize("environment", ["development", "staging", "production"])
def test_simulator_never_runs_in_other_environments(configuration, environment):
    configuration["APP_ENV"] = environment
    with pytest.raises(simulator.SimulatorConfigurationError):
        simulator.load_config(configuration)


@pytest.mark.parametrize("case", ["short", "whitespace", "non_ascii", "real_identity"])
def test_simulator_rejects_invalid_secret_and_non_fixture_identity(configuration, case):
    if case == "short":
        configuration["TOKOAI_SIMULATOR_SECRET"] = "x" * 31
    elif case == "whitespace":
        configuration["TOKOAI_SIMULATOR_SECRET"] += "\n"
    elif case == "non_ascii":
        configuration["TOKOAI_SIMULATOR_SECRET"] += chr(0x1780)
    else:
        configuration["TOKOAI_SIMULATOR_RECIPIENT_ID"] = "unverified-real-shop"
    with pytest.raises(simulator.SimulatorConfigurationError):
        simulator.load_config(configuration)


@pytest.mark.parametrize(
    "url",
    [
        "https://provider.invalid/api/v1/webhooks/tiktok/",
        "http://localhost:8000/api/v1/webhooks/tiktok/",
        "http://127.0.0.1/api/v1/webhooks/tiktok/",
        "http://127.0.0.1:bad/api/v1/webhooks/tiktok/",
        "http://127.0.0.1:8000/api/v1/webhooks/tiktok/?key=fixture",
        "http://127.0.0.1:8000/api/v1/webhooks/tiktok/#fragment",
        "http://127.0.0.1:8000/../api/v1/webhooks/tiktok/",
        "http://127.0.0.1:8000/api/v1/webhooks/bakong/",
        "http://fixture:fixture@127.0.0.1:8000/api/v1/webhooks/tiktok/",
    ],
)
def test_simulator_rejects_unsafe_or_implicit_destinations(configuration, url):
    configuration["TOKOAI_SIMULATOR_URL"] = url
    with pytest.raises(simulator.SimulatorConfigurationError):
        simulator.load_config(configuration)


@pytest.mark.asyncio
async def test_simulator_import_and_missing_secret_do_not_construct_http_client(
    monkeypatch, capsys
):
    def forbidden(*args, **kwargs):
        pytest.fail("Simulator performed I/O before explicit configuration")

    monkeypatch.setattr(httpx, "AsyncClient", forbidden)
    importlib.reload(simulator)
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("TOKOAI_SIMULATOR_ENABLED", "1")
    monkeypatch.delenv("TOKOAI_SIMULATOR_SECRET", raising=False)
    monkeypatch.setenv("TIKTOK_APP_SECRET", secrets.token_urlsafe(48))
    assert await simulator.main([]) == 2
    assert "TOKOAI_SIMULATOR_SECRET" in capsys.readouterr().err


@pytest.mark.asyncio
async def test_argument_errors_never_echo_supplied_text(capsys):
    private = "--fixture-private-argument-marker"
    with pytest.raises(SystemExit) as stopped:
        await simulator.main([private])
    assert stopped.value.code == 2
    hidden = private not in capsys.readouterr().err
    assert hidden, "Argument parsing echoed supplied text"


@pytest.mark.asyncio
async def test_signature_uses_only_dedicated_test_secret_and_exact_bounded_body(
    configuration,
):
    config = simulator.load_config(configuration)
    assert config.secret not in repr(config)
    seen = []

    async def accept(request):
        expected = hmac.new(
            config.secret.encode(), request.content, hashlib.sha256
        ).hexdigest()
        valid = hmac.compare_digest(request.headers["x-tiktok-signature"], expected)
        assert valid, "Test signature mismatch"
        body = json.loads(request.content)
        assert body["recipient_id"] == "test-shop" and body["sender_id"] == "test-buyer"
        seen.append(request)
        return httpx.Response(200, json={"status": "accepted"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(accept)) as client:
        assert await simulator.send_simulation(config, "Synthetic message", client)
        with pytest.raises(simulator.SimulatorConfigurationError):
            await simulator.send_simulation(
                config, "x" * simulator.MAX_BODY_BYTES, client
            )
    assert len(seen) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,body",
    [
        (302, b""),
        (401, b"private response"),
        (200, b"not-json"),
        (200, b'{"status":"delivered"}'),
        (200, b"x" * (simulator.MAX_ACK_BYTES + 1)),
    ],
)
async def test_simulator_refuses_redirects_errors_and_false_success(
    configuration, status, body
):
    seen = []

    async def respond(request):
        seen.append(request)
        return httpx.Response(
            status, content=body, headers={"Location": "http://provider.invalid/"}
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(respond), follow_redirects=True
    ) as client:
        assert not await simulator.send_simulation(
            simulator.load_config(configuration), "Fixture", client
        )
    assert len(seen) == 1


@pytest.mark.asyncio
async def test_cli_never_prints_secret_message_or_response(
    configuration, monkeypatch, capsys
):
    for key, value in configuration.items():
        monkeypatch.setenv(key, value)
    original = httpx.AsyncClient

    async def respond(request):
        return httpx.Response(401, text=configuration["TOKOAI_SIMULATOR_SECRET"])

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kwargs: original(transport=httpx.MockTransport(respond), **kwargs),
    )
    message = "fixture-private-body-marker"
    assert await simulator.main([message]) == 1
    captured = capsys.readouterr()
    output = captured.out + captured.err
    hidden = all(
        value not in output
        for value in [configuration["TOKOAI_SIMULATOR_SECRET"], message]
    )
    assert hidden, "Simulator output exposed supplied material"


@pytest.mark.asyncio
async def test_connection_failure_never_prints_exception_details(
    configuration, monkeypatch, capsys
):
    for key, value in configuration.items():
        monkeypatch.setenv(key, value)
    original = httpx.AsyncClient

    async def fail(request):
        raise httpx.ConnectError(
            configuration["TOKOAI_SIMULATOR_SECRET"], request=request
        )

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kwargs: original(transport=httpx.MockTransport(fail), **kwargs),
    )
    assert await simulator.main([]) == 1
    hidden = configuration["TOKOAI_SIMULATOR_SECRET"] not in capsys.readouterr().err
    assert hidden, "Connection failure exposed exception details"


@pytest.mark.asyncio
async def test_fixture_simulator_reaches_real_hmac_boundary_without_business_or_provider_io(
    configuration, monkeypatch
):
    from unittest.mock import AsyncMock
    from app.config import settings
    from app.main import app
    from app.services.delivery import DisabledAdapter

    config = simulator.load_config(configuration)
    monkeypatch.setattr(settings, "TIKTOK_APP_SECRET", config.secret)
    monkeypatch.setattr(app.state.limiter, "enabled", False)
    durable = AsyncMock(return_value={"event_id": "fixture-event", "duplicate": False})
    notification = AsyncMock(return_value=False)
    monkeypatch.setattr("app.api.v1.tiktok_webhook.ingest", durable)
    monkeypatch.setattr("app.api.v1.tiktok_webhook.notify", notification)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app)) as client:
        assert await simulator.send_simulation(config, chr(0x1780) * 8, client)
    durable.assert_awaited_once()
    notification.assert_awaited_once()
    result = await DisabledAdapter().send(
        shop_id="test-shop",
        channel="tiktok",
        recipient_id="test-buyer",
        text="Fixture",
        command_id="test-action",
    )
    assert result.kind == "disabled" and result.provider_message_id is None


def test_critical_auth_bootstrap_and_simulator_never_have_nonempty_secret_defaults():
    root = Path(__file__).resolve().parents[1]
    paths = [
        "app/config.py",
        "app/core/auth.py",
        "app/core/bootstrap.py",
        "app/core/security.py",
        "app/api/v1/tiktok_webhook.py",
        "scripts/create_admin.py",
        "recreate_db.py",
        "local_fix_db.py",
        "simulate_tiktok_chat.py",
    ]
    fields = {
        "JWT_SECRET_KEY",
        "TIKTOK_APP_SECRET",
        "TIKTOK_ACCESS_TOKEN",
        "TOKOAI_BOOTSTRAP_PASSWORD",
        "TOKOAI_SIMULATOR_SECRET",
    }
    violations = []
    for name in paths:
        tree = ast.parse((root / name).read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = (
                    node.targets if isinstance(node, ast.Assign) else [node.target]
                )
                if any(isinstance(t, ast.Name) and t.id in fields for t in targets):
                    if not (
                        isinstance(node.value, ast.Constant)
                        and node.value.value in {"", None}
                    ):
                        violations.append((name, node.lineno))
            if isinstance(node, ast.Call):
                function = ast.unparse(node.func)
                if function.endswith(("getenv", "environ.get", "get")) and node.args:
                    key = node.args[0]
                    if isinstance(key, ast.Constant) and key.value in fields:
                        defaults = [
                            *node.args[1:],
                            *(k.value for k in node.keywords if k.arg == "default"),
                        ]
                        if any(
                            not isinstance(d, ast.Constant) or d.value not in {"", None}
                            for d in defaults
                        ):
                            violations.append((name, node.lineno))
                if (
                    function.endswith("get_password_hash")
                    and node.args
                    and isinstance(node.args[0], ast.Constant)
                ):
                    violations.append((name, node.lineno))
                if (
                    isinstance(node.func, ast.Attribute)
                    and node.func.attr == "hashpw"
                    and node.args
                    and isinstance(node.args[0], ast.Constant)
                ):
                    violations.append((name, node.lineno))
    assert not violations, (
        "Critical credential defaults/bootstrap inputs must come from explicit configuration"
    )
