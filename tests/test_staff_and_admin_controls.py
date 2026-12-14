"""Unit & async route tests for owner staff management and superadmin plan/quota controls."""

import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
import pytest
from pydantic import SecretStr
from sqlalchemy.sql import operators
from sqlalchemy.sql.elements import BooleanClauseList, UnaryExpression

from app.config import settings
from app.core.auth import create_access_token, get_auth_db
from app.core.db import get_db
from app.main import app
from app.models.seller import Seller
from app.models.shop import Shop


class AsyncFakeSession:
    """In-memory async SQLAlchemy session supporting WHERE, ORDER BY DESC, and FOR UPDATE tracking."""

    def __init__(self, rows: list):
        self.rows = rows
        self.statements = []
        self.locked_entities: list[tuple[str, uuid.UUID | None]] = []
        self.commits = 0

    def _matches(self, row, condition) -> bool:
        if isinstance(condition, BooleanClauseList):
            return all(self._matches(row, part) for part in condition.clauses)
        left = getattr(row, condition.left.key)
        right = condition.right.value
        if condition.operator is operators.eq:
            return left == right
        raise AssertionError(f"Unsupported predicate in test fake: {condition}")

    def _sort_rows(self, rows: list, order_by_clauses) -> list:
        ordered = list(rows)
        for clause in reversed(order_by_clauses):
            if isinstance(clause, UnaryExpression):
                col_key = clause.element.key
                reverse = clause.modifier is operators.desc_op
            else:
                col_key = clause.key
                reverse = False
            ordered.sort(
                key=lambda r: getattr(r, col_key) or datetime.min.replace(tzinfo=timezone.utc),
                reverse=reverse,
            )
        return ordered

    async def execute(self, statement):
        self.statements.append(statement)
        model = statement.column_descriptions[0]["entity"]
        rows = [r for r in self.rows if isinstance(r, model)]
        for condition in statement._where_criteria:
            rows = [r for r in rows if self._matches(r, condition)]
        if statement._order_by_clauses:
            rows = self._sort_rows(rows, statement._order_by_clauses)
        if getattr(statement, "_for_update_arg", None) is not None:
            for row in rows:
                self.locked_entities.append((model.__name__, getattr(row, "id", None)))

        result = MagicMock()
        result.scalar_one_or_none.side_effect = lambda: rows[0] if rows else None
        result.scalars.return_value.all.return_value = rows
        return result

    async def commit(self):
        self.commits += 1

    async def rollback(self):
        pass


