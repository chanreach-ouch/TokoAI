"""Unit and async API tests for SaaS subscription billing (Bakong KHQR, Stripe, Admin review)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import hmac
import json
import re
import time
from types import SimpleNamespace
from unittest.mock import MagicMock
from urllib.parse import parse_qs
import uuid

from crccheck.crc import Crc16CcittFalse
from fastapi import FastAPI
import httpx
from pydantic import SecretStr
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.sql import operators
from sqlalchemy.sql.elements import BooleanClauseList, UnaryExpression

from app.api.v1.billing import router as billing_router
from app.config import settings
from app.core.auth import create_access_token, get_auth_db
from app.core.db import get_db
from app.models.billing import SubscriptionInvoice
from app.models.seller import Seller
from app.models.shop import Shop
from app.services.billing import (
    SAAS_PLANS,
    create_invoice,
    list_plans,
    verify_stripe_signature,
)


class AsyncFakeBillingSession:
    """In-memory async SQLAlchemy session supporting WHERE, ORDER BY DESC, FOR UPDATE, and unique ref checks."""

    def __init__(self, rows: list):
        self.rows = rows
        self.pending_added: list = []
        self.statements = []
        self.locked_entities: list[tuple[str, uuid.UUID | None]] = []
        self.commits = 0
        self.rollbacks = 0
        self._snapshot = self._take_snapshot()

    def _take_snapshot(self) -> dict[int, dict]:
        snap: dict[int, dict] = {}
        for row in self.rows:
            snap[id(row)] = {
                k: v for k, v in row.__dict__.items() if not k.startswith("_")
            }
        return snap

    def _matches(self, row, condition) -> bool:
        if isinstance(condition, BooleanClauseList):
            return all(self._matches(row, part) for part in condition.clauses)
        left = getattr(row, condition.left.key)
        right = condition.right.value
        if condition.operator is operators.eq:
            return left == right
        raise AssertionError(f"Unsupported predicate in fake session: {condition}")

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

    def add(self, obj):
        self.pending_added.append(obj)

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
        # Enforce uq_sub_invoice_active_payment_ref partial unique index
        all_rows = self.rows + self.pending_added
        seen_active_refs: set[str] = set()
        for row in all_rows:
            if isinstance(row, SubscriptionInvoice):
                if row.payment_reference is not None and row.status in {"SUBMITTED", "PAID"}:
                    if row.payment_reference in seen_active_refs:
                        raise IntegrityError(
                            "duplicate key value violates unique constraint uq_sub_invoice_active_payment_ref",
                            params=None,
                            orig=Exception("uq_sub_invoice_active_payment_ref"),
                        )
                    seen_active_refs.add(row.payment_reference)

        self.rows.extend(self.pending_added)
        self.pending_added.clear()
        self._snapshot = self._take_snapshot()
        self.commits += 1

    async def rollback(self):
        self.pending_added.clear()
        for row in self.rows:
            saved = self._snapshot.get(id(row))
            if saved is not None:
                for k, v in saved.items():
                    setattr(row, k, v)
        self.rollbacks += 1


def auth_headers(seller: Seller, **extra_claims) -> dict[str, str]:
    token = create_access_token(
        {"sub": str(seller.id), "ver": seller.token_version or 0, **extra_claims}
    )
    return {"Authorization": f"Bearer {token}"}


def sign_stripe_payload(raw_body: bytes, secret: str, ts: int | None = None) -> str:
    timestamp = int(time.time()) if ts is None else ts
    sig = hmac.new(
        secret.encode("utf-8"),
        f"{timestamp}.".encode("utf-8") + raw_body,
        hashlib.sha256,
    ).hexdigest()
    return f"t={timestamp},v1={sig}"


@pytest.fixture
def billing_env(monkeypatch):
    monkeypatch.setattr(settings, "JWT_SECRET_KEY", SecretStr("test-billing-signing-key-" + "x" * 32))
    monkeypatch.setattr(settings, "FRONTEND_URL", "http://localhost:3000")
    monkeypatch.setattr(settings, "TOKOAI_BILLING_BAKONG_ID", "tokoai_hq@aba")
    monkeypatch.setattr(settings, "TOKOAI_BILLING_ACCOUNT_NAME", "TOKOAI CAMBODIA")
    monkeypatch.setattr(settings, "STRIPE_SECRET_KEY", None)
    monkeypatch.setattr(settings, "STRIPE_WEBHOOK_SECRET", None)
    monkeypatch.setattr(settings, "STRIPE_PRICE_STARTER", "")
    monkeypatch.setattr(settings, "STRIPE_PRICE_PRO", "")
    monkeypatch.setattr(settings, "STRIPE_PRICE_ENTERPRISE", "")

    base_time = datetime(2026, 12, 10, 9, 0, 0, tzinfo=timezone.utc)
    superadmin = Seller(
        id=uuid.uuid4(),
        email="superadmin@tokoai.test",
        hashed_password="x",
        role="OWNER",
        is_superadmin=True,
        is_active=True,
        token_version=0,
        automation_version=0,
        ai_token_usage=0,
        ai_message_limit=5000,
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
        ai_token_usage=42,
        ai_message_limit=50,
        subscription_tier="FREE",
        subscription_expires_at=None,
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
        ai_token_usage=10,
        ai_message_limit=50,
        subscription_tier="FREE",
        subscription_expires_at=None,
        created_at=base_time + timedelta(minutes=2),
    )
    shop_a = Shop(
        id=uuid.uuid4(),
        owner_id=owner_a.id,
        name="Phnom Penh Boutique",
        is_active=True,
        created_at=base_time + timedelta(minutes=1),
    )
    staff_a = Seller(
        id=uuid.uuid4(),
        email="agent-a@shop.test",
        hashed_password="x",
        role="AGENT",
        shop_id=shop_a.id,
        is_superadmin=False,
        is_active=True,
        token_version=0,
        automation_version=0,
        ai_token_usage=0,
        ai_message_limit=50,
        subscription_tier="FREE",
        created_at=base_time + timedelta(minutes=3),
    )

    rows = [superadmin, owner_a, owner_b, shop_a, staff_a]
    db = AsyncFakeBillingSession(rows)
    auth_db = AsyncFakeBillingSession(rows)

    test_app = FastAPI()
    test_app.include_router(billing_router, prefix="/api/v1/billing")

    async def override_db():
        yield db

    async def override_auth_db():
        yield auth_db

    test_app.dependency_overrides[get_db] = override_db
    test_app.dependency_overrides[get_auth_db] = override_auth_db

    return SimpleNamespace(
        app=test_app,
        db=db,
        auth_db=auth_db,
        rows=rows,
        superadmin=superadmin,
        owner_a=owner_a,
        owner_b=owner_b,
        shop_a=shop_a,
        staff_a=staff_a,
    )


def _client(app: FastAPI) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    )


def test_list_plans_authoritative_catalog(billing_env):
    assert SAAS_PLANS["FREE"].monthly_usd == Decimal("0.00")
    assert SAAS_PLANS["FREE"].ai_message_limit == 50
    assert SAAS_PLANS["STARTER"].monthly_usd == Decimal("19.00")
    assert SAAS_PLANS["STARTER"].ai_message_limit == 1000
    assert SAAS_PLANS["PRO"].monthly_usd == Decimal("49.00")
    assert SAAS_PLANS["PRO"].ai_message_limit == 5000
    assert SAAS_PLANS["ENTERPRISE"].monthly_usd == Decimal("129.00")
    assert SAAS_PLANS["ENTERPRISE"].ai_message_limit == 25000

    catalog = list_plans()
    assert [p["tier"] for p in catalog["plans"]] == ["FREE", "STARTER", "PRO", "ENTERPRISE"]
    assert catalog["bakong_khqr_configured"] is True
    assert catalog["stripe_configured"] is False
    assert catalog["billing_account_name"] == "TOKOAI CAMBODIA"


@pytest.mark.anyio
async def test_get_plans_endpoint_and_staff_forbidden(billing_env):
    async with _client(billing_env.app) as client:
        owner_res = await client.get(
            "/api/v1/billing/plans",
            headers=auth_headers(billing_env.owner_a),
        )
        assert owner_res.status_code == 200
        body = owner_res.json()
        assert len(body["plans"]) == 4
        assert body["bakong_khqr_configured"] is True
        assert body["stripe_configured"] is False
        assert body["current_subscription"]["subscription_tier"] == "FREE"
        assert body["current_subscription"]["ai_token_usage"] == 42
        assert body["current_subscription"]["ai_message_limit"] == 50

        staff_res = await client.get(
            "/api/v1/billing/plans",
            headers=auth_headers(billing_env.staff_a),
        )
        assert staff_res.status_code == 403


@pytest.mark.anyio
async def test_create_bakong_khqr_invoice_and_valid_crc(billing_env, monkeypatch):
    async with _client(billing_env.app) as client:
        res = await client.post(
            "/api/v1/billing/invoices",
            headers=auth_headers(billing_env.owner_a),
            json={
                "target_tier": "PRO",
                "billing_months": 3,
                "payment_method": "BAKONG_KHQR",
            },
        )
        assert res.status_code == 200
        data = res.json()
        inv = data["invoice"]
        assert data["checkout_url"] is None
        assert re.match(r"^INV-\d{6}-[0-9A-F]{6}$", inv["invoice_number"])
        assert inv["target_tier"] == "PRO"
        assert inv["target_message_limit"] == 5000
        assert inv["billing_months"] == 3
        assert inv["amount_usd"] == 147.0
        assert inv["status"] == "PENDING_PAYMENT"
        assert inv["shop_id"] == str(billing_env.shop_a.id)

        khqr = inv["khqr_payload"]
        assert isinstance(khqr, str)
        assert "5406147.00" in khqr
        assert "tokoai_hq@aba" in khqr
        expected_crc = f"{Crc16CcittFalse.calc(khqr[:-4].encode('utf-8')):04X}"
        assert khqr[-4:] == expected_crc

        # Without Bakong ID configured AND owner without a shop (owner_b) -> khqr_payload is None
        monkeypatch.setattr(settings, "TOKOAI_BILLING_BAKONG_ID", "")
        res_no_khqr = await client.post(
            "/api/v1/billing/invoices",
            headers=auth_headers(billing_env.owner_b),
            json={
                "target_tier": "STARTER",
                "billing_months": 1,
                "payment_method": "BAKONG_KHQR",
            },
        )
        assert res_no_khqr.status_code == 200
        inv_b = res_no_khqr.json()["invoice"]
        assert inv_b["khqr_payload"] is None
        assert inv_b["shop_id"] is None
        assert inv_b["amount_usd"] == 19.0

        # Invalid tier and invalid duration rejected
        bad_tier = await client.post(
            "/api/v1/billing/invoices",
            headers=auth_headers(billing_env.owner_a),
            json={"target_tier": "FREE", "billing_months": 1, "payment_method": "BAKONG_KHQR"},
        )
        assert bad_tier.status_code == 422

        bad_months = await client.post(
            "/api/v1/billing/invoices",
            headers=auth_headers(billing_env.owner_a),
            json={"target_tier": "PRO", "billing_months": 13, "payment_method": "BAKONG_KHQR"},
        )
        assert bad_months.status_code == 422


@pytest.mark.anyio
async def test_submit_bank_payment_cross_tenant_isolation_and_duplicate_ref(billing_env):
    async with _client(billing_env.app) as client:
        inv_a = (
            await client.post(
                "/api/v1/billing/invoices",
                headers=auth_headers(billing_env.owner_a),
                json={"target_tier": "STARTER", "billing_months": 1, "payment_method": "BAKONG_KHQR"},
            )
        ).json()["invoice"]
        inv_b = (
            await client.post(
                "/api/v1/billing/invoices",
                headers=auth_headers(billing_env.owner_b),
                json={"target_tier": "STARTER", "billing_months": 1, "payment_method": "BAKONG_KHQR"},
            )
        ).json()["invoice"]

        # Cross-tenant isolation: owner_b cannot submit or cancel owner_a's invoice (404)
        cross_submit = await client.post(
            f"/api/v1/billing/invoices/{inv_a['id']}/submit-payment",
            headers=auth_headers(billing_env.owner_b),
            json={"bank_name": "ABA Bank", "payment_reference": "ABA-99999"},
        )
        assert cross_submit.status_code == 404

        cross_cancel = await client.post(
            f"/api/v1/billing/invoices/{inv_a['id']}/cancel",
            headers=auth_headers(billing_env.owner_b),
        )
        assert cross_cancel.status_code == 404

        # Owner listing is strictly tenant-scoped
        list_b = (
            await client.get("/api/v1/billing/invoices", headers=auth_headers(billing_env.owner_b))
        ).json()
        assert [i["id"] for i in list_b] == [inv_b["id"]]

        # Invalid reference format rejected
        bad_ref = await client.post(
            f"/api/v1/billing/invoices/{inv_a['id']}/submit-payment",
            headers=auth_headers(billing_env.owner_a),
            json={"bank_name": "ABA Bank", "payment_reference": "!!!bad ref!!!"},
        )
        assert bad_ref.status_code == 422

        # Owner A submits valid bank transfer reference
        submit_a = await client.post(
            f"/api/v1/billing/invoices/{inv_a['id']}/submit-payment",
            headers=auth_headers(billing_env.owner_a),
            json={
                "bank_name": "ABA Bank",
                "payment_reference": "ABA-20261214-001",
                "merchant_note": "Paid from shop owner account",
            },
        )
        assert submit_a.status_code == 200
        submitted = submit_a.json()
        assert submitted["status"] == "SUBMITTED"
        assert submitted["bank_name"] == "ABA Bank"
        assert submitted["payment_reference"] == "ABA-20261214-001"
        assert submitted["merchant_note"] == "Paid from shop owner account"

        # Submitting already-SUBMITTED invoice cannot be cancelled
        cant_cancel = await client.post(
            f"/api/v1/billing/invoices/{inv_a['id']}/cancel",
            headers=auth_headers(billing_env.owner_a),
        )
        assert cant_cancel.status_code == 409

        # Duplicate active payment reference rejected with 409
        dup_submit = await client.post(
            f"/api/v1/billing/invoices/{inv_b['id']}/submit-payment",
            headers=auth_headers(billing_env.owner_b),
            json={"bank_name": "ABA Bank", "payment_reference": "ABA-20261214-001"},
        )
        assert dup_submit.status_code == 409

        # Owner B can cancel PENDING_PAYMENT invoice
        cancel_b = await client.post(
            f"/api/v1/billing/invoices/{inv_b['id']}/cancel",
            headers=auth_headers(billing_env.owner_b),
        )
        assert cancel_b.status_code == 200
        assert cancel_b.json()["status"] == "CANCELLED"


@pytest.mark.anyio
async def test_superadmin_atomic_approval_double_approve_409_and_expiry_extension(billing_env):
    async with _client(billing_env.app) as client:
        inv = (
            await client.post(
                "/api/v1/billing/invoices",
                headers=auth_headers(billing_env.owner_a),
                json={"target_tier": "PRO", "billing_months": 3, "payment_method": "BAKONG_KHQR"},
            )
        ).json()["invoice"]

        await client.post(
            f"/api/v1/billing/invoices/{inv['id']}/submit-payment",
            headers=auth_headers(billing_env.owner_a),
            json={"bank_name": "ACLEDA", "payment_reference": "ACL-778899"},
        )

        # Non-superadmin blocked from admin billing routes
        assert (
            await client.get(
                "/api/v1/billing/admin/invoices",
                headers=auth_headers(billing_env.owner_a),
            )
        ).status_code == 403
        assert (
            await client.post(
                f"/api/v1/billing/admin/invoices/{inv['id']}/approve",
                headers=auth_headers(billing_env.owner_a),
            )
        ).status_code == 403

        # Superadmin lists all invoices enriched with email + shop name
        admin_list = await client.get(
            "/api/v1/billing/admin/invoices",
            headers=auth_headers(billing_env.superadmin),
        )
        assert admin_list.status_code == 200
        items = admin_list.json()
        assert len(items) == 1
        assert items[0]["seller_email"] == billing_env.owner_a.email
        assert items[0]["shop_name"] == billing_env.shop_a.name

        billing_env.db.locked_entities.clear()
        before_approve = datetime.now(timezone.utc)
        approve_res = await client.post(
            f"/api/v1/billing/admin/invoices/{inv['id']}/approve",
            headers=auth_headers(billing_env.superadmin),
            json={"reset_usage": True},
        )
        assert approve_res.status_code == 200
        approved = approve_res.json()
        assert approved["invoice"]["status"] == "PAID"
        assert approved["invoice"]["reviewed_by"] == str(billing_env.superadmin.id)
        assert approved["invoice"]["paid_at"] is not None

        # Verify atomic row-level lock order: SubscriptionInvoice -> Seller
        assert billing_env.db.locked_entities == [
            ("SubscriptionInvoice", uuid.UUID(inv["id"])),
            ("Seller", billing_env.owner_a.id),
        ]

        assert billing_env.owner_a.subscription_tier == "PRO"
        assert billing_env.owner_a.ai_message_limit == 5000
        assert billing_env.owner_a.ai_token_usage == 0
        assert billing_env.owner_a.subscription_expires_at is not None
        expected_min_expiry = before_approve + timedelta(days=89, hours=23)
        assert billing_env.owner_a.subscription_expires_at >= expected_min_expiry

        first_expiry = billing_env.owner_a.subscription_expires_at

        # Double approve fails with 409 and does NOT extend expiry again
        double_res = await client.post(
            f"/api/v1/billing/admin/invoices/{inv['id']}/approve",
            headers=auth_headers(billing_env.superadmin),
        )
        assert double_res.status_code == 409
        assert billing_env.owner_a.subscription_expires_at == first_expiry

        # Renewing while active extends from existing future subscription_expires_at
        inv2 = (
            await client.post(
                "/api/v1/billing/invoices",
                headers=auth_headers(billing_env.owner_a),
                json={"target_tier": "ENTERPRISE", "billing_months": 1, "payment_method": "BAKONG_KHQR"},
            )
        ).json()["invoice"]
        approve2 = await client.post(
            f"/api/v1/billing/admin/invoices/{inv2['id']}/approve",
            headers=auth_headers(billing_env.superadmin),
        )
        assert approve2.status_code == 200
        assert billing_env.owner_a.subscription_tier == "ENTERPRISE"
        assert billing_env.owner_a.ai_message_limit == 25000
        assert billing_env.owner_a.subscription_expires_at == first_expiry + timedelta(days=30)


@pytest.mark.anyio
async def test_rejection_and_resubmission_flow(billing_env):
    async with _client(billing_env.app) as client:
        inv = (
            await client.post(
                "/api/v1/billing/invoices",
                headers=auth_headers(billing_env.owner_a),
                json={"target_tier": "STARTER", "billing_months": 1, "payment_method": "BAKONG_KHQR"},
            )
        ).json()["invoice"]

        # Rejecting before SUBMITTED fails with 409
        early_reject = await client.post(
            f"/api/v1/billing/admin/invoices/{inv['id']}/reject",
            headers=auth_headers(billing_env.superadmin),
            json={"reason": "Not submitted yet"},
        )
        assert early_reject.status_code == 409

        await client.post(
            f"/api/v1/billing/invoices/{inv['id']}/submit-payment",
            headers=auth_headers(billing_env.owner_a),
            json={"bank_name": "Wing", "payment_reference": "WING-WRONG-1"},
        )

        reject_res = await client.post(
            f"/api/v1/billing/admin/invoices/{inv['id']}/reject",
            headers=auth_headers(billing_env.superadmin),
            json={"reason": "Reference not found in bank statement"},
        )
        assert reject_res.status_code == 200
        rejected = reject_res.json()["invoice"]
        assert rejected["status"] == "REJECTED"
        assert rejected["rejection_reason"] == "Reference not found in bank statement"
        assert rejected["reviewed_by"] == str(billing_env.superadmin.id)

        # Owner can resubmit corrected reference; rejection_reason clears
        resubmit = await client.post(
            f"/api/v1/billing/invoices/{inv['id']}/submit-payment",
            headers=auth_headers(billing_env.owner_a),
            json={"bank_name": "ABA Bank", "payment_reference": "ABA-FIXED-2026"},
        )
        assert resubmit.status_code == 200
        resubmitted = resubmit.json()
        assert resubmitted["status"] == "SUBMITTED"
        assert resubmitted["rejection_reason"] is None
        assert resubmitted["payment_reference"] == "ABA-FIXED-2026"


@pytest.mark.anyio
async def test_stripe_503_when_unconfigured_and_mocked_checkout_creation(billing_env, monkeypatch):
    async with _client(billing_env.app) as client:
        res_503 = await client.post(
            "/api/v1/billing/invoices",
            headers=auth_headers(billing_env.owner_a),
            json={"target_tier": "PRO", "billing_months": 1, "payment_method": "STRIPE"},
        )
        assert res_503.status_code == 503
        assert "Stripe card checkout is not configured yet" in res_503.json()["detail"]
        assert not [r for r in billing_env.rows if isinstance(r, SubscriptionInvoice)]

    # Now configure Stripe secret key and verify mocked async httpx Checkout Session creation
    monkeypatch.setattr(settings, "STRIPE_SECRET_KEY", SecretStr("sk_test_fake_stripe_key_12345"))
    captured: dict = {}

    def stripe_handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["auth"] = request.headers.get("Authorization")
        captured["form"] = parse_qs(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={
                "id": "cs_test_checkout_987",
                "url": "https://checkout.stripe.com/c/pay/cs_test_checkout_987",
            },
        )

    result = await create_invoice(
        billing_env.db,
        owner_id=billing_env.owner_a.id,
        target_tier="PRO",
        billing_months=2,
        payment_method="STRIPE",
        transport=httpx.MockTransport(stripe_handler),
    )

    invoice = result["invoice"]
    assert result["checkout_url"] == "https://checkout.stripe.com/c/pay/cs_test_checkout_987"
    assert invoice.stripe_checkout_session_id == "cs_test_checkout_987"
    assert invoice.amount_usd == Decimal("98.00")
    assert captured["url"] == "https://api.stripe.com/v1/checkout/sessions"
    assert captured["auth"] == "Bearer sk_test_fake_stripe_key_12345"
    assert captured["form"]["mode"] == ["payment"]
    assert captured["form"]["client_reference_id"] == [str(invoice.id)]
    assert captured["form"]["metadata[invoice_id]"] == [str(invoice.id)]
    assert captured["form"]["line_items[0][quantity]"] == ["2"]


def test_verify_stripe_signature_unit():
    secret = "whsec_test_unit_secret_abc"
    body = b'{"id":"evt_1","type":"checkout.session.completed"}'
    now_ts = 1_760_000_000

    valid_header = sign_stripe_payload(body, secret, ts=now_ts)
    assert verify_stripe_signature(body, valid_header, secret, now_ts=now_ts) is True

    # Multiple v1 signatures (secret rotation)
    rotated = f"t={now_ts},v1=deadbeef,{valid_header.split(',', 1)[1]}"
    assert verify_stripe_signature(body, rotated, secret, now_ts=now_ts) is True

    # Wrong secret
    assert verify_stripe_signature(body, valid_header, "whsec_wrong", now_ts=now_ts) is False

    # Tampered body
    assert verify_stripe_signature(body + b" ", valid_header, secret, now_ts=now_ts) is False

    # Timestamp outside 300s tolerance window
    assert verify_stripe_signature(body, valid_header, secret, now_ts=now_ts + 301) is False
    assert verify_stripe_signature(body, valid_header, secret, now_ts=now_ts - 301) is False

    # Missing/malformed headers
    assert verify_stripe_signature(body, "", secret, now_ts=now_ts) is False
    assert verify_stripe_signature(body, "t=notanint,v1=abc", secret, now_ts=now_ts) is False


@pytest.mark.anyio
async def test_stripe_webhook_503_401_and_idempotent_activation(billing_env, monkeypatch):
    invoice = SubscriptionInvoice(
        id=uuid.uuid4(),
        seller_id=billing_env.owner_a.id,
        shop_id=billing_env.shop_a.id,
        invoice_number="INV-202612-ABCDEF",
        target_tier="ENTERPRISE",
        target_message_limit=25000,
        amount_usd=Decimal("129.00"),
        currency="USD",
        billing_months=1,
        payment_method="STRIPE",
        status="PENDING_PAYMENT",
        stripe_checkout_session_id="cs_test_webhook_001",
        created_at=datetime.now(timezone.utc),
    )
    billing_env.rows.append(invoice)

    event_payload = json.dumps(
        {
            "id": "evt_test_001",
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_test_webhook_001",
                    "payment_status": "paid",
                    "amount_total": 12900,
                    "customer": "cus_tokoai_001",
                    "client_reference_id": str(invoice.id),
                    "metadata": {"invoice_id": str(invoice.id)},
                }
            },
        }
    ).encode("utf-8")

    async with _client(billing_env.app) as client:
        # 503 when STRIPE_WEBHOOK_SECRET is unset
        res_503 = await client.post(
            "/api/v1/billing/stripe/webhook",
            content=event_payload,
            headers={"Stripe-Signature": "t=123,v1=abc"},
        )
        assert res_503.status_code == 503

        webhook_secret = "whsec_tokoai_test_999"
        monkeypatch.setattr(settings, "STRIPE_WEBHOOK_SECRET", SecretStr(webhook_secret))

        # 401 on invalid signature
        res_401 = await client.post(
            "/api/v1/billing/stripe/webhook",
            content=event_payload,
            headers={"Stripe-Signature": sign_stripe_payload(event_payload, "whsec_wrong")},
        )
        assert res_401.status_code == 401
        assert billing_env.owner_a.subscription_tier == "FREE"

        # Valid signature activates subscription atomically
        valid_sig = sign_stripe_payload(event_payload, webhook_secret)
        res_ok = await client.post(
            "/api/v1/billing/stripe/webhook",
            content=event_payload,
            headers={"Stripe-Signature": valid_sig},
        )
        assert res_ok.status_code == 200
        body = res_ok.json()
        assert body["status"] == "paid"
        assert body["idempotent"] is False
        assert invoice.status == "PAID"
        assert billing_env.owner_a.subscription_tier == "ENTERPRISE"
        assert billing_env.owner_a.ai_message_limit == 25000
        assert billing_env.owner_a.ai_token_usage == 0
        assert billing_env.owner_a.stripe_customer_id == "cus_tokoai_001"
        first_expiry = billing_env.owner_a.subscription_expires_at
        assert first_expiry is not None

        # Replaying the webhook is idempotent and does NOT extend expiry again
        res_replay = await client.post(
            "/api/v1/billing/stripe/webhook",
            content=event_payload,
            headers={"Stripe-Signature": valid_sig},
        )
        assert res_replay.status_code == 200
        replay_body = res_replay.json()
        assert replay_body["status"] == "already_paid"
        assert replay_body["idempotent"] is True
        assert billing_env.owner_a.subscription_expires_at == first_expiry
