from fastapi import APIRouter, Depends, HTTPException, Request, Response
import asyncio
import uuid
from app.core.login_limit import check_login_limit
from app.core.tenancy import account, authorized_shop
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, Field, field_validator
from app.core.db import get_db
from app.models.seller import Seller
from app.core.auth import get_password_hash, verify_password, create_access_token
import re

router = APIRouter()

class RegisterRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(..., min_length=8, max_length=72)

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.match(r"^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$", v):
            raise ValueError("Password must contain at least one letter, one number, and one special character.")
        return v

class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(max_length=72)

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
        "shop_id": str(seller.shop_id) if seller.shop_id else None
    })
    return {"access_token": token, "token_type": "bearer"}

from app.core.auth import get_current_seller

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
    return {
        "id": seller.id,
        "email": seller.email,
        "bot_tone": seller.bot_tone,
        "is_superadmin": seller.is_superadmin,
        "role": seller.role,
        "shop_id": shop_id
    }

from app.core.auth import get_current_owner

class InviteRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(..., min_length=8, max_length=72)
    shop_id: uuid.UUID | None = None

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.match(r"^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$", v):
            raise ValueError("Password must contain at least one letter, one number, and one special character.")
        return v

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
