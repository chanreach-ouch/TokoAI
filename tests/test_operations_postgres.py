from unittest.mock import AsyncMock

import pytest
from pydantic import SecretStr

import test_payments_postgres as payments
from app.api.v1 import operations
from app.config import settings

payment_database = payments.payment_database


@pytest.mark.asyncio
async def test_metrics_require_independent_secret_and_aggregate_two_tenants(
    payment_database, monkeypatch
):
    sessions, _, _ = payment_database
    monkeypatch.setattr(operations, "AsyncSessionLocal", sessions)
    monkeypatch.setattr(
        settings,
        "OPS_METRICS_TOKEN",
        SecretStr("metrics-fixture-only-01234567890123456789"),
    )
    monkeypatch.setattr(operations.redis_pool, "zcard", AsyncMock(return_value=3))
    monkeypatch.setattr(
        operations.redis_pool,
        "get",
        AsyncMock(return_value="j_complete=2 j_failed=1 j_ongoing=0"),
    )
    from fastapi import HTTPException

    with pytest.raises(HTTPException) as error:
        await operations.metrics("Bearer merchant-JWT-is-not-an-ops-secret")
    assert error.value.status_code == 403
    data = await operations.metrics("Bearer metrics-fixture-only-01234567890123456789")
    assert "tokoai_arq_backlog 3\n" in data
    assert "tokoai_latest_worker_failed_jobs 1\n" in data
    assert "tokoai_payment_review 0\n" in data
    for owner in payment_database[1]:
        assert str(owner) not in data
    monkeypatch.setattr(
        operations.redis_pool,
        "get",
        AsyncMock(side_effect=RuntimeError("private connection data")),
    )
    with pytest.raises(HTTPException) as unavailable:
        await operations.metrics("Bearer metrics-fixture-only-01234567890123456789")
    assert (
        unavailable.value.status_code == 503
        and "private" not in unavailable.value.detail
    )
