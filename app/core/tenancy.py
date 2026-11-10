"""Current account/membership checks for sensitive shop operations."""

import uuid

from fastapi import HTTPException
from sqlalchemy import select

from app.models.seller import Seller
from app.models.shop import Shop


async def account(session, seller_id, *, owner_only=False, lock=False):
    try:
        identity = uuid.UUID(str(seller_id))
    except ValueError as exc:
        raise HTTPException(401, "Invalid account identity") from exc
    query = select(Seller).where(Seller.id == identity).execution_options(populate_existing=True)
    if lock:
        query = query.with_for_update()
    seller = (await session.execute(query)).scalar_one_or_none()
    if not seller or not seller.is_active or seller.role not in {"OWNER", "AGENT"}:
        raise HTTPException(403, "An active shop account is required")
    if owner_only and seller.role != "OWNER":
        raise HTTPException(403, "Shop owner permission is required")
    return seller


async def authorized_shop(session, seller_id, shop_id=None, *, owner_only=False, lock=False):
    seller = await account(session, seller_id, owner_only=owner_only, lock=lock)
    query = select(Shop)
    if seller.role == "OWNER":
        query = query.where(Shop.owner_id == seller.id)
    else:
        if not seller.shop_id:
            raise HTTPException(403, "Staff shop membership is required")
        query = query.where(Shop.id == seller.shop_id)
    # Resolve membership first; never treat the supplied shop ID as authorization.
    if lock:
        query = query.with_for_update()
    shops = (await session.execute(query.execution_options(populate_existing=True))).scalars().all()
    if len(shops) != 1:
        raise HTTPException(409, "Exactly one authorized shop is required; reconcile shop configuration")
    shop = shops[0]
    if shop_id is not None and shop.id != shop_id:
        raise HTTPException(404, "Shop not found")
    if not shop.is_active:
        raise HTTPException(403, "Shop is suspended or disabled")
    if seller.role == "AGENT":
        owner = await account(session, shop.owner_id, owner_only=True)
        if not owner.is_active:
            raise HTTPException(403, "Shop is unavailable")
    return shop


async def lock_operating_shop(session, actor_id, *, owner_only=False, token_version=None):
    """Serialize staff operations with owner payment/settings/inventory actions."""
    initial = await authorized_shop(session, actor_id, owner_only=owner_only)
    owner_id, shop_id = initial.owner_id, initial.id
    await account(session, owner_id, owner_only=True, lock=True)
    shop = await authorized_shop(session, actor_id, shop_id, owner_only=owner_only, lock=True)
    actor = await account(session, actor_id, owner_only=owner_only)
    if shop.owner_id != owner_id:
        raise HTTPException(409, "Shop ownership changed; retry with current membership")
    if token_version is not None and token_version != (actor.token_version or 0):
        raise HTTPException(401, "Session revoked")
    return shop, actor
