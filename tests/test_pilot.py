"""Independent pilot expectations and deterministic defect regressions."""

import json
from pathlib import Path
from types import SimpleNamespace
import uuid

import pytest
from pydantic import ValidationError
from app.agent.language import analyze
from app.agent.retrieval import lexical_score, matching_variants
from app.api.v1.products import ProductUpdate
from scripts.pilot.common import load_fixture, visible_product_ids


def test_pilot_catalogs_are_independent_of_batch8_and_bounded():
    fixture = load_fixture()
    old = json.loads(
        (Path(__file__).parent / "fixtures/ai_quality/v1.json").read_text(
            encoding="utf-8"
        )
    )
    assert (
        fixture["version"] != "tokoai-ai-quality-v1" and len(fixture["merchants"]) == 5
    )
    skus = {m["product"]["sku"] for m in fixture["merchants"]}
    assert not skus & {p["sku"] for p in old["catalog"]}
    assert (
        fixture["workload"]["concurrency"] <= 5
        and len(fixture["conversation_templates"]) == 18
    )


@pytest.mark.parametrize("merchant", load_fixture()["merchants"], ids=lambda m: m["id"])
def test_novel_catalog_terms_and_explicit_color_constraints(merchant):
    source = merchant["product"]
    product = SimpleNamespace(
        name=source["name"],
        name_kh=source["name_kh"],
        sku=source["sku"],
        variants=[{"size": source["size"], "color": source["color"], "stock": 20}],
    )
    assert analyze(source["name_kh"]).intent == "discovery"
    assert (
        lexical_score(
            product, analyze("show " + merchant["search"] + " under $50 USD"), ()
        )
        >= 0.45
    )
    query = analyze(f"price {source['sku']} size {source['size']} color Purple")
    assert query.colors == ("Purple",)
    assert matching_variants(product, query)[1] is False


@pytest.mark.parametrize(
    "body",
    [
        {"price": -1},
        {"stock": -1},
        {"stock": True},
        {"stock": 1.5},
        {"price": 1.001},
        {"variants": [{"size": "M", "stock": -1}]},
        {"variants": [{"size": "M", "stock": True}]},
        {"variants": [{"size": "M", "stock": 1}, {"size": "m", "stock": 2}]},
        {"variants": [{"stock": 1}]},
        {"seller_id": "foreign"},
    ],
)
def test_catalog_updates_reject_invalid_counts_prices_and_identities(body):
    with pytest.raises(ValidationError):
        ProductUpdate.model_validate(body)


def test_clarification_oracle_checks_exposed_claims_and_retains_candidates_separately():
    identity = uuid.uuid4()
    hit = SimpleNamespace(product=SimpleNamespace(id=identity, sku="B9-PAN-101"))
    assert visible_product_ids("Please confirm the quantity.", [hit]) == []
    assert visible_product_ids(
        '"Lentils" [B9-PAN-101]: $3.25 · available: 20', [hit]
    ) == [str(identity)]


def test_support_issues_are_bounded_metadata_and_never_release_approval():
    from scripts.pilot.support import Issue

    assert (
        Issue(
            merchant="lotus",
            severity="P1",
            area="inventory",
            summary="Negative stock was rejected",
        ).merchant
        == "lotus"
    )
    for summary in [
        "Bearer abc",
        "customer@example.invalid",
        "012345678",
        "https://example.invalid/",
        "x" * 241,
    ]:
        with pytest.raises(ValidationError):
            Issue(merchant="all", severity="P2", area="catalog", summary=summary)
