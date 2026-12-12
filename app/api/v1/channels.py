"""Owner-only channel management; no activation or provider-token response API."""
import uuid
import asyncio

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.core.auth import get_current_owner, get_current_seller, verify_token
from app.core.db import get_db
from app.core.rate_limit import limiter
from app.core.tenancy import authorized_shop
from app.integrations.messaging.contracts import CAPABILITIES, ProviderError
from app.integrations.messaging.webhooks import strict_json
from app.models import ChannelConnection, ChannelAudit, Seller
from app.services import channels
from app.services.channel_secrets import storage_configured

router = APIRouter(prefix="/seller/channels", tags=["Messaging channels"])


async def body(request, model):
    raw = bytearray()
    try:
        async with asyncio.timeout(3):
            async for part in request.stream():
                raw.extend(part)
                if len(raw) > 16384:
                    raise HTTPException(413, "Channel configuration is too large")
    except TimeoutError:
        raise HTTPException(408, "Channel configuration did not arrive within the supported time") from None
    try:
        return model.model_validate(strict_json(bytes(raw)))
    except (ValidationError, ProviderError):
        # FastAPI's ordinary validation error includes `input`. Do not echo
        # provider credentials, even for malformed input or an unexpected field.
        raise HTTPException(422, "Invalid channel configuration") from None


def failure(error):
    status = 503 if error.code in {"credential_storage_unavailable", "credential_unavailable", "platform_webhook_unconfigured", "provider_contract_required"} else 422
    return HTTPException(status, error.code)


@router.get("")
async def list_channels(actor_id: str = Depends(get_current_seller), db=Depends(get_db)):
    shop = await authorized_shop(db, actor_id)
    rows = (await db.execute(select(ChannelConnection).where(ChannelConnection.shop_id == shop.id)
        .order_by(ChannelConnection.provider))).scalars().all()
    actor = (await db.execute(select(Seller).where(Seller.id == uuid.UUID(actor_id)))).scalar_one()
    return {"channels": [channels.public(row) for row in rows], "providers": CAPABILITIES,
        "credential_storage_configured": storage_configured(),
        "platform_webhook_configured": bool(settings.META_WEBHOOK_APP_SECRET and settings.META_WEBHOOK_VERIFY_TOKEN),
        "can_manage": actor.role == "OWNER", "live_delivery_enabled": False,
        "staff": [{"id": str(s.id), "email": s.email} for s in (await db.execute(select(Seller).where(
            Seller.shop_id == shop.id, Seller.role == "AGENT", Seller.is_active.is_(True)))).scalars().all()]}


@router.post("", status_code=201)
@limiter.limit("10/minute")
async def create_channel(request: Request, actor_id: str = Depends(get_current_owner),
        payload: dict = Depends(verify_token), db=Depends(get_db)):
    parsed = await body(request, channels.ChannelCreate)
    try:
        async with db.begin():
            result = await channels.configure(db, actor_id, parsed, payload.get("ver", 0))
        return result
    except ProviderError as error:
        raise failure(error) from None
    except IntegrityError:
        raise HTTPException(409, "Channel identity already requires reconciliation") from None


@router.post("/{connection_id}/verify")
@limiter.limit("5/minute")
async def verify_channel(request: Request, connection_id: uuid.UUID, actor_id: str = Depends(get_current_owner),
        payload: dict = Depends(verify_token), db=Depends(get_db)):
    try:
        async with db.begin():
            result = await channels.verify_identity(db, actor_id, connection_id, payload.get("ver", 0))
        return result
    except ProviderError as error:
        raise failure(error) from None
    except IntegrityError:
        raise HTTPException(409, "Provider account is already bound; owner reconciliation is required") from None


@router.post("/{connection_id}/credentials")
@limiter.limit("10/minute")
async def rotate_channel(request: Request, connection_id: uuid.UUID, actor_id: str = Depends(get_current_owner),
        payload: dict = Depends(verify_token), db=Depends(get_db)):
    parsed = await body(request, channels.ChannelRotate)
    try:
        async with db.begin():
            result = await channels.rotate(db, actor_id, connection_id, parsed, payload.get("ver", 0))
        return result
    except ProviderError as error:
        raise failure(error) from None


@router.post("/{connection_id}/disconnect")
async def disconnect_channel(request: Request, connection_id: uuid.UUID, actor_id: str = Depends(get_current_owner),
        payload: dict = Depends(verify_token), db=Depends(get_db)):
    parsed = await body(request, channels.ChannelVersion)
    async with db.begin():
        return await channels.disconnect(db, actor_id, connection_id, parsed.expected_version, payload.get("ver", 0))


@router.get("/{connection_id}/audit")
async def channel_audit(connection_id: uuid.UUID, actor_id: str = Depends(get_current_owner), db=Depends(get_db)):
    shop = await authorized_shop(db, actor_id, owner_only=True)
    if not (await db.execute(select(ChannelConnection.id).where(ChannelConnection.id == connection_id,
            ChannelConnection.shop_id == shop.id))).scalar_one_or_none():
        raise HTTPException(404, "Channel not found")
    rows = (await db.execute(select(ChannelAudit).where(ChannelAudit.shop_id == shop.id,
        ChannelAudit.connection_id == connection_id).order_by(ChannelAudit.created_at.desc()).limit(100))).scalars().all()
    return [{"id": str(row.id), "action": row.action, "version": row.version, "created_at": row.created_at} for row in rows]
