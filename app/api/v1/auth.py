import asyncio
import hashlib
import re
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.auth import (
    create_access_token,
    get_current_owner,
    get_current_seller,
    get_password_hash,
    verify_password,
)
from app.core.db import get_db
from app.core.login_limit import check_login_limit
from app.core.tenancy import account, authorized_shop
from app.models.billing import AccountToken
from app.models.seller import Seller
from app.services.email import send_email

router = APIRouter()

STRONG_PASSWORD_PATTERN = re.compile(
    r"^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$"
)
PASSWORD_RESET_TTL_MINUTES = 30
EMAIL_VERIFY_TTL_MINUTES = 60 * 24


def _validate_strong_password(v: str) -> str:
    if not STRONG_PASSWORD_PATTERN.match(v):
        raise ValueError(
            "Password must contain at least one letter, one number, and one special character."
        )
    return v


def _hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _is_email_configured() -> bool:
    provider = (settings.EMAIL_PROVIDER or "disabled").strip().lower()
    if provider == "resend":
        return bool(
            settings.RESEND_API_KEY
            and settings.RESEND_API_KEY.get_secret_value().strip()
        )
    if provider == "smtp":
        return bool((settings.SMTP_HOST or "").strip())
    return False


def _profile_payload(seller: Seller, shop_id: uuid.UUID | None) -> dict:
    return {
        "id": seller.id,
        "email": seller.email,
        "bot_tone": seller.bot_tone,
        "is_superadmin": seller.is_superadmin,
        "role": seller.role,
        "shop_id": shop_id,
        "email_verified": bool(seller.email_verified),
        "subscription_tier": seller.subscription_tier or "FREE",
        "subscription_expires_at": seller.subscription_expires_at,
    }


async def _issue_token(
    db: AsyncSession,
    seller_id: uuid.UUID,
    purpose: str,
    ttl_minutes: int,
) -> str:
    """Issue a single-use account token, storing only its SHA-256 digest."""
    now = datetime.now(timezone.utc)
    prior_result = await db.execute(
        select(AccountToken)
        .where(
            AccountToken.seller_id == seller_id,
            AccountToken.purpose == purpose,
            AccountToken.used_at.is_(None),
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    for prior in prior_result.scalars().all():
        prior.used_at = now

    raw = secrets.token_urlsafe(32)
    db.add(
        AccountToken(
            id=uuid.uuid4(),
            seller_id=seller_id,
            purpose=purpose,
            token_hash=_hash_token(raw),
            expires_at=now + timedelta(minutes=ttl_minutes),
            used_at=None,
            created_at=now,
        )
    )
    return raw


class RegisterRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(..., min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        return _validate_strong_password(v)


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(max_length=72)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=72)
    new_password: str = Field(..., min_length=8, max_length=72)

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        return _validate_strong_password(v)


class ForgotPasswordRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=254)


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=1, max_length=256)
    new_password: str = Field(..., min_length=8, max_length=72)

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        return _validate_strong_password(v)


class VerifyEmailConfirmRequest(BaseModel):
    token: str = Field(..., min_length=1, max_length=256)


