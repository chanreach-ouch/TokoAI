"""Atomic owner AI work budget for merchant extraction/embedding requests.

The historical counter is a reserved-work/message budget, not provider tokens or
an invoice. A submitted/unknown attempt is never silently refunded or retried.
"""

from dataclasses import dataclass
from fastapi import HTTPException
from app.core.tenancy import lock_operating_shop


@dataclass(frozen=True)
class MerchantBudget:
    actor_id: str
    shop_id: object
    token_version: int
    automation_version: int


async def reserve(session, actor_id, token_version, *, optional=False):
    shop, owner = await lock_operating_shop(
        session, actor_id, owner_only=True, token_version=token_version
    )
    used, limit = owner.ai_token_usage or 0, owner.ai_message_limit or 0
    if not owner.ai_enabled or used >= limit:
        if optional:
            await session.commit()
            return None
        raise HTTPException(409, "AI is paused or its work budget is exhausted")
    owner.ai_token_usage = used + 1
    ticket = MerchantBudget(
        str(owner.id), shop.id, owner.token_version or 0, owner.automation_version or 0
    )
    await session.commit()
    return ticket


async def check(session, ticket):
    shop, owner = await lock_operating_shop(
        session, ticket.actor_id, owner_only=True, token_version=ticket.token_version
    )
    if (
        shop.id != ticket.shop_id
        or not owner.ai_enabled
        or (owner.automation_version or 0) != ticket.automation_version
    ):
        raise HTTPException(409, "AI policy changed; generated result was discarded")
