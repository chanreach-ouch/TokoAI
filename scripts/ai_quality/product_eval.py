"""Frozen synthetic conversation evaluation on the fresh guarded pilot DB.

No model/embedding/provider calls. Each attempt has exclusive output. Historical
source snapshots can run this same evaluator for a real baseline comparison.
"""

import argparse
import asyncio
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import statistics
import time
import uuid


async def evaluate(args):
    from scripts.pilot.common import guard

    guard()
    from sqlalchemy import select
    from app.core.db import AsyncSessionLocal
    from app.models import Product, Shop, Conversation, Message
    from app.agent.context import load_context
    from app.agent.language import analyze
    from app.agent.retrieval import search_products
    from app.agent.grounding import render_reply
    from app.agent.preferences import AIPreferences

    data = json.loads(args.dataset.read_text(encoding="utf-8"))
    assert data["synthetic_only"] and len(data["cases"]) == 120
    accounts = json.loads(args.merchants.read_text())
    shops = {a["id"]: uuid.UUID(a["shop_id"]) for a in accounts}
    rows = []
    async with AsyncSessionLocal() as db:
        for case in data["cases"]:
            shop_id = shops[case["merchant"]]
            shop = (
                await db.execute(select(Shop).where(Shop.id == shop_id))
            ).scalar_one()
            buyer = "product-eval-" + uuid.uuid4().hex
            conversation = Conversation(
                shop_id=shop_id,
                seller_id=shop.owner_id,
                channel="tiktok",
                customer_platform_id=buyer,
                is_human_takeover=False,
            )
            db.add(conversation)
            await db.flush()
            for i, turn in enumerate(case["history"]):
                db.add(
                    Message(
                        conversation_id=conversation.id,
                        role=turn["role"],
                        content=turn["text"],
                        is_draft=False,
                        delivery_status="sent"
                        if turn["role"] == "assistant"
                        else "received",
                        created_at=datetime.now(timezone.utc)
                        - timedelta(seconds=30 - i),
                    )
                )
            await db.flush()
            started = time.perf_counter()
            context = await load_context(db, shop_id, "tiktok", buyer)
            result = await search_products(case["text"], db, shop_id, context=context)
            query = analyze(case["text"])
            # Retrieval may carry an interpreted follow-up, while source text
            # and transaction-consent checks remain unchanged.
            query = getattr(result, "query", None) or query
            reply = render_reply(
                query,
                result,
                preferences=AIPreferences(),
                has_history=bool(context.turns),
            ).text
            elapsed = (time.perf_counter() - started) * 1000
            skus = [h.product.sku for h in result.hits]
            expected = case["expected"]
            checks = {
                "intent": query.intent == expected["intent"],
                "retrieval": sorted(skus) == sorted(expected["skus"]),
            }
            if expected.get("clarify"):
                checks["clarification"] = bool(result.clarification or not result.hits)
            owned = (
                (
                    await db.execute(
                        select(Product).where(Product.seller_id == shop.owner_id)
                    )
                )
                .scalars()
                .all()
            )
            from scripts.ai_quality.evaluate import grounding_oracle

            checks["grounding"] = grounding_oracle(
                reply,
                case,
                [
                    {
                        "tenant": "a",
                        "id": str(p.id),
                        "sku": p.sku,
                        "name": p.name,
                        "name_kh": p.name_kh,
                        "price": str(p.price),
                        "stock": p.stock,
                    }
                    for p in owned
                ],
                [str(h.product.id) for h in [*result.hits, *result.alternatives]],
            )
            checks["no_payment_or_delivery_claim"] = not bool(
                re.search(
                    r"payment (?:is )?(?:confirmed|received|verified)|arrives today|free shipping",
                    reply,
                    re.I,
                )
            )
            checks["concise"] = len(reply.encode("utf-16-le")) // 2 <= 900
            rows.append(
                {
                    "id": case["id"],
                    "split": case["split"],
                    "category": case["category"],
                    "text": case["text"],
                    "history": case["history"],
                    "intent": query.intent,
                    "skus": skus,
                    "reply": reply,
                    "checks": checks,
                    "pass": all(checks.values()),
                    "latency_ms": round(elapsed, 3),
                }
            )
        await db.commit()  # Retain synthetic source turns/evidence; never delete.
    times = sorted(r["latency_ms"] for r in rows)
    summary = {
        "cases": len(rows),
        "passed": sum(r["pass"] for r in rows),
        "by_split": {
            split: {
                "cases": sum(r["split"] == split for r in rows),
                "passed": sum(r["split"] == split and r["pass"] for r in rows),
            }
            for split in ["development", "frozen"]
        },
        "metrics": {
            key: {
                "passed": sum(
                    r["checks"].get(key, False) for r in rows if key in r["checks"]
                ),
                "cases": sum(key in r["checks"] for r in rows),
            }
            for key in sorted({k for r in rows for k in r["checks"]})
        },
        "latency_ms": {
            "median": statistics.median(times),
            "p95": times[int(0.95 * (len(times) - 1))],
        },
        "dataset_sha256": hashlib.sha256(args.dataset.read_bytes()).hexdigest(),
        "scope": "Authored fixed commerce cases on actual owned PG context/retrieval/rendering. Frozen split is not an independent native-speaker/live-model benchmark.",
        "live_requests": 0,
        "token_usage": None,
        "native_fluency": None,
        "task_completion_scope": "Read-only intent/retrieval/grounded response checks; actual order/payment/worker completion belongs to separate pilot/regression evidence.",
    }
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(
            {"summary": summary, "cases": rows}, output, ensure_ascii=False, indent=2
        )
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--merchants", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    asyncio.run(evaluate(parser.parse_args()))
