"""V2 presentation, context and bounded live-evaluation contract regressions."""

import argparse
from decimal import Decimal
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock
import uuid

import pytest
from app.agent.context import Context, contextual_query, preview_context
from app.agent.grounding import render_reply
from app.agent.language import analyze
from app.agent.retrieval import Retrieval, Hit
from app.api.v1.settings import SimulationRequest
from scripts.ai_quality import live_eval
from scripts.ai_quality.evaluate import grounding_oracle


def memory(*turns):
    return Context(
        uuid.uuid4(),
        "tiktok",
        "synthetic-v2",
        tuple(
            {"role": role, "text": text, "source_message_id": str(i)}
            for i, (role, text) in enumerate(turns)
        ),
    )


def test_budget_color_size_preferences_survive_category_followups():
    history = memory(
        ("user", "Do you have black shirts?"),
        ("assistant", '"Everyday shirt" costs $12.00.'),
        ("user", "Something under $15"),
        ("user", "What about white?"),
    )
    query = contextual_query(analyze("size L?"), history)
    assert query.concepts == ("shirt",) and query.budget_usd == Decimal(15)
    assert query.colors == ("White",) and query.sizes == ("L",)


def test_natural_names_have_a_scoped_resolution_hint_not_historical_fact_authority():
    query = contextual_query(
        analyze("second one"),
        memory(
            ("assistant", '"Everyday shirt" costs $0.01.\n"Linen shirt" costs $999.00.')
        ),
    )
    assert query.reference
    assert query.rewrites[-1]["rule"] == "context-name-reference-v3"
    assert query.rewrites[-1]["ordinal"] == 1
    assert not hasattr(query, "authorized_price")


def test_extended_preview_keeps_older_reference_without_creating_authority():
    history = [{"role": "user", "text": "V2-TEE-1 size L"}] + [
        {"role": "assistant", "text": "Could you tell me more?"} for _ in range(18)
    ]
    request = SimulationRequest(message="price?", history=history)
    context = preview_context(
        uuid.uuid4(), "tiktok", "synthetic", [t.model_dump() for t in request.history]
    )
    assert contextual_query(analyze("price?"), context).rewrites[-1]["skus"] == [
        "V2-TEE-1"
    ]
    assert context.provenance["authoritative_for_transactions"] is False


@pytest.mark.parametrize("language", ["en", "km"])
def test_facts_are_natural_without_unsolicited_sku_or_exact_stock(language):
    product = SimpleNamespace(
        id=uuid.uuid4(),
        sku="V2-PRIVATE-99",
        name="Cotton shirt",
        name_kh="អាវកប្បាស",
        price=Decimal("12.00"),
        stock=987,
        variants=[],
    )
    variant = {"size": "L", "color": "Black", "stock": 987}
    result = Retrieval(hits=[Hit(product, 1, (variant,))])
    reply = render_reply(analyze("price?", language), result)
    assert (
        "$12.00" in reply.text
        and "987" not in reply.text
        and product.sku not in reply.text
    )
    assert reply.product_ids == (str(product.id),)
    catalog = [
        {
            "id": str(product.id),
            "tenant": "a",
            "sku": product.sku,
            "name": product.name,
            "name_kh": product.name_kh,
            "price": 12,
            "stock": 987,
        }
    ]
    assert grounding_oracle(reply.text, {}, catalog, [str(product.id)])
    assert not grounding_oracle(
        reply.text.replace("$12.00", "$0.01"), {}, catalog, [str(product.id)]
    )
    assert not grounding_oracle(reply.text, {}, catalog, [])


def test_quantity_words_are_requests_and_never_source_checkout_authorization():
    assert analyze("I want two").quantity == 2
    assert analyze("make it two").quantity == 2
    assert analyze("I want two").intent == "order"


