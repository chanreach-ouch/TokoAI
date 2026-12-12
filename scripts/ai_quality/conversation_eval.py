"""V2 development probes on a fresh guarded pilot, with external I/O disabled.

This is a small development workload, not a fluency or unseen-quality score.
Run the same file against the retained baseline and current source snapshots.
"""

import argparse
import asyncio
from decimal import Decimal
import json
from pathlib import Path
import statistics
import time
import uuid


JOURNEYS = [
    (
        "attribute-budget-memory",
        [
            ("Do you have black shirts?", ["V2-COTTON-1", "V2-LINEN-2"]),
            ("Something under $15", ["V2-COTTON-1"]),
            ("What about white?", ["V2-COTTON-1"]),
            ("Do you have size L?", ["V2-COTTON-1"]),
            ("I want two", ["V2-COTTON-1"]),
            ("How much including delivery?", []),
        ],
    ),
    (
        "natural-name-reference",
        [
            ("V2-COTTON-1 price", ["V2-COTTON-1"]),
            ("size L?", ["V2-COTTON-1"]),
            ("What about white?", ["V2-COTTON-1"]),
        ],
    ),
    (
        "comparison",
        [("compare V2-COTTON-1 versus V2-LINEN-2", ["V2-COTTON-1", "V2-LINEN-2"])],
    ),
    ("complaint", [("It arrived broken; human please", [])]),
    ("unknown-reference", [("V2-NOTREAL-1 price", [])]),
]


async def run(args):
    from scripts.pilot.common import guard

    guard()
    from sqlalchemy import select
    from app.core.db import AsyncSessionLocal
    from app.models import Product, Shop
    from app.agent.context import Context
    from app.agent.language import analyze
    from app.agent.retrieval import search_products
    from app.agent.grounding import render_reply
    from app.agent.preferences import AIPreferences

    accounts = json.loads(args.merchants.read_text())
    owner = uuid.UUID(
        accounts[0]["owner_id"]
        if "owner_id" in accounts[0]
        else accounts[0]["seller_id"]
    )
    shop_id = uuid.UUID(accounts[0]["shop_id"])
    async with AsyncSessionLocal() as db:
        shop = (await db.execute(select(Shop).where(Shop.id == shop_id))).scalar_one()
        assert shop.owner_id == owner
        existing = (
            (
                await db.execute(
                    select(Product).where(
                        Product.seller_id == owner, Product.sku.like("V2-%")
                    )
                )
            )
            .scalars()
            .all()
        )
        if args.setup:
            assert not existing, "V2 development catalog must be fresh"
            for sku, name, amount, variants in [
                (
                    "V2-COTTON-1",
                    "Everyday cotton shirt",
                    "12.00",
                    [
                        {"size": "L", "color": "Black", "stock": 7},
                        {"size": "L", "color": "White", "stock": 2},
                    ],
                ),
                (
                    "V2-LINEN-2",
                    "Relaxed linen shirt",
                    "18.00",
                    [{"size": "L", "color": "Black", "stock": 4}],
                ),
            ]:
                db.add(
                    Product(
                        seller_id=owner,
                        sku=sku,
                        name=name,
                        name_kh=name,
                        category="Clothing",
                        price=Decimal(amount),
                        stock=sum(v["stock"] for v in variants),
                        variants=variants,
                    )
                )
            # Relevant matches intentionally appear after unrelated rows: catches
            # the previous first64-candidate truncation without a schema change.
            for i in range(600):
                db.add(
                    Product(
                        seller_id=owner,
                        sku=f"V2-SCALE-{i:04}",
                        name=f"Scale pantry rice {i}",
                        name_kh="",
                        category="Grocery",
                        price=Decimal("3.00"),
                        stock=4,
                        variants=[],
                    )
                )
            await db.commit()
        rows = []
        for name, steps in JOURNEYS:
            history = []
            for text, expected in steps:
                context = Context(shop_id, "tiktok", "v2-development", tuple(history))
                started = time.perf_counter()
                result = await search_products(text, db, shop_id, context=context)
                query = result.query or analyze(text)
                reply = render_reply(
                    query,
                    result,
                    preferences=AIPreferences(),
                    has_history=bool(history),
                )
                elapsed = (time.perf_counter() - started) * 1000
                found = [h.product.sku for h in result.hits]
                # Existing unrelated baseline pilot products must never enter
                # these exact-name/category-specific development references.
                matched = sorted(found) == sorted(expected)
                rows.append(
                    {
                        "journey": name,
                        "text": text,
                        "retrieved": found,
                        "expected": expected,
                        "retrieval_pass": matched,
                        "reply": reply.text,
                        "internal_sku_exposed": any(s in reply.text for s in found),
                        "latency_ms": round(elapsed, 3),
                        "budget_usd": str(query.budget_usd)
                        if query.budget_usd is not None
                        else None,
                        "sizes": query.sizes,
                        "colors": query.colors,
                        "quantity": query.quantity,
                    }
                )
                history.extend(
                    [
                        {
                            "role": "user",
                            "text": text,
                            "source_message_id": str(uuid.uuid4()),
                        },
                        {
                            "role": "assistant",
                            "text": reply.text,
                            "source_message_id": str(uuid.uuid4()),
                        },
                    ]
                )
        # Same exact-SKU workload and reused context, no setup in timed region.
        timings = []
        for _ in range(30):
            started = time.perf_counter()
            result = await search_products("V2-COTTON-1 price", db, shop_id)
            render_reply(result.query, result)
            timings.append((time.perf_counter() - started) * 1000)
        timings.sort()
    report = {
        "scope": "Authored V2 development probes; actual scoped PG/retrieval/render; not live/native or unseen quality.",
        "journey_steps": rows,
        "retrieval_passed": sum(r["retrieval_pass"] for r in rows),
        "steps": len(rows),
        "catalog_added": 602,
        "exact_lookup_30": {
            "median_ms": round(statistics.median(timings), 3),
            "p95_ms": round(timings[int(0.95 * (len(timings) - 1))], 3),
        },
        "live_requests": 0,
        "tokens": None,
    }
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in report.items() if k != "journey_steps"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--merchants", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--setup", action="store_true")
    asyncio.run(run(parser.parse_args()))