def auth_headers(seller: Seller, **extra_claims) -> dict[str, str]:
    token = create_access_token(
        {"sub": str(seller.id), "ver": seller.token_version or 0, **extra_claims}
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def env(monkeypatch):
    monkeypatch.setattr(settings, "JWT_SECRET_KEY", SecretStr("test-signing-key-" + "x" * 32))

    base_time = datetime(2026, 11, 10, 9, 0, 0, tzinfo=timezone.utc)
    superadmin = Seller(
        id=uuid.uuid4(),
        email="superadmin@tokoai.test",
        hashed_password="x",
        role="OWNER",
        is_superadmin=True,
        is_active=True,
        token_version=0,
        automation_version=0,
        bot_tone="Professional",
        ai_trust_mode="BALANCED",
        ai_enabled=True,
        ai_token_usage=12,
        ai_message_limit=500,
        subscription_tier="PRO",
        created_at=base_time,
    )
    owner_a = Seller(
        id=uuid.uuid4(),
        email="owner-a@shop.test",
        hashed_password="x",
        role="OWNER",
        is_superadmin=False,
        is_active=True,
        token_version=0,
        automation_version=0,
        bot_tone="Friendly",
        ai_trust_mode="BALANCED",
        ai_enabled=True,
        ai_token_usage=35,
        ai_message_limit=50,
        subscription_tier="FREE",
        created_at=base_time + timedelta(minutes=1),
    )
    owner_b = Seller(
        id=uuid.uuid4(),
        email="owner-b@shop.test",
        hashed_password="x",
        role="OWNER",
        is_superadmin=False,
        is_active=True,
        token_version=0,
        automation_version=0,
        bot_tone="Professional",
        ai_trust_mode="CAUTIOUS",
        ai_enabled=True,
        ai_token_usage=5,
        ai_message_limit=200,
        subscription_tier="STARTER",
        created_at=base_time + timedelta(minutes=2),
    )
    owner_no_shop = Seller(
        id=uuid.uuid4(),
        email="new-owner@shop.test",
        hashed_password="x",
        role="OWNER",
        is_superadmin=False,
        is_active=True,
        token_version=0,
        automation_version=0,
        bot_tone="Friendly",
        ai_trust_mode="BALANCED",
        ai_enabled=True,
        ai_token_usage=0,
        ai_message_limit=50,
        subscription_tier="FREE",
        created_at=base_time + timedelta(minutes=3),
    )

    shop_a = Shop(
        id=uuid.uuid4(),
        owner_id=owner_a.id,
        name="Phnom Penh Kicks",
        is_active=True,
    )
    shop_b = Shop(
        id=uuid.uuid4(),
        owner_id=owner_b.id,
        name="Siem Reap Crafts",
        is_active=False,
    )

    staff_a_old = Seller(
        id=uuid.uuid4(),
        email="staff-a1@shop.test",
        hashed_password="x",
        role="AGENT",
        shop_id=shop_a.id,
        is_superadmin=False,
        is_active=True,
        token_version=0,
        automation_version=0,
        bot_tone="Friendly",
        ai_trust_mode="BALANCED",
        ai_enabled=True,
        ai_token_usage=0,
        ai_message_limit=50,
        subscription_tier="FREE",
        created_at=base_time + timedelta(minutes=10),
    )
    staff_a_new = Seller(
        id=uuid.uuid4(),
        email="staff-a2@shop.test",
        hashed_password="x",
        role="AGENT",
        shop_id=shop_a.id,
        is_superadmin=False,
        is_active=False,
        token_version=2,
        automation_version=0,
        bot_tone="Friendly",
        ai_trust_mode="BALANCED",
        ai_enabled=True,
        ai_token_usage=0,
        ai_message_limit=50,
        subscription_tier="FREE",
        created_at=base_time + timedelta(minutes=20),
    )
    staff_b = Seller(
        id=uuid.uuid4(),
        email="staff-b1@shop.test",
        hashed_password="x",
        role="AGENT",
        shop_id=shop_b.id,
        is_superadmin=False,
        is_active=True,
        token_version=0,
        automation_version=0,
        bot_tone="Professional",
        ai_trust_mode="BALANCED",
        ai_enabled=True,
        ai_token_usage=0,
        ai_message_limit=50,
        subscription_tier="FREE",
        created_at=base_time + timedelta(minutes=15),
    )

    rows = [
        superadmin,
        owner_a,
        owner_b,
        owner_no_shop,
        shop_a,
        shop_b,
        staff_a_old,
        staff_a_new,
        staff_b,
    ]
    db = AsyncFakeSession(rows)

    async def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_auth_db] = override_db
    try:
        yield SimpleNamespace(
            db=db,
            superadmin=superadmin,
            owner_a=owner_a,
            owner_b=owner_b,
            owner_no_shop=owner_no_shop,
            shop_a=shop_a,
            shop_b=shop_b,
            staff_a_old=staff_a_old,
            staff_a_new=staff_a_new,
            staff_b=staff_b,
        )
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_owner_lists_only_own_shop_staff_ordered_desc(env):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/api/v1/auth/staff", headers=auth_headers(env.owner_a))
        assert response.status_code == 200
        body = response.json()
        assert [item["email"] for item in body] == [
            "staff-a2@shop.test",
            "staff-a1@shop.test",
        ]
        assert set(body[0].keys()) == {"id", "email", "is_active", "created_at"}
        assert body[0]["id"] == str(env.staff_a_new.id)
        assert body[0]["is_active"] is False
        assert body[1]["id"] == str(env.staff_a_old.id)
        assert body[1]["is_active"] is True

        # Agent cannot list staff even with a forged OWNER claim in the JWT.
        denied = await client.get(
            "/api/v1/auth/staff",
            headers=auth_headers(env.staff_a_old, role="OWNER"),
        )
        assert denied.status_code == 403