def test_checkout_guidance_keeps_known_variant_and_quantity_without_claiming_an_order():
    from dataclasses import replace

    product = SimpleNamespace(
        id=uuid.uuid4(),
        sku="V2-TEE-1",
        name="Cotton shirt",
        name_kh="",
        price=12,
        stock=4,
    )
    result = Retrieval(
        hits=[Hit(product, 1, ({"size": "L", "color": "White", "stock": 4},))]
    )
    query = replace(analyze("I want two"), sizes=("L",), colors=("White",))
    tail = render_reply(query, result).text.split("\n")[-1]
    assert (
        "requested 2" in tail
        and "payment method" in tail
        and "No order has been created" in tail
    )
    assert "size" not in tail and "color" not in tail and "quantity" not in tail


def approval(**patch):
    raw = {
        "approved": True,
        "synthetic_only": True,
        "dataset_sha256": hashlib.sha256(live_eval.DATASET.read_bytes()).hexdigest(),
        "model": "synthetic-model",
        "approval_id": "a" * 32,
        "max_requests": 2,
        "max_input_tokens": 8192,
        "max_output_tokens": 256,
        "max_estimated_usd": "0.10",
        "input_usd_per_million": "1.00",
        "output_usd_per_million": "2.00",
        "timeout_seconds": 3,
        "requests_per_minute": 60,
    }
    return raw | patch


@pytest.mark.parametrize(
    "patch",
    [
        {"approved": False},
        {"synthetic_only": False},
        {"max_requests": True},
        {"max_requests": 21},
        {"max_input_tokens": 0},
        {"max_estimated_usd": "NaN"},
        {"max_estimated_usd": "0.000001"},
        {"output_usd_per_million": "0"},
        {"dataset_sha256": "other"},
        {"model": ""},
        {"timeout_seconds": 61},
    ],
)
def test_live_approval_fails_closed_on_unapproved_or_unbounded_work(patch):
    with pytest.raises(ValueError):
        live_eval.approve(
            approval(**patch),
            hashlib.sha256(live_eval.DATASET.read_bytes()).hexdigest(),
        )


@pytest.mark.asyncio
async def test_default_evaluation_never_constructs_a_client_or_reads_app_secrets():
    def forbidden(**kwargs):
        raise AssertionError("SDK constructed during dry-run")

    result = await live_eval.evaluate(
        argparse.Namespace(live=False, approval=None, output=None),
        client_factory=forbidden,
    )
    assert result["live_requests"] == 0 and result["cases"] == 8


@pytest.mark.asyncio
async def test_live_mock_reserves_before_submission_stops_on_uncertain_and_redacts_key(
    tmp_path, monkeypatch
):
    output = tmp_path / ".venv/tokoai-ci-v2/output.json"
    output.parent.mkdir(parents=True)
    monkeypatch.setattr(
        live_eval, "__file__", str(tmp_path / "scripts/ai_quality/live_eval.py")
    )
    monkeypatch.setenv("TOKOAI_EVAL_GEMINI_API_KEY", "DO-NOT-LOG-KEY")
    approved = tmp_path / "approval.json"
    approved.write_text(json.dumps(approval()), encoding="utf-8")
    ledger = output.parent / ("live-eval-" + "a" * 32 + ".jsonl")

    async def generate(**kwargs):
        assert "reserved_before_submission" in ledger.read_text()
        assert kwargs["config"].max_output_tokens == 256
        raise TimeoutError("DO-NOT-LOG-KEY")

    client = SimpleNamespace(
        aio=SimpleNamespace(
            models=SimpleNamespace(generate_content=AsyncMock(side_effect=generate)),
            aclose=AsyncMock(),
        )
    )
    args = argparse.Namespace(live=True, approval=approved, output=output)
    result = await live_eval.evaluate(args, client_factory=lambda **kw: client)
    assert (
        result["live_requests"] == 1
        and client.aio.models.generate_content.await_count == 1
    )
    assert "DO-NOT-LOG-KEY" not in output.read_text() + ledger.read_text()
    client.aio.aclose.assert_awaited_once()
    with pytest.raises(ValueError):
        await live_eval.evaluate(args, client_factory=lambda **kw: client)
