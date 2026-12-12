"""Verified raw bodies -> exact configured account -> existing durable pipeline."""
import asyncio
import json
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from fastapi.responses import PlainTextResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.core.db import get_db
from app.core.rate_limit import limiter
from app.integrations.messaging.contracts import ProviderError
from app.integrations.messaging.webhooks import MAX_BODY, challenge, parse, strict_json, verify
from app.models import ChannelConnection, Shop
from app.services.channel_events import persist
from app.services.channels import effective_credentials
from app.services.inbound import notify

router = APIRouter(prefix="/webhooks/messaging", tags=["Messaging webhooks"])


async def raw_body(request):
    result = bytearray()
    try:
        async with asyncio.timeout(3):
            async for part in request.stream():
                result.extend(part)
                if len(result) > MAX_BODY:
                    raise HTTPException(413, "Webhook exceeds the supported size")
    except TimeoutError:
        raise HTTPException(408, "Webhook body did not arrive within the supported time") from None
    return bytes(result)


def contract_error(error):
    status = 401 if error.code == "invalid_signature" else 503 if error.code in {
        "provider_contract_required", "credential_unavailable", "platform_webhook_unconfigured"} else 422
    return HTTPException(status, error.code)


def platform_credentials():
    if not settings.META_WEBHOOK_APP_SECRET or not settings.META_WEBHOOK_VERIFY_TOKEN:
        raise HTTPException(503, "Platform webhook configuration is unavailable")
    return {"app_secret": settings.META_WEBHOOK_APP_SECRET.get_secret_value(),
        "verify_token": settings.META_WEBHOOK_VERIFY_TOKEN.get_secret_value()}


@router.get("/meta/{provider}", response_class=PlainTextResponse)
async def platform_challenge(provider: str, request: Request):
    if provider not in {"messenger", "instagram"}:
        raise HTTPException(404, "Unsupported webhook product")
    try:
        return challenge(platform_credentials(), request.query_params.get("hub.mode"),
            request.query_params.get("hub.verify_token"), request.query_params.get("hub.challenge"))
    except ProviderError:
        raise HTTPException(403, "Webhook verification failed") from None


@router.post("/meta/{provider}")
@limiter.limit("120/minute")
async def platform_webhook(provider: str, request: Request, background_tasks: BackgroundTasks, db=Depends(get_db)):
    if provider not in {"messenger", "instagram"}:
        raise HTTPException(404, "Unsupported webhook product")
    raw = await raw_body(request)
    try:
        verify(provider, raw, request.headers, platform_credentials())
        envelope = strict_json(raw)
        entries = envelope.get("entry")
        if not isinstance(entries, list) or not 1 <= len(entries) <= 100:
            raise ProviderError("invalid_batch")
        ids = [str(entry.get("id")) for entry in entries if isinstance(entry, dict)]
        if len(ids) != len(entries):
            raise ProviderError("invalid_batch")
        receipts, ignored = [], 0
        async with asyncio.timeout(3):
            async with db.begin():
                # Deterministic owner lock order across multi-tenant app batches.
                connections = (await db.execute(select(ChannelConnection).join(Shop, Shop.id == ChannelConnection.shop_id)
                    .where(ChannelConnection.provider == provider, ChannelConnection.webhook_mode == "platform",
                        ChannelConnection.external_account_id.in_(ids), ChannelConnection.identity_confirmed.is_(True))
                    .order_by(Shop.owner_id, ChannelConnection.id))).scalars().all()
                for row in connections:
                    if row.status != "verified" or not row.inbound_enabled:
                        ignored += 1
                        continue
                    body = {"object": envelope.get("object"), "entry": [entry for entry in entries if str(entry["id"]) == row.external_account_id]}
                    events = parse(provider, row.external_account_id, json.dumps(body).encode())
                    if len(receipts) + len(events) > 100:
                        raise HTTPException(413, "Webhook exceeds the supported event count")
                    receipts.extend(await persist(db, row, events))
        for receipt in receipts:
            if receipt.get("kind") == "message":
                background_tasks.add_task(notify, receipt)
        return {"status": "accepted", "events": len(receipts), "duplicates": sum(r["duplicate"] for r in receipts), "ignored_connections": ignored}
    except ProviderError as error:
        raise contract_error(error) from None
    except (TimeoutError, SQLAlchemyError):
        raise HTTPException(503, "Durable ingestion unavailable; retry") from None


@router.get("/{connection_id}", response_class=PlainTextResponse)
async def connection_challenge(connection_id: uuid.UUID, request: Request, db=Depends(get_db)):
    row = (await db.execute(select(ChannelConnection).where(ChannelConnection.id == connection_id))).scalar_one_or_none()
    if row is None or row.webhook_mode != "merchant" or row.provider not in {"messenger", "instagram"} or row.status == "disconnected":
        raise HTTPException(404, "Webhook not available")
    try:
        return challenge(effective_credentials(row), request.query_params.get("hub.mode"),
            request.query_params.get("hub.verify_token"), request.query_params.get("hub.challenge"))
    except ProviderError:
        raise HTTPException(403, "Webhook verification failed") from None


@router.post("/{connection_id}")
@limiter.limit("120/minute")
async def connection_webhook(connection_id: uuid.UUID, request: Request, background_tasks: BackgroundTasks, db=Depends(get_db)):
    raw = await raw_body(request)
    try:
        async with asyncio.timeout(3):
            async with db.begin():
                row = (await db.execute(select(ChannelConnection).where(ChannelConnection.id == connection_id))).scalar_one_or_none()
                if row is None or row.webhook_mode != "merchant" or row.status == "disconnected":
                    raise HTTPException(404, "Webhook not available")
                version = row.version
                verify(row.provider, raw, request.headers, effective_credentials(row))
                events = parse(row.provider, row.external_account_id, raw)
                receipts = await persist(db, row, events, expected_version=version)
        for receipt in receipts:
            if receipt.get("kind") == "message":
                background_tasks.add_task(notify, receipt)
        return {"status": "accepted", "events": len(receipts), "duplicates": sum(r["duplicate"] for r in receipts)}
    except ProviderError as error:
        raise contract_error(error) from None
    except (TimeoutError, SQLAlchemyError):
        raise HTTPException(503, "Durable ingestion unavailable; retry") from None
