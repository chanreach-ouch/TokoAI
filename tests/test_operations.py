import json
import logging
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.main import app
from app.core.observability import SafeJSONFormatter


def test_structured_logs_drop_credentials_customer_content_and_exception_text():
    record = logging.LogRecord(
        "arq.worker",
        logging.ERROR,
        "private",
        1,
        "Bearer secret customer phone address password",
        (),
        None,
    )
    record.request_id = "00000000-0000-4000-8000-000000000001"
    record.authorization = "JWT-private"
    record.exception = "private account"
    payload = SafeJSONFormatter().format(record)
    assert json.loads(payload)["event"] == "job_failed"
    for private in ["secret", "customer", "password", "JWT-private", "private account"]:
        assert private not in payload


@pytest.mark.asyncio
async def test_readiness_distinguishes_liveness_and_failed_dependencies():
    with (
        patch("app.api.v1.operations.database_ready", AsyncMock(return_value=False)),
        patch(
            "app.api.v1.operations.redis_pool.ping",
            AsyncMock(side_effect=RuntimeError("secret DSN")),
        ),
        patch("app.api.v1.operations.media_ready", return_value=False),
        patch("app.api.v1.operations.redis_pool.exists", AsyncMock(return_value=0)),
    ):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            assert (await client.get("/health/live")).status_code == 200
            response = await client.get("/health/ready")
            assert response.status_code == 503 and not any(
                response.json()["checks"].values()
            )
            assert "secret" not in response.text
            assert response.headers["x-request-id"]
            assert (await client.get("/internal/metrics")).status_code == 403


@pytest.mark.asyncio
async def test_readiness_requires_database_redis_media_and_worker():
    with (
        patch("app.api.v1.operations.database_ready", AsyncMock(return_value=True)),
        patch("app.api.v1.operations.redis_pool.ping", AsyncMock(return_value=True)),
        patch("app.api.v1.operations.media_ready", return_value=True),
        patch("app.api.v1.operations.redis_pool.exists", AsyncMock(return_value=1)),
    ):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.get("/health/ready")
            assert response.status_code == 200 and all(
                response.json()["checks"].values()
            )


@pytest.mark.asyncio
async def test_payment_denial_is_counted_without_logging_identity_or_payload(caplog):
    from app.core.observability import PAYMENT_ACTION_FAILURES

    before = PAYMENT_ACTION_FAILURES[401]
    with caplog.at_level(logging.INFO):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.post(
                "/api/v1/seller/shops/00000000-0000-4000-8000-000000000001/orders/1/confirm-payment",
                json={"private": "must-not-log"},
            )
    assert response.status_code == 401
    assert PAYMENT_ACTION_FAILURES[401] == before + 1
    assert response.headers["cache-control"] == "no-store"
    formatter = SafeJSONFormatter()
    logged = "\n".join(formatter.format(record) for record in caplog.records)
    assert "must-not-log" not in logged
    assert "00000000-0000-4000-8000-000000000001" not in logged
