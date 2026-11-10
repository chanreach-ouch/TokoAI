from fastapi import APIRouter, Request, HTTPException, Header, Depends, BackgroundTasks
import asyncio
from app.core.db import get_db
from app.services.inbound import ingest, notify
import hmac
import hashlib
from app.core.rate_limit import limiter
from app.config import settings

router = APIRouter(prefix="/webhooks/tiktok", tags=["Webhooks"])

@router.post("/")
@limiter.limit("30/minute")
async def tiktok_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_tiktok_signature: str = Header(None),
    db = Depends(get_db),
):
    """
    Receives incoming DMs from TikTok.
    Flow: 
    1. Verify HMAC-SHA256 signature
    2. Commit an indexed durable event; no STT/model/tool work in this handler
    3. Acknowledge persistence; Redis wake-up runs after response transmission
    The sub-100ms healthy-path target requires deployment/load measurement.
    """
    payload_body = await request.body()
    
    # Security: Verify HMAC Signature from TikTok
    secret_str = settings.TIKTOK_APP_SECRET
    if not secret_str or secret_str == "dev_secret_key_123":
        raise HTTPException(503, "Webhook signature verification is not configured")
    secret = secret_str.encode("utf-8")
    expected_signature = hmac.new(secret, payload_body, hashlib.sha256).hexdigest()
    
    if not x_tiktok_signature or len(x_tiktok_signature) != 64 or any(c not in "0123456789abcdef" for c in x_tiktok_signature) or not hmac.compare_digest(expected_signature, x_tiktok_signature):
        raise HTTPException(status_code=401, detail="Invalid Webhook Signature")

    try:
        async with asyncio.timeout(2):
            receipt = await ingest(db, payload_body)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(503, "Durable ingestion unavailable; retry event") from exc
    background_tasks.add_task(notify, receipt)
    return {"status": "accepted", "event_id": receipt["event_id"], "duplicate": receipt["duplicate"],
            "notification": "best_effort"}
