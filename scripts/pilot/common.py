"""Synthetic pilot safety and external-only stubs. Never imported by production."""

import json
import base64
from decimal import Decimal
import os
from pathlib import Path
import re
from collections import Counter
from types import SimpleNamespace

COUNTS = Counter()
ROOT = Path(__file__).resolve().parents[2]
DATASET = Path(__file__).parent / "fixtures/v1.json"
SYNTHETIC_IMAGE = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jf0sAAAAASUVORK5CYII="
)


def guard():
    from sqlalchemy.engine import make_url
    import sitecustomize

    url = make_url(os.environ["DATABASE_URL"])
    if not (
        os.environ.get("APP_ENV") == "test"
        and os.environ.get("TOKOAI_SYNTHETIC_ONLY") == "1"
        and re.fullmatch(r"[0-9a-f]{32}", os.environ.get("TOKOAI_PILOT_RUN", ""))
        and url.database == "tokoai_payment_test"
        and url.host in {"postgres", "127.0.0.1"}
        and url.username == "fixture_admin"
        and sitecustomize.INSTALLED
        and not Path(".env").exists()
        and os.environ.get("TOKOAI_KEEP_TEST_SCHEMAS") == "1"
        and os.environ.get("GEMINI_API_KEY") == "synthetic-only-no-provider-key"
    ):
        raise RuntimeError(
            "Pilot requires fresh explicitly owned synthetic scope and egress guard"
        )
    return url


def load_fixture():
    data = json.loads(DATASET.read_text(encoding="utf-8"))
    assert data["synthetic_only"] and len(data["merchants"]) == 5
    assert data["workload"]["concurrency"] <= 5
    return data


def install_external_stubs():
    """Mock only provider transport/SDK; never DB, auth, business or worker code."""
    guard()
    import httpx
    from app.agent import rag
    from app.services import gemini, persona_learner, channels, channel_media
    from app.integrations.messaging.client import ProviderClient

    async def unavailable_embedding(**kwargs):
        COUNTS["mock_embedding_requests"] += 1
        raise RuntimeError("Synthetic provider unavailable; exercise lexical fallback")

    async def planner(**kwargs):
        COUNTS["mock_generation_requests"] += 1
        schema = getattr(kwargs.get("config"), "response_schema", None)
        if schema is persona_learner.PersonaDraft:
            return SimpleNamespace(
                text=json.dumps(
                    {
                        "selling_signature_summary": "Synthetic concise style; no unsupported promises",
                        "opening_hooks": [],
                        "persuasion_tactics": [],
                    }
                )
            )
        if schema is gemini.VisionDraft:
            return SimpleNamespace(
                text=json.dumps(
                    {
                        "name": "Synthetic visible product draft",
                        "price": None,
                        "min_negotiation_price": None,
                    }
                )
            )
        raw = next(
            part.text
            for content in kwargs["contents"]
            for part in content.parts
            if part.text
        )
        data = json.loads(raw)
        data = data.get("quoted_context", data)
        source = data["original_customer_message"]
        # Fixed synthetic SDK script; application still validates all arguments.
        confirmed = re.fullmatch(
            r"buy (\d+) (B9-[A-Z]+-\d+) size (\w+) color (\w+) (KHQR|COD) Phnom Penh (0\d{8}) (Pilot lane \d+, Phnom Penh)",
            source,
        )
        if confirmed:
            quantity, sku, size, color, payment, phone, address = confirmed.groups()
            args = {
                "sku": sku,
                "quantity": int(quantity),
                "size": size,
                "color": color,
                "payment_method": payment,
                "delivery_city": "Phnom Penh",
                "customer_phone": phone,
                "delivery_address": address,
            }
            return SimpleNamespace(
                text=None,
                function_calls=[SimpleNamespace(name="create_order", args=args)],
                usage_metadata=None,
            )
        ids = [row["source_product_id"] for row in data["merchant_facts"]]
        return SimpleNamespace(
            text=json.dumps(
                {"product_ids": ids, "next_action": "catalog" if ids else "clarify"}
            ),
            function_calls=[],
            usage_metadata=None,
        )

    for client in [rag.client, gemini.client, persona_learner.client]:
        if client is not None:
            client.aio.models.generate_content = planner
            client.aio.models.embed_content = unavailable_embedding

    def provider(provider, account_id, credentials):
        def transport(request):
            COUNTS["mock_provider_requests"] += 1
            if request.url.path.endswith("/getFile"):
                return httpx.Response(
                    200,
                    json={
                        "ok": True,
                        "result": {
                            "file_path": "photos/pilot.png",
                            "file_size": len(SYNTHETIC_IMAGE),
                        },
                    },
                )
            if request.url.path.endswith("/pilot.png"):
                return httpx.Response(
                    200, headers={"Content-Type": "image/png"}, content=SYNTHETIC_IMAGE
                )
            return httpx.Response(
                200,
                json={"ok": True, "result": {"id": int(account_id), "is_bot": True}},
            )

        return ProviderClient(
            provider, account_id, credentials, transport=httpx.MockTransport(transport)
        )

    channels.ProviderClient = provider
    channel_media.ProviderClient = provider


def percentiles(values):
    import statistics

    rows = sorted(values)
    return (
        {
            "samples": len(rows),
            "median_ms": round(statistics.median(rows), 3),
            "p95_ms": round(rows[int((len(rows) - 1) * 0.95)], 3),
            "maximum_ms": round(max(rows), 3),
        }
        if rows
        else None
    )


def visible_product_ids(reply, hits):
    """Candidates are not disclosed facts when the renderer asks clarification."""
    return [
        str(hit.product.id)
        for hit in hits
        if re.search(r"\[" + re.escape(str(hit.product.sku)) + r"\]: \$\d", reply)
        or any(
            json.dumps(name, ensure_ascii=False) + suffix in reply
            for name in (
                getattr(hit.product, "name", None),
                getattr(hit.product, "name_kh", None),
            )
            if name
            for suffix in (
                f" costs ${Decimal(str(hit.product.price)):.2f}",
                f" តម្លៃ ${Decimal(str(hit.product.price)):.2f}",
            )
        )
    ]
