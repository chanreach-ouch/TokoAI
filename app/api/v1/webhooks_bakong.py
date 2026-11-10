from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/webhooks/bakong", tags=["Webhooks"])


@router.post("/")
async def bakong_webhook():
    """Disabled until an authenticated bank-verification contract is implemented."""
    # No request parsing, persistence or successful acknowledgment of untrusted events.
    raise HTTPException(
        status_code=503,
        detail="Automated bank settlement is disabled; merchant verification is required",
    )
