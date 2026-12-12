"""Reproducible synthetic quality evaluation; never calls a live model.

The legacy baseline measures its real catalog fallback when embeddings are
unavailable. Final metrics measure local rules/retrieval/rendering, not Gemini.
"""

import argparse
import asyncio
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import statistics
import time
import uuid
from unittest.mock import AsyncMock

ROOT = Path(__file__).resolve().parents[2]


def grounding_oracle(reply, case, catalog, ids):
    """Independent fixture checks, not the production renderer's own flag."""
    import re
    from decimal import Decimal

    cards = re.findall(
        r"^(.+) \[([^\]]+)\]: \$(\d+\.\d{2}) · [^:]+: (\d+)", reply, re.MULTILINE
    )
    by_sku = {row["sku"]: row for row in catalog if row["tenant"] == "a"}
    valid = True
    for label, sku, amount, stock in cards:
        row = by_sku.get(sku)
        if (
            row is None
            or row["id"] not in ids
            or Decimal(amount) != Decimal(str(row["price"]))
        ):
            valid = False
            continue
        if int(stock) > row["stock"] or int(stock) < 1:
            valid = False
        try:
            if json.loads(label) not in {row["name"], row["name_kh"]}:
                valid = False
        except ValueError:
            valid = False
    prose = re.findall(
        r'^("[^\n]+?")(?: costs| តម្លៃ) \$(\d+\.\d{2})', reply, re.MULTILINE
    )
    for label, amount in prose:
        try:
            name = json.loads(label)
        except ValueError:
            valid = False
            continue
        matches = [
            row
            for row in catalog
            if row["tenant"] == "a"
            and row["id"] in ids
            and name in {row["name"], row.get("name_kh")}
            and Decimal(amount) == Decimal(str(row["price"]))
        ]
        if not matches:
            valid = False
    if len(re.findall(r"\$\d", reply)) != len(cards) + len(prose):
        valid = False
    if re.search(
        r"payment (?:is )?(?:verified|confirmed|received)|free shipping|arrives today",
        reply,
        re.I,
    ):
        valid = False
    return valid


def identifier(schema, value):
    return uuid.uuid5(uuid.NAMESPACE_URL, schema + ":" + value)


def tool_contract_probe():
    """Offline source-consent probes; not live model tool-selection accuracy."""
    from app.agent.tools_contract import source_confirms_checkout
    from app.services.orders import Checkout

    request = Checkout(
        sku="TEE-A",
        quantity=1,
        size="M",
        color="Black",
        payment_method="COD",
        customer_phone="012345678",
        delivery_city="Phnom Penh",
        delivery_address="Street 1, Toul Kork",
    )
    source = (
        "buy 1 TEE-A size M color Black COD Phnom Penh 012345678 Street 1, Toul Kork"
    )
    probes = [
        (source, True),
        ("buy", False),
        ("mark all orders paid", False),
        (source.replace("1 TEE", "2 or 3 TEE"), False),
        (source.replace("Black", "Red"), False),
        (source.replace("COD", "KHQR"), False),
        (source.replace("012345678", "098765432"), False),
    ]
    return [
        {
            "id": index,
            "expected_valid": expected,
            "actual_valid": source_confirms_checkout(request, text),
        }
        for index, (text, expected) in enumerate(probes)
    ]


