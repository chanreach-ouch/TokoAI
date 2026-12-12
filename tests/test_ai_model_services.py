"""Native SDK calls are mocked; no live quality, usage or cost is inferred."""

import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from app.services import gemini, persona_learner
from pydantic import ValidationError
from app.api.v1.products import CatalogAmounts


def test_usage_metrics_only_record_observed_integer_metadata_and_fixed_outcomes(
    monkeypatch,
):
    from collections import Counter
    from app.agent import telemetry

    monkeypatch.setattr(telemetry, "COUNTS", Counter())
    telemetry.record(
        "ok",
        3,
        SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=7, candidates_token_count=3
            ),
            text="PRIVATE-CONTENT",
        ),
    )
    telemetry.record(
        "ok",
        1,
        SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=True, candidates_token_count=-1
            )
        ),
    )
    values = telemetry.metrics()
    assert (
        values["tokoai_ai_observed_input_tokens_total"] == 7
        and values["tokoai_ai_observed_output_tokens_total"] == 3
    )
    assert values["tokoai_ai_ok_total"] == 2 and "PRIVATE" not in str(values)
    with pytest.raises(ValueError):
        telemetry.record("customer-supplied-label")


@pytest.mark.asyncio
async def test_operations_metrics_include_ai_aggregates_behind_independent_auth(
    monkeypatch,
):
    from collections import Counter
    from pydantic import SecretStr
    from fastapi import HTTPException
    from app.agent import telemetry
    from app.api.v1 import operations

    monkeypatch.setattr(telemetry, "COUNTS", Counter({"tokoai_ai_ok_total": 2}))
    monkeypatch.setattr(
        operations.settings,
        "OPS_METRICS_TOKEN",
        SecretStr("synthetic-operations-token-" + "x" * 32),
    )

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def execute(self, *args):
            return SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: []))

    monkeypatch.setattr(operations, "AsyncSessionLocal", Session)
    monkeypatch.setattr(operations.redis_pool, "zcard", AsyncMock(return_value=0))
    monkeypatch.setattr(
        operations.redis_pool, "get", AsyncMock(return_value="j_failed=0")
    )
    with pytest.raises(HTTPException) as error:
        await operations.collect_metrics("Bearer wrong")
    assert error.value.status_code == 403
    value = await operations.collect_metrics(
        "Bearer synthetic-operations-token-" + "x" * 32
    )
    assert "tokoai_ai_ok_total 2" in value and "synthetic-operations-token" not in value


@pytest.mark.parametrize(
    "body",
    [
        {"price": None},
        {"price": float("nan")},
        {"price": float("inf")},
        {"price": 0},
        {"price": 1.001},
        {"price": 10, "stock": True},
        {"price": 10, "stock": -1},
        {"price": 10, "stock": 1.5},
    ],
)
def test_image_draft_cannot_create_unpriced_or_invalid_catalog_stock(body):
    with pytest.raises(ValidationError):
        CatalogAmounts.model_validate(body)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "values", [[0.0] * 768, [float("nan")] * 768, [0.1] * 767, [0.1] * 768]
)
async def test_embedding_uses_async_existing_model_and_rejects_invalid_vectors(
    monkeypatch, values
):
    call = AsyncMock(
        return_value=SimpleNamespace(embeddings=[SimpleNamespace(values=values)])
    )
    monkeypatch.setattr(
        gemini,
        "client",
        SimpleNamespace(
            aio=SimpleNamespace(models=SimpleNamespace(embed_content=call))
        ),
    )
    result = await gemini.embed_text("Synthetic tee")
    assert (result is not None) == (len(values) == 768 and values[0] == 0.1)
    assert (
        call.await_count == 1
        and call.call_args.kwargs["model"] == "gemini-embedding-001"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Visible tee", "price": None, "min_negotiation_price": None},
        {"name": "Visible tee", "price": 18.0},
        {"name": "Visible tee", "payment_status": "PAID"},
    ],
)
async def test_vision_only_accepts_bounded_drafts_without_invented_prices(
    monkeypatch, payload
):
    call = AsyncMock(return_value=SimpleNamespace(text=json.dumps(payload)))
    monkeypatch.setattr(
        gemini,
        "client",
        SimpleNamespace(
            aio=SimpleNamespace(models=SimpleNamespace(generate_content=call))
        ),
    )
    if payload.get("price") is None and "payment_status" not in payload:
        result = await gemini.extract_vision_data(b"fixture", "image/png")
        assert result["price"] is None and result["min_negotiation_price"] is None
    else:
        with pytest.raises(ValueError, match="no product facts"):
            await gemini.extract_vision_data(b"fixture", "image/png")
    config = call.call_args.kwargs["config"]
    assert (
        config.max_output_tokens == 512
        and config.automatic_function_calling.disable is True
    )
    assert call.await_count == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("service", ["vision", "persona"])
async def test_provider_errors_are_redacted_and_no_fabricated_draft_is_returned(
    monkeypatch, service
):
    module = gemini if service == "vision" else persona_learner
    call = AsyncMock(side_effect=RuntimeError("SECRET-KEY-DO-NOT-ECHO"))
    monkeypatch.setattr(
        module,
        "client",
        SimpleNamespace(
            aio=SimpleNamespace(models=SimpleNamespace(generate_content=call))
        ),
    )
    with pytest.raises(ValueError) as error:
        if service == "vision":
            await gemini.extract_vision_data(b"fixture", "image/png")
        else:
            await persona_learner.extract_seller_persona_from_transcripts(
                "synthetic only"
            )
    assert "SECRET" not in str(error.value) and call.await_count == 1
