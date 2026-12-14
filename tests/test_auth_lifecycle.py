"""Tests for the complete auth lifecycle: change-password, forgot/reset password, and email verification."""

import hashlib
import re
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
from pydantic import SecretStr
from sqlalchemy.sql import operators
from sqlalchemy.sql.elements import BinaryExpression, BooleanClauseList

from app.config import settings
from app.core.auth import (
    create_access_token,
    get_auth_db,
    get_password_hash,
    verify_password,
)
from app.core.db import get_db
from app.main import app
from app.models.billing import AccountToken
from app.models.seller import Seller
from app.models.shop import Shop
from app.services.email import EmailDeliveryResult


class AsyncLifecycleFakeSession:
    """In-memory async SQLAlchemy session supporting eq, is_(None), add, and FOR UPDATE tracking."""

    def __init__(self, rows: list):
        self.rows = rows
        self.locked_entities: list[tuple[str, uuid.UUID | None]] = []
        self.commits = 0

    def _matches(self, row, condition) -> bool:
        if isinstance(condition, BooleanClauseList):
            return all(self._matches(row, part) for part in condition.clauses)
        if isinstance(condition, BinaryExpression):
            left = getattr(row, condition.left.key)
            if condition.operator is operators.is_:
                right = getattr(condition.right, "value", None)
                return left is right
            if condition.operator is operators.eq:
                return left == condition.right.value
        raise AssertionError(f"Unsupported predicate in test fake: {condition}")

    async def execute(self, statement):
        model = statement.column_descriptions[0]["entity"]
        rows = [r for r in self.rows if isinstance(r, model)]
        for condition in statement._where_criteria:
            rows = [r for r in rows if self._matches(r, condition)]
        if getattr(statement, "_for_update_arg", None) is not None:
            for row in rows:
                self.locked_entities.append((model.__name__, getattr(row, "id", None)))

        result = MagicMock()
        result.scalar_one_or_none.side_effect = lambda: rows[0] if rows else None
        result.scalars.return_value.all.return_value = rows
        return result

    def add(self, row):
        self.rows.append(row)

    async def commit(self):
        self.commits += 1

    async def rollback(self):
        pass


def auth_headers(seller: Seller) -> dict[str, str]:
    token = create_access_token(
        {"sub": str(seller.id), "ver": seller.token_version or 0}
    )
    return {"Authorization": f"Bearer {token}"}


def extract_token_from_email(text_body: str, path: str) -> str:
    match = re.search(rf"{re.escape(path)}\?token=([A-Za-z0-9_\-]+)", text_body)
    assert match is not None, f"Token link for {path} not found in email body"
    return match.group(1)


@pytest.fixture
def env(monkeypatch):
    monkeypatch.setattr(
        settings, "JWT_SECRET_KEY", SecretStr("test-lifecycle-signing-key-" + "x" * 32)
    )
    monkeypatch.setattr(settings, "FRONTEND_URL", "http://localhost:3000")
    monkeypatch.setattr(settings, "EMAIL_PROVIDER", "disabled")
    monkeypatch.setattr(settings, "RESEND_API_KEY", None)
    monkeypatch.setattr(settings, "SMTP_HOST", "")

    initial_password = "OldPassword1!"
    expires = datetime(2027, 1, 15, 0, 0, 0, tzinfo=timezone.utc)
    owner = Seller(
        id=uuid.uuid4(),
        email="merchant@tokoai.test",
        hashed_password=get_password_hash(initial_password),
        role="OWNER",
        is_superadmin=False,
        is_active=True,
        token_version=0,
        automation_version=0,
        bot_tone="Professional",
        ai_trust_mode="BALANCED",
        ai_enabled=True,
        ai_token_usage=10,
        ai_message_limit=500,
        subscription_tier="PRO",
        subscription_expires_at=expires,
        email_verified=False,
        email_verified_at=None,
    )
    inactive_owner = Seller(
        id=uuid.uuid4(),
        email="suspended@tokoai.test",
        hashed_password=get_password_hash(initial_password),
        role="OWNER",
        is_superadmin=False,
        is_active=False,
        token_version=0,
        automation_version=0,
        bot_tone="Professional",
        subscription_tier="FREE",
        email_verified=False,
    )
    shop = Shop(
        id=uuid.uuid4(),
        owner_id=owner.id,
        name="Phnom Penh Mart",
        is_active=True,
    )

    db = AsyncLifecycleFakeSession([owner, inactive_owner, shop])

    async def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_auth_db] = override_db
    try:
        yield SimpleNamespace(
            db=db,
            owner=owner,
            inactive_owner=inactive_owner,
            shop=shop,
            initial_password=initial_password,
        )
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_me_profile_includes_email_verified_and_subscription_fields(env):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.get("/api/v1/auth/me", headers=auth_headers(env.owner))
        assert resp.status_code == 200
        body = resp.json()
        assert body["email_verified"] is False
        assert body["subscription_tier"] == "PRO"
        assert datetime.fromisoformat(body["subscription_expires_at"]) == datetime(
            2027, 1, 15, 0, 0, 0, tzinfo=timezone.utc
        )