@pytest.mark.asyncio
async def test_owner_toggle_staff_locks_order_flips_status_and_revokes_session(env):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        old_staff_headers = auth_headers(env.staff_a_old)
        assert (await client.get("/api/v1/auth/me", headers=old_staff_headers)).status_code == 200

        env.db.locked_entities.clear()
        suspend_resp = await client.post(
            f"/api/v1/auth/staff/{env.staff_a_old.id}/toggle-active",
            headers=auth_headers(env.owner_a),
        )
        assert suspend_resp.status_code == 200
        payload = suspend_resp.json()
        assert payload["id"] == str(env.staff_a_old.id)
        assert payload["email"] == env.staff_a_old.email
        assert payload["is_active"] is False
        assert "suspended" in payload["message"].lower()

        # Verify strict lock order: owner -> shop -> target staff
        assert env.db.locked_entities == [
            ("Seller", env.owner_a.id),
            ("Shop", env.shop_a.id),
            ("Seller", env.staff_a_old.id),
        ]
        assert env.staff_a_old.token_version == 1
        assert env.db.commits == 1

        # Existing staff JWT is immediately rejected.
        assert (await client.get("/api/v1/auth/me", headers=old_staff_headers)).status_code in {
            401,
            403,
        }

        # Reactivate: flips back to True and bumps token_version again (still revoking old ver=0 token).
        reactivate_resp = await client.post(
            f"/api/v1/auth/staff/{env.staff_a_old.id}/toggle-active",
            headers=auth_headers(env.owner_a),
        )
        assert reactivate_resp.status_code == 200
        assert reactivate_resp.json()["is_active"] is True
        assert env.staff_a_old.token_version == 2
        assert (await client.get("/api/v1/auth/me", headers=old_staff_headers)).status_code == 401
        assert (
            await client.get("/api/v1/auth/me", headers=auth_headers(env.staff_a_old))
        ).status_code == 200


@pytest.mark.asyncio
async def test_owner_toggle_staff_enforces_cross_tenant_isolation(env):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        # Owner A cannot toggle Owner B's staff member.
        foreign_resp = await client.post(
            f"/api/v1/auth/staff/{env.staff_b.id}/toggle-active",
            headers=auth_headers(env.owner_a),
        )
        assert foreign_resp.status_code == 404
        assert env.staff_b.is_active is True
        assert env.staff_b.token_version == 0

        # Owner A cannot toggle themselves or another OWNER via staff endpoint.
        self_resp = await client.post(
            f"/api/v1/auth/staff/{env.owner_a.id}/toggle-active",
            headers=auth_headers(env.owner_a),
        )
        assert self_resp.status_code == 404
        assert env.owner_a.is_active is True

        # Agent cannot toggle another staff member in the same shop.
        agent_resp = await client.post(
            f"/api/v1/auth/staff/{env.staff_a_new.id}/toggle-active",
            headers=auth_headers(env.staff_a_old, role="OWNER"),
        )
        assert agent_resp.status_code == 403


@pytest.mark.asyncio
async def test_superadmin_sellers_returns_enriched_shop_and_plan_fields(env):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        # Non-superadmin denied even with forged claim
        denied = await client.get(
            "/api/v1/admin/sellers",
            headers=auth_headers(env.owner_a, is_superadmin=True),
        )
        assert denied.status_code == 403

        resp = await client.get(
            "/api/v1/admin/sellers", headers=auth_headers(env.superadmin)
        )
        assert resp.status_code == 200
        by_email = {item["email"]: item for item in resp.json()}

        expected_keys = {
            "id",
            "email",
            "role",
            "created_at",
            "is_active",
            "bot_tone",
            "ai_token_usage",
            "ai_message_limit",
            "subscription_tier",
            "is_superadmin",
            "shop_id",
            "shop_name",
            "shop_is_active",
        }
        for row in by_email.values():
            assert set(row.keys()) == expected_keys

        owner_a_row = by_email["owner-a@shop.test"]
        assert owner_a_row["role"] == "OWNER"
        assert owner_a_row["shop_id"] == str(env.shop_a.id)
        assert owner_a_row["shop_name"] == "Phnom Penh Kicks"
        assert owner_a_row["shop_is_active"] is True
        assert owner_a_row["subscription_tier"] == "FREE"
        assert owner_a_row["ai_message_limit"] == 50
        assert owner_a_row["ai_token_usage"] == 35

        staff_b_row = by_email["staff-b1@shop.test"]
        assert staff_b_row["role"] == "AGENT"
        assert staff_b_row["shop_id"] == str(env.shop_b.id)
        assert staff_b_row["shop_name"] == "Siem Reap Crafts"
        assert staff_b_row["shop_is_active"] is False

        no_shop_row = by_email["new-owner@shop.test"]
        assert no_shop_row["shop_id"] is None
        assert no_shop_row["shop_name"] is None
        assert no_shop_row["shop_is_active"] is None


