import hmac
import hashlib
from fastapi import Request, HTTPException
from app.config import settings

async def verify_tiktok_hmac(request: Request, x_tiktok_signature: str) -> bool:
    body = await request.body()
    if not settings.TIKTOK_APP_SECRET or settings.TIKTOK_APP_SECRET == "dev_secret_key_123":
        raise HTTPException(503, "Webhook signature verification is not configured")
    secret = settings.TIKTOK_APP_SECRET.encode('utf-8')
    expected_signature = hmac.new(secret, body, hashlib.sha256).hexdigest()
    
    if not x_tiktok_signature or not hmac.compare_digest(expected_signature, x_tiktok_signature):
        raise HTTPException(status_code=401, detail="Invalid signature")
    return True