@pytest.mark.asyncio
async def test_change_password_validation_hash_update_and_session_revocation(env):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        old_headers = auth_headers(env.owner)
        old_hash = env.owner.hashed_password

        # Wrong current password -> 400
        wrong = await client.post(
            "/api/v1/auth/change-password",
            json={
                "current_password": "WrongPassword1!",
                "new_password": "NewPassword2!",
            },
            headers=old_headers,
        )
        assert wrong.status_code == 400
        assert env.owner.hashed_password == old_hash
        assert env.owner.token_version == 0

        # Same new password -> 400
        same = await client.post(
            "/api/v1/auth/change-password",
            json={
                "current_password": env.initial_password,
                "new_password": env.initial_password,
            },
            headers=old_headers,
        )
        assert same.status_code == 400
        assert env.owner.token_version == 0

        # Weak new password -> 422
        weak = await client.post(
            "/api/v1/auth/change-password",
            json={
                "current_password": env.initial_password,
                "new_password": "weakpassword",
            },
            headers=old_headers,
        )
        assert weak.status_code == 422

        # Valid change-password locks Seller, updates bcrypt hash, bumps token_version
        env.db.locked_entities.clear()
        ok = await client.post(
            "/api/v1/auth/change-password",
            json={
                "current_password": env.initial_password,
                "new_password": "BrandNewPass9@",
            },
            headers=old_headers,
        )
        assert ok.status_code == 200
        assert ok.json() == {"status": "password_changed", "relogin_required": True}
        assert ("Seller", env.owner.id) in env.db.locked_entities
        assert env.owner.token_version == 1
        assert verify_password("BrandNewPass9@", env.owner.hashed_password)
        assert not verify_password(env.initial_password, env.owner.hashed_password)

        # Previous JWT is immediately revoked
        assert (await client.get("/api/v1/auth/me", headers=old_headers)).status_code == 401
        # Fresh JWT with bumped token_version succeeds
        assert (
            await client.get("/api/v1/auth/me", headers=auth_headers(env.owner))
        ).status_code == 200