@router.post("/register", summary="Register a new seller account")
async def register(req: RegisterRequest, request: Request, db: AsyncSession = Depends(get_db)):
    if request.headers.get("origin"):
        from app.core.browser_session import require_origin
        require_origin(request)
    await check_login_limit(request, req.email)
    result = await db.execute(select(Seller).where(Seller.email == req.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = await asyncio.to_thread(get_password_hash, req.password)
    new_seller = Seller(email=req.email, hashed_password=hashed_password)
    db.add(new_seller)
    await db.commit()
    await db.refresh(new_seller)

    return {"status": "success", "message": "Seller created", "seller_id": new_seller.id}


@router.post("/login", summary="Login to get JWT token")
async def login(req: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    if request.headers.get("origin"):
        from app.core.browser_session import require_origin
        require_origin(request)
    await check_login_limit(request, req.email)
    result = await db.execute(select(Seller).where(Seller.email == req.email))
    seller = result.scalar_one_or_none()

    # A real bcrypt hash keeps unknown accounts on the same expensive path.
    dummy = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6Ttxb1gphNz3Y5oTQb8LrR3jMG65i"
    valid = await asyncio.to_thread(verify_password, req.password, seller.hashed_password if seller else dummy)
    if not seller or not valid:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if req.password.casefold() in {"admin123", "password123", "admin123!"}:
        raise HTTPException(403, "Legacy development credentials require an administrator-assisted password reset")
    await account(db, seller.id)
    if seller.role == "AGENT":
        await authorized_shop(db, seller.id)

    token = create_access_token({
        "sub": str(seller.id),
        "ver": seller.token_version or 0,
        "email": seller.email,
        "is_superadmin": seller.is_superadmin,
        "role": seller.role,
        "shop_id": str(seller.shop_id) if seller.shop_id else None,
    })
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", summary="Get logged-in profile")
async def get_me(seller_id: str = Depends(get_current_seller), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Seller).where(Seller.id == uuid.UUID(seller_id)))
    seller = result.scalar_one_or_none()
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")
    shop_id = seller.shop_id
    if seller.role == "OWNER":
        from app.models.shop import Shop
        shops = (await db.execute(select(Shop).where(Shop.owner_id == seller.id))).scalars().all()
        if len(shops) > 1:
            raise HTTPException(409, "One shop per owner; reconcile shop configuration")
        shop_id = shops[0].id if shops else None
    return _profile_payload(seller, shop_id)


@router.post("/change-password", summary="Change password and revoke all existing sessions")
async def change_password(
    req: ChangePasswordRequest,
    response: Response,
    seller_id: str = Depends(get_current_seller),
    db: AsyncSession = Depends(get_db),
):
    seller = await account(db, seller_id, lock=True)
    valid = await asyncio.to_thread(
        verify_password, req.current_password, seller.hashed_password
    )
    if not valid:
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    if req.new_password == req.current_password:
        raise HTTPException(
            status_code=400,
            detail="New password must be different from your current password",
        )

    seller.hashed_password = await asyncio.to_thread(get_password_hash, req.new_password)
    seller.token_version = (seller.token_version or 0) + 1
    await db.commit()

    from app.core.browser_session import clear_session_cookie
    clear_session_cookie(response)
    return {"status": "password_changed", "relogin_required": True}


@router.post("/forgot-password", summary="Request a password reset email")
async def forgot_password(
    req: ForgotPasswordRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    if request.headers.get("origin"):
        from app.core.browser_session import require_origin
        require_origin(request)
    email = req.email.strip()
    await check_login_limit(request, email)

    result = await db.execute(select(Seller).where(Seller.email == email))
    seller = result.scalar_one_or_none()

    if seller and seller.is_active:
        raw_token = await _issue_token(
            db, seller.id, "password_reset", PASSWORD_RESET_TTL_MINUTES
        )
        await db.commit()
        reset_link = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?token={raw_token}"
        delivery = await send_email(
            to_email=seller.email,
            subject="Reset your TokoAI password",
            text_body=(
                "We received a request to reset your TokoAI password.\n\n"
                f"Open this link within {PASSWORD_RESET_TTL_MINUTES} minutes to set a new password:\n"
                f"{reset_link}\n\n"
                "If you did not request a password reset, you can safely ignore this message."
            ),
        )
        delivery_status = delivery.status
    else:
        delivery_status = "sent" if _is_email_configured() else "disabled"

    if delivery_status == "disabled":
        message = (
            "Email delivery is disabled in this environment. "
            "Configure an email provider or contact your administrator to reset your password."
        )
    elif delivery_status == "failed":
        message = (
            "Password reset email could not be delivered right now. Please try again later."
        )
    else:
        message = (
            "If an active account matches that email, password reset instructions have been sent."
        )

    response.headers["Cache-Control"] = "no-store"
    return {
        "status": "accepted",
        "delivery_status": delivery_status,
        "message": message,
    }


@router.post("/reset-password", summary="Reset password using a single-use token")
async def reset_password(
    req: ResetPasswordRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    if request.headers.get("origin"):
        from app.core.browser_session import require_origin
        require_origin(request)
    raw_token = req.token.strip()
    token_hash = _hash_token(raw_token)
    await check_login_limit(request, f"reset:{token_hash[:16]}")

    now = datetime.now(timezone.utc)
    token_result = await db.execute(
        select(AccountToken)
        .where(
            AccountToken.token_hash == token_hash,
            AccountToken.purpose == "password_reset",
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    token_row = token_result.scalar_one_or_none()
    if (
        not token_row
        or token_row.used_at is not None
        or _as_utc(token_row.expires_at) <= now
    ):
        raise HTTPException(
            status_code=400, detail="Invalid or expired password reset token"
        )

    seller_result = await db.execute(
        select(Seller)
        .where(Seller.id == token_row.seller_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    seller = seller_result.scalar_one_or_none()
    if not seller or not seller.is_active:
        raise HTTPException(
            status_code=400, detail="Invalid or expired password reset token"
        )

    seller.hashed_password = await asyncio.to_thread(get_password_hash, req.new_password)
    seller.token_version = (seller.token_version or 0) + 1
    token_row.used_at = now
    await db.commit()

    response.headers["Cache-Control"] = "no-store"
    return {"status": "password_reset"}


@router.post("/verify-email/request", summary="Request an email verification link")
async def request_email_verification(
    request: Request,
    response: Response,
    seller_id: str = Depends(get_current_seller),
    db: AsyncSession = Depends(get_db),
):
    await check_login_limit(request, f"verify:{seller_id}")
    seller = await account(db, seller_id, lock=True)
    response.headers["Cache-Control"] = "no-store"
    if seller.email_verified:
        return {"status": "already_verified"}

    raw_token = await _issue_token(
        db, seller.id, "email_verify", EMAIL_VERIFY_TTL_MINUTES
    )
    await db.commit()

    verify_link = f"{settings.FRONTEND_URL.rstrip('/')}/verify-email?token={raw_token}"
    delivery = await send_email(
        to_email=seller.email,
        subject="Verify your TokoAI email address",
        text_body=(
            "Please verify your email address for your TokoAI account.\n\n"
            f"Open this link within 24 hours to confirm your email:\n{verify_link}\n\n"
            "If you did not request this verification, you can safely ignore this message."
        ),
    )
    return {
        "status": "requested",
        "delivery_status": delivery.status,
        "detail": delivery.detail,
    }


@router.post("/verify-email/confirm", summary="Confirm email ownership using a single-use token")
async def confirm_email_verification(
    req: VerifyEmailConfirmRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    if request.headers.get("origin"):
        from app.core.browser_session import require_origin
        require_origin(request)
    token_hash = _hash_token(req.token.strip())
    now = datetime.now(timezone.utc)

    token_result = await db.execute(
        select(AccountToken)
        .where(
            AccountToken.token_hash == token_hash,
            AccountToken.purpose == "email_verify",
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    token_row = token_result.scalar_one_or_none()
    if (
        not token_row
        or token_row.used_at is not None
        or _as_utc(token_row.expires_at) <= now
    ):
        raise HTTPException(
            status_code=400, detail="Invalid or expired email verification token"
        )

    seller_result = await db.execute(
        select(Seller)
        .where(Seller.id == token_row.seller_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    seller = seller_result.scalar_one_or_none()
    if not seller or not seller.is_active:
        raise HTTPException(
            status_code=400, detail="Invalid or expired email verification token"
        )

    seller.email_verified = True
    seller.email_verified_at = now
    token_row.used_at = now
    await db.commit()

    response.headers["Cache-Control"] = "no-store"
    return {"status": "verified"}


class InviteRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(..., min_length=8, max_length=72)
    shop_id: uuid.UUID | None = None

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        return _validate_strong_password(v)

@router.post("/invite", summary="Invite a staff agent to a shop")
async def invite_staff(
    req: InviteRequest, 
    owner_id: str = Depends(get_current_owner), 
    db: AsyncSession = Depends(get_db)
):
    target_shop = await authorized_shop(db, owner_id, req.shop_id, owner_only=True, lock=True)

    # Check if email exists
    result = await db.execute(select(Seller).where(Seller.email == req.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    from app.models.seller import SellerRole
    hashed_password = await asyncio.to_thread(get_password_hash, req.password)
    new_staff = Seller(
        email=req.email, 
        hashed_password=hashed_password,
        role=SellerRole.AGENT.value,
        shop_id=target_shop.id
    )
    db.add(new_staff)
    await db.commit()
    await db.refresh(new_staff)
    
    return {"status": "success", "message": "Staff invited successfully", "staff_id": new_staff.id}


@router.get("/staff", summary="List staff agents for the owner's shop")
async def list_staff(
    owner_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    shop = await authorized_shop(db, owner_id, owner_only=True)
    result = await db.execute(
        select(Seller)
        .where(Seller.shop_id == shop.id, Seller.role == "AGENT")
        .order_by(Seller.created_at.desc())
    )
    staff_members = result.scalars().all()
    return [
        {
            "id": str(s.id),
            "email": s.email,
            "is_active": s.is_active,
            "created_at": s.created_at,
        }
        for s in staff_members
    ]


@router.post("/staff/{staff_id}/toggle-active", summary="Suspend or reactivate a staff agent")
async def toggle_staff_active(
    staff_id: uuid.UUID,
    owner_id: str = Depends(get_current_owner),
    db: AsyncSession = Depends(get_db),
):
    # Lock order: owner -> shop -> target staff
    shop = await authorized_shop(db, owner_id, owner_only=True, lock=True)
    result = await db.execute(
        select(Seller)
        .where(
            Seller.id == staff_id,
            Seller.shop_id == shop.id,
            Seller.role == "AGENT",
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    staff = result.scalar_one_or_none()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff member not found")

    staff.is_active = not staff.is_active
    staff.token_version = (staff.token_version or 0) + 1
    await db.commit()

    return {
        "id": str(staff.id),
        "email": staff.email,
        "is_active": staff.is_active,
        "message": f"Staff account {'reactivated' if staff.is_active else 'suspended'}",
    }


@router.post("/logout", summary="Revoke all sessions for the current account")
async def logout(response: Response, seller_id: str = Depends(get_current_seller), db: AsyncSession = Depends(get_db)):
    seller = await account(db, seller_id, lock=True)
    seller.token_version = (seller.token_version or 0) + 1
    seller.automation_version = (seller.automation_version or 0) + 1
    await db.commit()
    from app.core.browser_session import clear_session_cookie
    clear_session_cookie(response)
    return {"status": "success", "scope": "all_sessions"}


@router.post("/browser-clear", summary="Clear this browser cookie without claiming server revocation")
async def browser_clear(request: Request, response: Response):
    from app.core.browser_session import require_origin, clear_session_cookie
    require_origin(request)
    clear_session_cookie(response)
    return {"status": "cleared", "scope": "this_browser_only"}


@router.post("/browser-login", summary="Create an HttpOnly browser session")
async def browser_login(req: LoginRequest, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    from app.core.browser_session import require_origin, set_session_cookie
    from app.core.auth import verify_token
    from fastapi.security import HTTPAuthorizationCredentials
    require_origin(request)
    result = await login(req, request, db)
    token = result["access_token"]
    claims = verify_token(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
    set_session_cookie(response, token, claims["exp"])
    return {"status": "authenticated"}


@router.post("/browser-exchange", summary="Move a current legacy Bearer session into an HttpOnly cookie")
async def browser_exchange(request: Request, response: Response, seller_id: str = Depends(get_current_seller)):
    from app.core.browser_session import require_origin, set_session_cookie
    from app.core.auth import verify_token
    from fastapi.security import HTTPAuthorizationCredentials
    require_origin(request)
    authorization = request.headers.get("authorization", "")
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "A current Bearer session is required")
    token = authorization[7:]
    claims = verify_token(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
    set_session_cookie(response, token, claims["exp"])
    return {"status": "authenticated"}  # never extend the original expiration


@router.get("/session", summary="Read current browser profile and session-bound CSRF proof")
async def browser_profile(request: Request, response: Response, seller_id: str = Depends(get_current_seller), db: AsyncSession = Depends(get_db)):
    from app.core.browser_session import cookie_name, proof
    from app.core.auth import get_signing_key, verify_token
    from fastapi.security import HTTPAuthorizationCredentials
    token = request.cookies.get(cookie_name())
    if not token:
        raise HTTPException(401, "Browser session required")
    claims = verify_token(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
    if claims["sub"] != seller_id:
        raise HTTPException(401, "Conflicting session identities")
    response.headers["Cache-Control"] = "no-store"
    return {"user": await get_me(seller_id, db), "expires_at": claims["exp"],
            "session_id": proof(token, get_signing_key(), "view"), "csrf_token": proof(token, get_signing_key())}
