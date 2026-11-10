import uuid

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_owner
from app.core.db import get_db
from app.services.payments import (
    ManualPaymentConfirmation, PaymentError, SettlementResult, confirm_manual_payment,
)

router = APIRouter(prefix="/seller/shops/{shop_id}/orders", tags=["Payment confirmation"])


@router.post("/{order_id}/confirm-payment", response_model=SettlementResult)
async def confirm_payment(
    shop_id: uuid.UUID,
    confirmation: ManualPaymentConfirmation,
    order_id: int = Path(gt=0),
    seller_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    """Owner explicitly attests funds received; this is not bank verification."""
    try:
        actor_id = uuid.UUID(seller_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid account identity")
    try:
        return await confirm_manual_payment(
            db, actor_id=actor_id, shop_id=shop_id, order_id=order_id,
            confirmation=confirmation,
        )
    except PaymentError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