@pytest.mark.asyncio
async def test_forgot_password_anti_enumeration_hashed_storage_and_disabled_delivery(env):
    with patch("app.api.v1.auth.check_login_limit", AsyncMock()):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            # Untrusted Origin rejected
            bad_origin = await client.post(
                "/api/v1/auth/forgot-password",
                json={"email": env.owner.email},
                headers={"Origin": "https://evil.invalid"},
            )
            assert bad_origin.status_code == 403

            # Unknown email returns honest disabled status without creating any token
            unknown_resp = await client.post(
                "/api/v1/auth/forgot-password",
                json={"email": "nobody@tokoai.test"},
                headers={"Origin": settings.FRONTEND_URL},
            )
            assert unknown_resp.status_code == 200
            unknown_body = unknown_resp.json()
            assert unknown_body["status"] == "accepted"
            assert unknown_body["delivery_status"] == "disabled"
            assert not [r for r in env.db.rows if isinstance(r, AccountToken)]

            # Suspended seller also produces identical response and no token
            inactive_resp = await client.post(
                "/api/v1/auth/forgot-password",
                json={"email": env.inactive_owner.email},
            )
            assert inactive_resp.status_code == 200
            assert inactive_resp.json() == unknown_body
            assert not [r for r in env.db.rows if isinstance(r, AccountToken)]

            # Active seller produces identical anti-enumeration body when EMAIL_PROVIDER=disabled,
            # while storing only SHA-256 hash of raw token
            captured_bodies: list[str] = []
            from app.services.email import send_email as real_send_email

            async def spy_send_email(**kwargs):
                captured_bodies.append(kwargs["text_body"])
                return await real_send_email(**kwargs)

            with patch("app.api.v1.auth.send_email", side_effect=spy_send_email):
                known_resp = await client.post(
                    "/api/v1/auth/forgot-password",
                    json={"email": env.owner.email},
                )
            assert known_resp.status_code == 200
            assert known_resp.json() == unknown_body

            tokens = [r for r in env.db.rows if isinstance(r, AccountToken)]
            assert len(tokens) == 1
            raw_token = extract_token_from_email(captured_bodies[0], "/reset-password")
            assert tokens[0].purpose == "password_reset"
            assert tokens[0].token_hash != raw_token
            assert (
                tokens[0].token_hash
                == hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
            )
            assert tokens[0].used_at is None
            assert tokens[0].expires_at > datetime.now(timezone.utc) + timedelta(minutes=25)


@pytest.mark.asyncio
async def test_reset_password_single_use_expiry_supersede_and_revocation(env, monkeypatch):
    monkeypatch.setattr(settings, "EMAIL_PROVIDER", "resend")
    monkeypatch.setattr(settings, "RESEND_API_KEY", SecretStr("re_test_key"))
    sent_emails: list[dict] = []

    async def fake_send_email(**kwargs):
        sent_emails.append(kwargs)
        return EmailDeliveryResult(status="sent", provider="resend", detail="Accepted")

    with (
        patch("app.api.v1.auth.check_login_limit", AsyncMock()),
        patch("app.api.v1.auth.send_email", side_effect=fake_send_email),
    ):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            old_headers = auth_headers(env.owner)

            # Unknown email returns identical "sent" body without calling send_email
            unknown = await client.post(
                "/api/v1/auth/forgot-password", json={"email": "missing@tokoai.test"}
            )
            assert unknown.status_code == 200
            assert unknown.json()["delivery_status"] == "sent"
            assert len(sent_emails) == 0

            # First forgot-password request
            first = await client.post(
                "/api/v1/auth/forgot-password", json={"email": env.owner.email}
            )
            assert first.status_code == 200
            assert first.json() == unknown.json()
            token1 = extract_token_from_email(sent_emails[0]["text_body"], "/reset-password")

            # Second forgot-password request supersedes/invalidates the first token
            second = await client.post(
                "/api/v1/auth/forgot-password", json={"email": env.owner.email}
            )
            assert second.status_code == 200
            token2 = extract_token_from_email(sent_emails[1]["text_body"], "/reset-password")

            # Superseded token1 is rejected with 400
            rejected_old = await client.post(
                "/api/v1/auth/reset-password",
                json={"token": token1, "new_password": "ResetPass1!"},
            )
            assert rejected_old.status_code == 400

            # Unknown token rejected with 400
            rejected_bad = await client.post(
                "/api/v1/auth/reset-password",
                json={"token": "not-a-real-token", "new_password": "ResetPass1!"},
            )
            assert rejected_bad.status_code == 400

            # Valid token2 resets password, marks used_at, bumps token_version
            env.db.locked_entities.clear()
            reset_ok = await client.post(
                "/api/v1/auth/reset-password",
                json={"token": token2, "new_password": "ResetPass1!"},
            )
            assert reset_ok.status_code == 200
            assert reset_ok.json() == {"status": "password_reset"}
            assert verify_password("ResetPass1!", env.owner.hashed_password)
            assert env.owner.token_version == 1
            assert ("Seller", env.owner.id) in env.db.locked_entities

            # Old session is revoked
            assert (
                await client.get("/api/v1/auth/me", headers=old_headers)
            ).status_code == 401

            # Reusing token2 is rejected with 400
            reuse = await client.post(
                "/api/v1/auth/reset-password",
                json={"token": token2, "new_password": "AnotherPass2!"},
            )
            assert reuse.status_code == 400
            assert verify_password("ResetPass1!", env.owner.hashed_password)

            # Expired token is rejected with 400
            expired_raw = "expired-reset-token-value-1234567890"
            env.db.add(
                AccountToken(
                    id=uuid.uuid4(),
                    seller_id=env.owner.id,
                    purpose="password_reset",
                    token_hash=hashlib.sha256(expired_raw.encode("utf-8")).hexdigest(),
                    expires_at=datetime.now(timezone.utc) - timedelta(minutes=1),
                    used_at=None,
                )
            )
            expired_resp = await client.post(
                "/api/v1/auth/reset-password",
                json={"token": expired_raw, "new_password": "AnotherPass2!"},
            )
            assert expired_resp.status_code == 400