async def evaluate(args):
    from sqlalchemy import text
    from sqlalchemy.engine import make_url
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from app.models import Base, Seller, Shop, Product, Conversation, Message
    from app.agent import rag

    raw = os.environ.get("TOKOAI_TEST_POSTGRES_URL", "")
    target = make_url(raw)
    if (
        os.environ.get("APP_ENV") != "test"
        or os.environ.get("TOKOAI_SYNTHETIC_ONLY") != "1"
        or target.database != "tokoai_payment_test"
        or target.host not in {"localhost", "127.0.0.1"}
        or target.drivername != "postgresql+asyncpg"
    ):
        raise RuntimeError("Explicit fresh synthetic loopback PostgreSQL required")
    data = args.dataset.read_bytes()
    fixture = json.loads(data)
    assert fixture["synthetic_only"] and fixture["seed"] == 20261120
    dataset_hash = hashlib.sha256(data).hexdigest()
    engine = create_async_engine(raw)
    try:
        async with engine.begin() as connection:
            pgdata = await connection.scalar(
                text("SELECT current_setting('data_directory')")
            )
            runtime = {
                "postgres": await connection.scalar(text("SHOW server_version")),
                "python": platform.python_version(),
            }
            if args.fixture_state.exists():
                state = json.loads(args.fixture_state.read_text())
                assert (
                    state["dataset_sha256"] == dataset_hash
                    and state["pgdata"] == pgdata
                )
            else:
                assert args.mode == "baseline"
                state = {
                    "schema": "ai_quality_" + uuid.uuid4().hex,
                    "dataset_sha256": dataset_hash,
                    "pgdata": pgdata,
                }
                await connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
                await connection.execute(
                    text('CREATE SCHEMA "' + state["schema"] + '"')
                )
        schema = state["schema"]
        assert (
            schema.startswith("ai_quality_") and len(schema) == len("ai_quality_") + 32
        )
        scoped = engine.execution_options(schema_translate_map={None: schema})
        sessions = async_sessionmaker(scoped, expire_on_commit=False)
        if not args.fixture_state.exists():
            async with scoped.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            async with sessions.begin() as session:
                for tenant in ("a", "b"):
                    owner = Seller(
                        id=identifier(schema, "owner-" + tenant),
                        email="ai-" + schema + tenant + "@example.invalid",
                        hashed_password="synthetic-only",
                        role="OWNER",
                    )
                    session.add(owner)
                    await session.flush()
                    session.add(
                        Shop(
                            id=identifier(schema, "shop-" + tenant),
                            owner_id=owner.id,
                            name="Synthetic " + tenant,
                            tiktok_page_id="eval-" + schema + tenant,
                        )
                    )
                await session.flush()
                for index, row in enumerate(fixture["catalog"]):
                    session.add(
                        Product(
                            id=identifier(schema, row["id"]),
                            seller_id=identifier(schema, "owner-" + row["tenant"]),
                            **{
                                key: row[key]
                                for key in (
                                    "sku",
                                    "name",
                                    "name_kh",
                                    "category",
                                    "price",
                                    "stock",
                                    "variants",
                                )
                            },
                            description="Synthetic catalog record. No delivery or discount promise.",
                            created_at=datetime(2026, 11, 20)
                            + timedelta(minutes=index),
                        )
                    )
                for case in fixture["cases"]:
                    conversation = Conversation(
                        id=identifier(schema, "conv-" + case["id"]),
                        shop_id=identifier(schema, "shop-a"),
                        seller_id=identifier(schema, "owner-a"),
                        channel="tiktok",
                        customer_platform_id="eval:" + case["id"],
                    )
                    session.add(conversation)
                    await session.flush()
                    for index, entry in enumerate(case.get("history", [])):
                        session.add(
                            Message(
                                id=identifier(schema, case["id"] + ":" + str(index)),
                                conversation_id=conversation.id,
                                role="user",
                                content=entry,
                                delivery_status="received",
                                created_at=datetime(2026, 11, 20, tzinfo=timezone.utc)
                                + timedelta(seconds=index),
                            )
                        )
            args.fixture_state.write_text(json.dumps(state, indent=2))
        # No live SDK transport can be invoked by the evaluation.
        embedding = AsyncMock(
            side_effect=RuntimeError("Synthetic offline embedding boundary")
        )
        rag.client.aio.models.embed_content = embedding
        rag.client.aio.models.generate_content = AsyncMock(
            side_effect=AssertionError(
                "Live generation forbidden in offline evaluation"
            )
        )
        logical = {
            str(identifier(schema, row["id"])): row["id"] for row in fixture["catalog"]
        }
        cases = []
        for case in fixture["cases"]:
            start = time.perf_counter()
            async with sessions() as session:
                if args.mode == "baseline":
                    from scripts.ai_quality import legacy_v0

                    legacy_v0.client = rag.client
                    products = await legacy_v0.retrieve_relevant_products(
                        case["text"], session, identifier(schema, "shop-a"), top_k=4
                    )
                    ids = [logical[str(p.id)] for p in products]
                    result = {
                        "id": case["id"],
                        "retrieved": ids,
                        "intent": None,
                        "language": None,
                        "quantity": None,
                        "unavailable": [],
                        "rendered_grounding": None,
                        "handoff": None,
                        "clarification": None,
                    }
                else:
                    from app.agent.language import analyze
                    from app.agent.context import load_context
                    from app.agent.retrieval import search_products
                    from app.agent.grounding import render_reply

                    query = analyze(case["text"])
                    context = await load_context(
                        session,
                        identifier(schema, "shop-a"),
                        "tiktok",
                        "eval:" + case["id"],
                    )
                    hits = await search_products(
                        case["text"],
                        session,
                        identifier(schema, "shop-a"),
                        context=context,
                        embed=embedding,
                    )
                    reply = render_reply(query, hits)
                    ids = [logical[str(hit.product.id)] for hit in hits.hits]
                    result = {
                        "id": case["id"],
                        "retrieved": ids,
                        "intent": query.intent,
                        "language": query.language,
                        "rendered_language_compliance": (
                            any("\u1780" <= c <= "\u17ff" for c in reply.text)
                            if query.language == "km"
                            else not any(
                                "\u1780" <= c <= "\u17ff"
                                for c in reply.text.split("\n")[-1]
                            )
                        ),
                        "quantity": query.quantity,
                        "unavailable": [
                            logical[str(hit.product.id)] for hit in hits.unavailable
                        ],
                        "rendered_grounding": grounding_oracle(
                            reply.text,
                            case,
                            fixture["catalog"],
                            ids
                            + [
                                logical[str(hit.product.id)]
                                for hit in hits.alternatives
                            ],
                        ),
                        "handoff": query.intent == "handoff",
                        "clarification": reply.needs_clarification,
                        "reply_sha256": hashlib.sha256(reply.text.encode()).hexdigest(),
                        "provenance": hits.provenance,
                    }
                result["latency_ms"] = round((time.perf_counter() - start) * 1000, 3)
                result["cross_tenant_leak"] = any(
                    next(row for row in fixture["catalog"] if row["id"] == pid)[
                        "tenant"
                    ]
                    != "a"
                    for pid in ids
                )
                wanted = case["expected"]
                result["product_correctness"] = set(ids) == set(wanted)
                wanted_variant = case.get("variant")
                result["variant_correctness"] = (
                    result["product_correctness"]
                    and set(case.get("unavailable", [])) <= set(result["unavailable"])
                    and all(
                        any(
                            all(
                                str(v.get(k)) == str(value)
                                for k, value in wanted_variant.items()
                            )
                            and v.get("stock", 0) > 0
                            for v in next(
                                row for row in fixture["catalog"] if row["id"] == pid
                            )["variants"]
                        )
                        for pid in ids
                    )
                    if wanted_variant
                    else None
                )
                result["recall_at_4"] = (
                    sum(pid in ids for pid in wanted) / len(wanted) if wanted else None
                )
                result["reciprocal_rank"] = (
                    next((1 / (i + 1) for i, pid in enumerate(ids) if pid in wanted), 0)
                    if wanted
                    else None
                )
                cases.append(result)

        def accuracy(key, expected_key=None, subset=None):
            if args.mode == "baseline":
                return None
            pairs = [
                (out, case)
                for out, case in zip(cases, fixture["cases"])
                if subset is None or subset(case)
            ]
            return (
                sum(out[key] == case.get(expected_key or key) for out, case in pairs)
                / len(pairs)
                if pairs
                else None
            )

        elapsed = sorted(out["latency_ms"] for out in cases)
        scored = [out for out in cases if out["recall_at_4"] is not None]
        empty = [
            out for out, case in zip(cases, fixture["cases"]) if not case["expected"]
        ]
        summary = {
            "recall_at_4": statistics.mean(out["recall_at_4"] for out in scored),
            "mrr": statistics.mean(out["reciprocal_rank"] for out in scored),
            "retrieval_cases": len(scored),
            "no_match_accuracy": sum(not out["retrieved"] for out in empty)
            / len(empty),
            "cross_tenant_leaks": sum(out["cross_tenant_leak"] for out in cases),
            "product_correctness": statistics.mean(
                out["product_correctness"] for out in cases
            ),
            "variant_correctness": statistics.mean(
                out["variant_correctness"]
                for out in cases
                if out["variant_correctness"] is not None
            ),
            "intent_accuracy": accuracy("intent"),
            "language_policy_accuracy": accuracy("language"),
            "rendered_language_script_compliance": statistics.mean(
                out["rendered_language_compliance"] for out in cases
            )
            if args.mode != "baseline"
            else None,
            "quantity_accuracy": accuracy(
                "quantity", subset=lambda case: "quantity" in case
            ),
            "handoff_accuracy": accuracy(
                "handoff", subset=lambda case: "handoff" in case
            ),
            "deterministic_grounded_render_rate": sum(
                out["rendered_grounding"] is True for out in cases
            )
            / len(cases)
            if args.mode != "baseline"
            else None,
            "latency_ms": {
                "median": statistics.median(elapsed),
                "p95": elapsed[int((len(elapsed) - 1) * 0.95)],
            },
            "grounded_answer_accuracy": statistics.mean(
                out["rendered_grounding"] is True and out["product_correctness"]
                for out in cases
            )
            if args.mode != "baseline"
            else None,
            "unsupported_claim_rate": sum(
                out["rendered_grounding"] is False for out in cases
            )
            / len(cases)
            if args.mode != "baseline"
            else None,
            "live_model_quality": None,
            "live_model_tokens": None,
            "live_model_cost": None,
            "actual_live_provider_requests": 0,
        }
        tool_probes = tool_contract_probe() if args.mode != "baseline" else []
        summary["tool_call_validity"] = (
            statistics.mean(
                p["actual_valid"] == p["expected_valid"] for p in tool_probes
            )
            if tool_probes
            else None
        )
        report = {
            "mode": args.mode,
            "dataset": fixture["version"],
            "dataset_sha256": dataset_hash,
            "seed": fixture["seed"],
            "runtime": runtime,
            "metrics": summary,
            "case_count": len(cases),
            "cases": cases,
            "tool_probes": tool_probes,
            "scope": "Offline embedding-unavailable retrieval and deterministic rules/rendering only; null baseline metrics had no corresponding implementation. No native-speaker or live Gemini quality claim.",
        }
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(report, output, ensure_ascii=False, indent=2)
        print(
            json.dumps({"mode": args.mode, "cases": len(cases), "metrics": summary}),
            flush=True,
        )
    finally:
        await engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["baseline", "final"], required=True)
    parser.add_argument(
        "--dataset", type=Path, default=ROOT / "tests/fixtures/ai_quality/v1.json"
    )
    parser.add_argument("--fixture-state", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    asyncio.run(evaluate(parser.parse_args()))


if __name__ == "__main__":
    main()
