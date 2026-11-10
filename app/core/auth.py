"""JWT proves identity; database records authorize every request."""
import uuid
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, Security, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings
from app.core.db import AsyncSessionLocal
from app.core.tenancy import account, authorized_shop

security = HTTPBearer(auto_error=False)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7


def get_signing_key() -> str:
    key = settings.JWT_SECRET_KEY.get_secret_value() if settings.JWT_SECRET_KEY else ""
    if len(key.strip().encode("utf-8")) < 32 or key.lower() in {"change-me-to-a-random-secret-at-least-32-bytes", "your-super-secret-key-change-in-production"}:
        raise HTTPException(503, "Authentication signing key is not configured securely")
    return key


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return len(plain_password.encode()) <= 72 and bcrypt.checkpw(plain_password.encode(), hashed_password.encode())
    except (ValueError, TypeError):
        return False


def get_password_hash(password: str) -> str:
    if len(password.encode()) > 72:
        raise ValueError("Password exceeds bcrypt's 72-byte limit")
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def create_access_token(data: dict):
    now = datetime.now(timezone.utc)
    return jwt.encode({**data, "ver": data.get("ver", 0), "iat": now, "jti": str(uuid.uuid4()),
                       "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)}, get_signing_key(), algorithm=ALGORITHM)


def verify_token(credentials: HTTPAuthorizationCredentials = Security(security), request: Request = None):
    from app.core.browser_session import cookie_name, verify_csrf, proof
    encoded = credentials.credentials if credentials and credentials.scheme.lower() == "bearer" else None
    browser = encoded is None
    if browser and request is not None:
        encoded = request.cookies.get(cookie_name())
    if not encoded:
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(encoded, get_signing_key(), algorithms=[ALGORITHM], options={"require": ["sub", "exp"]})
        uuid.UUID(payload["sub"])
        if type(payload.get("ver", 0)) is not int:
            raise ValueError("Invalid session version")
        if browser:
            marker = request.headers.get("x-session-id")
            if marker and marker != proof(encoded, get_signing_key(), "view"):
                raise HTTPException(401, "Browser session changed")
            verify_csrf(request, encoded, get_signing_key())
        return payload
    except (jwt.InvalidTokenError, ValueError, TypeError, AttributeError) as exc:
        raise HTTPException(401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"}) from exc


async def get_auth_db():
    # Separate session: auth reads must not autobegin a route's transactional service.
    async with AsyncSessionLocal() as session:
        yield session


async def current_account(payload: dict = Depends(verify_token), db=Depends(get_auth_db)):
    seller = await account(db, payload["sub"])
    if payload.get("ver", 0) != (seller.token_version or 0):
        raise HTTPException(401, "Session revoked")
    if seller.role == "AGENT":
        await authorized_shop(db, seller.id)
    return seller


async def get_current_seller(seller=Depends(current_account)):
    return str(seller.id)


async def get_superadmin(seller=Depends(current_account)):
    if not seller.is_superadmin:
        raise HTTPException(403, "Platform administrator permission is required")
    return str(seller.id)


async def get_current_owner(seller=Depends(current_account)):
    if seller.role != "OWNER":
        raise HTTPException(403, "Shop owner permission is required")
    return str(seller.id)


async def get_current_agent(seller=Depends(current_account)):
    return str(seller.id)


async def get_current_shop_owner(seller=Depends(current_account), db=Depends(get_auth_db)):
    await authorized_shop(db, seller.id, owner_only=True)
    return str(seller.id)
