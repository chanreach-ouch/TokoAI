"""Probe capabilities, never declare provider or payment acceptance from health."""

import asyncio
import hmac
import os
import re
from pathlib import Path

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import func, select, text

from app.config import settings
from app.core.db import AsyncSessionLocal
from app.core.redis import redis_pool
from app.core.observability import HTTP_COUNTS, PAYMENT_ACTION_FAILURES
from app.models import (
    Shop,
    InboundEvent,
    InboundTurn,
    OutboundMessage,
    PaymentTransaction,
    Shipment,
)

router = APIRouter()
from app.core.schema import SCHEMA_HEAD
WORKER_HEALTH_KEY = "tokoai:worker:health"


async def database_ready():
    async with AsyncSessionLocal() as session:
        head = (
            (await session.execute(text("SELECT version_num FROM alembic_version")))
            .scalars()
            .all()
        )
        vector = (
            await session.execute(
                text(
                    "SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname='vector')"
                )
            )
        ).scalar_one()
        return head == [SCHEMA_HEAD] and vector


def media_ready():
    root = Path(settings.UPLOAD_ROOT)
    return root.is_dir() and os.access(root, os.R_OK | os.W_OK | os.X_OK)


async def readiness():
    checks = {}
    for name, operation in [
        ("database", database_ready),
        ("redis", redis_pool.ping),
        ("media", lambda: asyncio.to_thread(media_ready)),
    ]:
        try:
            async with asyncio.timeout(2):
                checks[name] = bool(await operation())
        except Exception:
            checks[name] = False
    if settings.READINESS_REQUIRE_WORKER:
        try:
            async with asyncio.timeout(2):
                checks["worker"] = bool(await redis_pool.exists(WORKER_HEALTH_KEY))
        except Exception:
            checks["worker"] = False
    return checks


@router.get("/health/live")
async def liveness():
    return {"status": "alive"}


@router.get("/health/ready")
async def ready():
    checks = await readiness()
    healthy = all(checks.values())
    return JSONResponse(
        {"status": "ready" if healthy else "not_ready", "checks": checks},
        status_code=200 if healthy else 503,
    )


@router.get("/internal/metrics", response_class=PlainTextResponse)
async def metrics(authorization: str | None = Header(default=None)):
    try:
        async with asyncio.timeout(12):
            return await collect_metrics(authorization)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503, "Metrics dependencies are unavailable") from None


async def collect_metrics(authorization):
    key = (
        settings.OPS_METRICS_TOKEN.get_secret_value()
        if settings.OPS_METRICS_TOKEN
        else ""
    )
    supplied = (
        authorization[7:]
        if authorization and authorization.startswith("Bearer ")
        else ""
    )
    if (
        len(key) < 32
        or not key.isascii()
        or not supplied.isascii()
        or not hmac.compare_digest(supplied, key)
    ):
        raise HTTPException(403, "Operations authorization required")
    values = {
        "tokoai_outbound_ambiguous": 0,
        "tokoai_outbound_failed": 0,
        "tokoai_inbound_backlog": 0,
        "tokoai_inbound_failed": 0,
        "tokoai_payment_review": 0,
        "tokoai_shipment_review": 0,
    }
    # Explicit control-plane enumeration; all operational model queries remain
    # tenant scoped. No tenant/customer identifiers become metric labels.
    async with asyncio.timeout(10):
        async with AsyncSessionLocal() as session:
            cursor = None
            while True:
                query = select(Shop.id).order_by(Shop.id).limit(100)
                if cursor:
                    query = query.where(Shop.id > cursor)
                shops = (await session.execute(query)).scalars().all()
                if not shops:
                    break
                for shop_id in shops:
                    for name, model, clause in [
                        (
                            "tokoai_inbound_backlog",
                            InboundEvent,
                            InboundEvent.turn_id.is_(None),
                        ),
                        (
                            "tokoai_outbound_ambiguous",
                            OutboundMessage,
                            OutboundMessage.status == "review_required",
                        ),
                        (
                            "tokoai_outbound_failed",
                            OutboundMessage,
                            OutboundMessage.status.in_(["failed", "blocked"]),
                        ),
                        (
                            "tokoai_inbound_backlog",
                            InboundTurn,
                            InboundTurn.status.in_(
                                ["pending", "retryable", "processing"]
                            ),
                        ),
                        (
                            "tokoai_inbound_failed",
                            InboundTurn,
                            InboundTurn.status.in_(["failed", "review_required"]),
                        ),
                        (
                            "tokoai_payment_review",
                            PaymentTransaction,
                            PaymentTransaction.status != "MANUALLY_CONFIRMED",
                        ),
                        (
                            "tokoai_shipment_review",
                            Shipment,
                            Shipment.status == "REVIEW_REQUIRED",
                        ),
                    ]:
                        values[name] += (
                            await session.execute(
                                select(func.count())
                                .select_from(model)
                                .where(model.shop_id == shop_id, clause)
                            )
                        ).scalar_one()
                cursor = shops[-1]
    try:
        async with asyncio.timeout(2):
            values["tokoai_arq_backlog"] = await redis_pool.zcard("arq:queue")
            heartbeat = await redis_pool.get(WORKER_HEALTH_KEY) or ""
    except Exception:
        raise HTTPException(503, "Metrics dependencies are unavailable") from None
    failure_count = re.search(r"\bj_failed=(\d+)", heartbeat)
    values["tokoai_latest_worker_failed_jobs"] = (
        int(failure_count[1]) if failure_count else 0
    )
    values["tokoai_authorization_errors_total"] = HTTP_COUNTS[401] + HTTP_COUNTS[403]
    values["tokoai_payment_actions_rejected_total"] = sum(
        PAYMENT_ACTION_FAILURES.values()
    )
    values["tokoai_http_errors_total"] = sum(
        count for status, count in HTTP_COUNTS.items() if status >= 500
    )
    from app.agent.telemetry import metrics as ai_metrics
    values.update(ai_metrics())
    return "".join(
        f"# TYPE {name} {'counter' if name.endswith('_total') else 'gauge'}\n{name} {value}\n"
        for name, value in sorted(values.items())
    )