@pytest.mark.asyncio
async def test_superadmin_plan_update_and_agent_rejection(env):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        # Non-superadmin rejected
        forbidden = await client.patch(
            f"/api/v1/admin/sellers/{env.owner_a.id}/plan",
            json={"subscription_tier": "PRO", "ai_message_limit": 2000},
            headers=auth_headers(env.owner_a, is_superadmin=True),
        )
        assert forbidden.status_code == 403

        # Update owner plan without resetting usage
        env.db.locked_entities.clear()
        update_resp = await client.patch(
            f"/api/v1/admin/sellers/{env.owner_a.id}/plan",
            json={
                "subscription_tier": "PRO",
                "ai_message_limit": 2500,
                "reset_usage": False,
            },
            headers=auth_headers(env.superadmin),
        )
        assert update_resp.status_code == 200
        data = update_resp.json()
        assert data["subscription_tier"] == "PRO"
        assert data["ai_message_limit"] == 2500
        assert data["ai_token_usage"] == 35
        assert env.owner_a.subscription_tier == "PRO"
        assert env.owner_a.ai_message_limit == 2500
        assert env.owner_a.ai_token_usage == 35
        assert env.db.locked_entities == [("Seller", env.owner_a.id)]

        # Update owner plan with reset_usage=True
        reset_resp = await client.patch(
            f"/api/v1/admin/sellers/{env.owner_a.id}/plan",
            json={
                "subscription_tier": "ENTERPRISE",
                "ai_message_limit": 100000,
                "reset_usage": True,
            },
            headers=auth_headers(env.superadmin),
        )
        assert reset_resp.status_code == 200
        assert reset_resp.json()["ai_token_usage"] == 0
        assert env.owner_a.ai_token_usage == 0
        assert env.owner_a.subscription_tier == "ENTERPRISE"

        # Reject AGENT account with 409
        agent_resp = await client.patch(
            f"/api/v1/admin/sellers/{env.staff_a_old.id}/plan",
            json={"subscription_tier": "PRO", "ai_message_limit": 1000},
            headers=auth_headers(env.superadmin),
        )
        assert agent_resp.status_code == 409
        assert env.staff_a_old.subscription_tier == "FREE"
        assert env.staff_a_old.ai_message_limit == 50

        # Unknown seller returns 404
        missing_resp = await client.patch(
            f"/api/v1/admin/sellers/{uuid.uuid4()}/plan",
            json={"subscription_tier": "STARTER", "ai_message_limit": 300},
            headers=auth_headers(env.superadmin),
        )
        assert missing_resp.status_code == 404

        # Validation rejects invalid tier, out-of-range limits, non-strict bool/int, and extra fields
        for bad_payload in [
            {"subscription_tier": "ULTIMATE", "ai_message_limit": 100},
            {"subscription_tier": "PRO", "ai_message_limit": 0},
            {"subscription_tier": "PRO", "ai_message_limit": 100001},
            {"subscription_tier": "PRO", "ai_message_limit": True},
            {"subscription_tier": "PRO", "ai_message_limit": 100, "reset_usage": "true"},
            {"subscription_tier": "PRO", "ai_message_limit": 100, "extra_field": 1},
        ]:
            bad = await client.patch(
                f"/api/v1/admin/sellers/{env.owner_a.id}/plan",
                json=bad_payload,
                headers=auth_headers(env.superadmin),
            )
            assert bad.status_code == 422, f"Expected 422 for {bad_payload}, got {bad.status_code}"