@pytest.mark.asyncio
async def test_email_verification_request_confirm_cross_purpose_and_reuse(env):
    sent_emails: list[dict] = []

    async def fake_send_email(**kwargs):
        sent_emails.append(kwargs)
        return EmailDeliveryResult(status="sent", provider="resend", detail="Accepted")

    with patch("app.api.v1.auth.check_login_limit", AsyncMock()):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            # Unauthenticated request rejected
            unauth = await client.post("/api/v1/auth/verify-email/request")
            assert unauth.status_code == 401

            # Disabled email delivery is reported honestly
            disabled_req = await client.post(
                "/api/v1/auth/verify-email/request", headers=auth_headers(env.owner)
            )
            assert disabled_req.status_code == 200
            assert disabled_req.json()["status"] == "requested"
            assert disabled_req.json()["delivery_status"] == "disabled"

            # Request again with mocked provider -> supersedes earlier token & returns sent
            with patch("app.api.v1.auth.send_email", side_effect=fake_send_email):
                sent_req = await client.post(
                    "/api/v1/auth/verify-email/request", headers=auth_headers(env.owner)
                )
            assert sent_req.status_code == 200
            assert sent_req.json()["status"] == "requested"
            assert sent_req.json()["delivery_status"] == "sent"
            verify_token = extract_token_from_email(
                sent_emails[0]["text_body"], "/verify-email"
            )

            # Cross-purpose check: email_verify token cannot reset password
            cross = await client.post(
                "/api/v1/auth/reset-password",
                json={"token": verify_token, "new_password": "CrossPass9!"},
            )
            assert cross.status_code == 400

            # Expired email_verify token rejected with 400
            expired_raw = "expired-verify-token-value-1234567890"
            env.db.add(
                AccountToken(
                    id=uuid.uuid4(),
                    seller_id=env.owner.id,
                    purpose="email_verify",
                    token_hash=hashlib.sha256(expired_raw.encode("utf-8")).hexdigest(),
                    expires_at=datetime.now(timezone.utc) - timedelta(seconds=5),
                    used_at=None,
                )
            )
            assert (
                await client.post(
                    "/api/v1/auth/verify-email/confirm", json={"token": expired_raw}
                )
            ).status_code == 400

            # Confirm with valid token succeeds
            confirm = await client.post(
                "/api/v1/auth/verify-email/confirm", json={"token": verify_token}
            )
            assert confirm.status_code == 200
            assert confirm.json() == {"status": "verified"}
            assert env.owner.email_verified is True
            assert env.owner.email_verified_at is not None

            # /me now reports email_verified = True
            me = await client.get("/api/v1/auth/me", headers=auth_headers(env.owner))
            assert me.status_code == 200
            assert me.json()["email_verified"] is True

            # Reusing verification token rejected with 400
            reuse = await client.post(
                "/api/v1/auth/verify-email/confirm", json={"token": verify_token}
            )
            assert reuse.status_code == 400

            # Requesting verification again when already verified returns already_verified
            already = await client.post(
                "/api/v1/auth/verify-email/request", headers=auth_headers(env.owner)
            )
            assert already.status_code == 200
            assert already.json() == {"status": "already_verified"}
