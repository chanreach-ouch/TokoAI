"""Tenant-authorized reporting; receipt evidence is the financial authority."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.auth import get_current_shop_owner
from app.core.db import get_db
from app.core.tenancy import authorized_shop
from app.services.merchant_reporting import business_intelligence, merchant_summary, payment_report

router = APIRouter()

@router.get("", summary="Recorded merchant metrics and owner-attested receipts")
async def get_analytics(seller_id: str = Depends(get_current_shop_owner), db: AsyncSession = Depends(get_db)):
    shop = await authorized_shop(db, seller_id, owner_only=True)
    return await merchant_summary(db, shop)

@router.get("/payments", summary="Actual owner-attested bank and COD receipt ledger")
async def get_payments(skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100),
    seller_id: str = Depends(get_current_shop_owner), db: AsyncSession = Depends(get_db)):
    shop = await authorized_shop(db, seller_id, owner_only=True)
    return await payment_report(db, shop, skip=skip, limit=limit)

@router.get("/business-intelligence", summary="Recorded receipts and explicitly estimated stock velocity")
async def get_business_intelligence(seller_id: str = Depends(get_current_shop_owner), db: AsyncSession = Depends(get_db)):
    shop = await authorized_shop(db, seller_id, owner_only=True)
    return await business_intelligence(db, shop)
