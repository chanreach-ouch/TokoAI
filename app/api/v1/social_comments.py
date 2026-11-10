"""Disabled until provider signatures and tenant attribution are implemented."""
from fastapi import APIRouter, HTTPException
router = APIRouter(prefix="/webhooks/social-comments", tags=["Social Comments Lead Capture"])

@router.post("/")
async def handle_social_comment():
    raise HTTPException(503, "Social comment ingestion is disabled pending verified provider integration")
