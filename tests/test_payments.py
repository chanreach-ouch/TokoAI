"""Payment regressions execute the real service/routes with an isolated fake DB.

The fake serializes transactions and checks uniqueness; PostgreSQL locking itself
is covered separately by the opt-in integration tests, not claimed here.
"""

import asyncio
import copy
import uuid
from contextlib import asynccontextmanager
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.testclient import TestClient
from pydantic import SecretStr, ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.sql import operators
from sqlalchemy.sql.elements import BooleanClauseList

from app.config import settings
from app.core.auth import create_access_token, verify_token, get_auth_db
from app.core.db import get_db
from app.main import app
from app.models.customer import Customer
from app.models.order import Order
from app.models.payment_transaction import PaymentTransaction
from app.models.seller import Seller
from app.models.shop import Shop
from app.models.user import User
from app.services.payments import (
    ManualPaymentConfirmation, PaymentError, SETTLED_STATUS,
    confirm_manual_payment, require_settled_payment,
)


class FakeSession:
    def __init__(self, rows):
        self.rows = rows
        self.lock = asyncio.Lock()
        self.statements = []
        self.commits = 0
        self.rollbacks = 0
        self.added = []

    @asynccontextmanager
    async def begin(self):
        async with self.lock:
            old_rows = list(self.rows)
            snapshots = [
                (row, {c.key: copy.deepcopy(getattr(row, c.key)) for c in row.__table__.columns})
                for row in old_rows
            ]
            try:
                yield
                await self.flush()
                self.commits += 1
            except Exception:
                self.rows[:] = old_rows
                for row, snapshot in snapshots:
                    for key, value in snapshot.items():
                        setattr(row, key, value)
                self.rollbacks += 1
                raise

    def _matches(self, row, condition):
        if isinstance(condition, BooleanClauseList):
            return all(self._matches(row, part) for part in condition.clauses)
        left, right = getattr(row, condition.left.key), condition.right.value
        if condition.operator is operators.eq:
            return left == right
        raise AssertionError(f"Unsupported test predicate: {condition}")

    async def execute(self, statement):
        self.statements.append(statement)
        model = statement.column_descriptions[0]["entity"]
        rows = [r for r in self.rows if isinstance(r, model)]
        for condition in statement._where_criteria:
            rows = [r for r in rows if self._matches(r, condition)]
        result = MagicMock()
        result.scalar_one_or_none.side_effect = lambda: rows[0] if rows else None
        result.scalars.return_value.all.return_value = rows
        return result

    def add(self, row):
        self.rows.append(row)
        self.added.append(row)

    async def flush(self):
        refs = [r.bank_ref_id for r in self.rows if isinstance(r, PaymentTransaction)]
        if len(set(refs)) != len(refs):
            raise IntegrityError("duplicate reference", {}, Exception("unique reference"))

    async def commit(self):
        await self.flush()
        self.commits += 1


@pytest.fixture
def world():
    owner = Seller(id=uuid.uuid4(), role="OWNER", is_active=True)
    other = Seller(id=uuid.uuid4(), role="OWNER", is_active=True)
    shop = Shop(id=uuid.uuid4(), owner_id=owner.id, name="Shop A", bakong_merchant_id="merchant-a")
    foreign_shop = Shop(id=uuid.uuid4(), owner_id=other.id, name="Shop B", bakong_merchant_id="merchant-b")
    staff = Seller(id=uuid.uuid4(), role="AGENT", is_active=True, shop_id=shop.id)
    shop.is_active = foreign_shop.is_active = True
    buyer = User(id=1, shop_id=shop.id, tiktok_open_id="buyer-a")
    foreign_buyer = User(id=2, shop_id=foreign_shop.id, tiktok_open_id="buyer-b")
    order = Order(id=1, shop_id=shop.id, user_id=1, total_amount_usd=Decimal("100.00"), status="PENDING", payment_method="KHQR")
    foreign_order = Order(id=2, shop_id=foreign_shop.id, user_id=2, total_amount_usd=Decimal("100.00"), status="PENDING", payment_method="KHQR")
    customer = Customer(id=uuid.uuid4(), shop_id=shop.id, platform_id="buyer-a", lifetime_value_usd=0, total_orders=1)
    foreign_customer = Customer(id=uuid.uuid4(), shop_id=foreign_shop.id, platform_id="buyer-b", lifetime_value_usd=0, total_orders=1)
    for seller in (owner, other, staff):
        seller.ai_enabled, seller.token_version, seller.automation_version = True, 0, 0
        seller.ai_trust_mode = "AUTOPILOT"
        seller.ai_token_usage, seller.ai_message_limit = 0, 50
    buyer.channel = foreign_buyer.channel = "tiktok"
    customer.platform_source = foreign_customer.platform_source = "tiktok"
    db = FakeSession([owner, other, shop, foreign_shop, staff, buyer, foreign_buyer, order, foreign_order, customer, foreign_customer])
    return SimpleNamespace(**locals())


def confirmation(**overrides):
    data = dict(buyer_id=1, merchant_id="merchant-a", amount="100.00", currency="USD", bank_name="Bank", transaction_reference="BANK-001", funds_received=True)
    return ManualPaymentConfirmation(**(data | overrides))


async def settle(w, **overrides):
    args = dict(actor_id=w.owner.id, shop_id=w.shop.id, order_id=1, confirmation=confirmation())
    return await confirm_manual_payment(w.db, **(args | overrides))


@pytest.mark.parametrize("changes", [
    {"amount": "0"}, {"amount": "-1"}, {"amount": "NaN"}, {"amount": "Infinity"},
    {"amount": "100.001"}, {"currency": "KHR"}, {"currency": "EUR"},
    {"buyer_id": 0}, {"buyer_id": True}, {"merchant_id": "  "},
    {"transaction_reference": ""}, {"transaction_reference": "bad reference"},
    {"funds_received": False}, {"funds_received": "true"}, {"funds_received": 1},
    {"chat_id": str(uuid.uuid4())},
])
def test_confirmation_requires_exact_valid_input(changes):
    with pytest.raises(ValidationError):
        confirmation(**changes)


@pytest.mark.asyncio
async def test_settlement_is_attributed_and_replay_does_not_credit_twice(world):
    first = await settle(world)
    replay = await settle(world)
    assert first.payment_status == SETTLED_STATUS and not first.idempotent
    assert replay.idempotent and first.payment_id == replay.payment_id
    assert world.order.status == "PAID"
    assert world.customer.lifetime_value_usd == 100
    assert world.customer.total_orders == 1
    assert world.foreign_customer.lifetime_value_usd == 0
    assert world.foreign_order.status == "PENDING"
    txs = [r for r in world.db.rows if isinstance(r, PaymentTransaction)]
    assert len(txs) == 1 and txs[0].raw_payload["confirmed_by"] == str(world.owner.id)
    locked_models = {
        q.column_descriptions[0]["entity"] for q in world.db.statements
        if q._for_update_arg is not None
    }
    assert {Seller, Shop, Order, Customer} <= locked_models


@pytest.mark.parametrize("case,code", [
    ("foreign_shop", 404), ("foreign_order", 404), ("foreign_owner", 404),
    ("staff", 403), ("suspended", 403), ("suspended_shop", 403), ("revoked_role", 403),
    ("wrong_buyer", 409), ("wrong_merchant", 409), ("wrong_amount", 409),
    ("cancelled", 409), ("already_paid", 409), ("shipped", 409),
    ("cod", 409), ("missing_customer", 409), ("ambiguous_customer", 409), ("wrong_crm_link", 409),
])
@pytest.mark.asyncio
async def test_invalid_settlement_has_no_financial_effects(world, case, code):
    args = {}
    if case == "foreign_shop": args["shop_id"] = world.foreign_shop.id
    elif case == "foreign_order": args["order_id"] = world.foreign_order.id
    elif case == "foreign_owner": args["actor_id"] = world.other.id
    elif case == "staff": args["actor_id"] = world.staff.id
    elif case == "suspended": world.owner.is_active = False
    elif case == "suspended_shop": world.shop.is_active = False
    elif case == "revoked_role": world.owner.role = "AGENT"
    elif case == "wrong_buyer": args["confirmation"] = confirmation(buyer_id=2)
    elif case == "wrong_merchant": args["confirmation"] = confirmation(merchant_id="merchant-b")
    elif case == "wrong_amount": args["confirmation"] = confirmation(amount="0.01")
    elif case in {"cancelled", "already_paid", "shipped"}: world.order.status = {"cancelled":"CANCELLED", "already_paid":"PAID", "shipped":"SHIPPED"}[case]
    elif case == "cod": world.order.payment_method = "COD"
    elif case == "missing_customer": world.db.rows.remove(world.customer)
    elif case == "ambiguous_customer": world.db.rows.append(Customer(id=uuid.uuid4(),shop_id=world.shop.id,platform_id="buyer-a",platform_source="tiktok"))
    elif case == "wrong_crm_link": world.buyer.customer_id = world.foreign_customer.id
    before = world.order.status
    with pytest.raises(PaymentError) as error:
        await settle(world, **args)
    assert error.value.status_code == code
    assert world.order.status == before and world.customer.lifetime_value_usd == 0
    assert not any(isinstance(r, PaymentTransaction) for r in world.db.rows)
    assert world.db.rollbacks == 1


@pytest.mark.asyncio
async def test_reference_cannot_pay_another_order_or_shop(world):
    await settle(world)
    world.db.rows.append(Order(id=3,shop_id=world.shop.id,user_id=1,total_amount_usd=Decimal("100"),status="PENDING",payment_method="KHQR"))
    with pytest.raises(PaymentError, match="cannot be reused"):
        await settle(world, order_id=3)
    with pytest.raises(PaymentError, match="conflicts"):
        await settle(world, actor_id=world.other.id, shop_id=world.foreign_shop.id, order_id=2,
                     confirmation=confirmation(buyer_id=2,merchant_id="merchant-b"))
    assert world.foreign_order.status == "PENDING" and world.foreign_customer.lifetime_value_usd == 0
    assert world.customer.lifetime_value_usd == 100


@pytest.mark.asyncio
async def test_second_reference_does_not_credit_order_again(world):
    await settle(world)
    world.order.status = "PENDING"  # A legacy/manual state edit cannot reopen settlement.
    with pytest.raises(PaymentError):
        await settle(world, confirmation=confirmation(transaction_reference="BANK-002"))
    assert world.customer.lifetime_value_usd == 100


@pytest.mark.asyncio
async def test_shared_platform_id_never_credits_foreign_shop(world):
    world.foreign_customer.platform_id = world.customer.platform_id
    await settle(world)
    assert world.customer.lifetime_value_usd == 100
    assert world.foreign_customer.lifetime_value_usd == 0


@pytest.mark.asyncio
async def test_altered_replay_is_rejected_without_new_effects(world):
    await settle(world)
    with pytest.raises(PaymentError):
        await settle(world, confirmation=confirmation(bank_name="Different bank"))
    assert world.customer.lifetime_value_usd == 100
    assert world.order.status == "PAID"


@pytest.mark.asyncio
async def test_serialized_simultaneous_replays_have_one_effect(world):
    results = await asyncio.gather(settle(world), settle(world))
    assert sorted(r.idempotent for r in results) == [False, True]
    assert world.customer.lifetime_value_usd == 100
    assert len([r for r in world.db.rows if isinstance(r, PaymentTransaction)]) == 1


@pytest.mark.asyncio
async def test_fulfillment_requires_authoritative_ledger_not_status(world):
    world.order.status = "PAID"
    with pytest.raises(PaymentError):
        await require_settled_payment(world.db, world.order)
    world.db.rows.append(PaymentTransaction(id=uuid.uuid4(),shop_id=world.shop.id,order_id=1,bank_ref_id="OCR-FAKE",amount_usd=100,status="VERIFIED"))
    with pytest.raises(PaymentError):
        await require_settled_payment(world.db, world.order)
    world.order.status = "PENDING"
    await settle(world)
    await require_settled_payment(world.db, world.order)


@pytest.fixture
def api_client(world, monkeypatch):
    monkeypatch.setattr(settings, "JWT_SECRET_KEY", SecretStr("test-only-random-signing-value-0123456789"))
    async def fake_db(): yield world.db
    previous = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = fake_db
    app.dependency_overrides[get_auth_db] = fake_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    app.dependency_overrides.update(previous)


def auth_header(account, role="OWNER"):
    return {"Authorization": "Bearer " + create_access_token({"sub":str(account.id),"role":role})}


def test_forged_callbacks_never_open_a_database_transaction(api_client, world):
    for payload in [{"status":"SUCCESS","order_id":1,"amount":100}, {"status":"SUCCESS","order_id":2,"amount":0,"chat_id":str(uuid.uuid4())}, {}]:
        assert api_client.post("/api/v1/webhooks/bakong/",json=payload).status_code == 503
    assert world.order.status == "PENDING" and not any(q.column_descriptions[0]["entity"] is Order for q in world.db.statements)


def test_manual_confirmation_api_requires_current_active_owner(api_client, world):
    url = f"/api/v1/seller/shops/{world.shop.id}/orders/1/confirm-payment"
    body = confirmation().model_dump(mode="json")
    assert api_client.post(url,json=body).status_code in {401,403}
    assert api_client.post(url,json=body,headers=auth_header(world.staff,"AGENT")).status_code == 403
    world.owner.is_active = False
    assert api_client.post(url,json=body,headers=auth_header(world.owner)).status_code == 403
    world.owner.is_active = True
    response = api_client.post(url,json=body,headers=auth_header(world.owner))
    assert response.status_code == 200 and response.json()["payment_status"] == SETTLED_STATUS
    replay = api_client.post(url,json=body,headers=auth_header(world.owner))
    assert replay.status_code == 200 and replay.json()["idempotent"]


def test_generic_status_patch_cannot_mark_paid_or_shipped(api_client, world):
    for status in ["PAID","SHIPPED"]:
        response = api_client.patch("/api/v1/orders/1",json={"status":status},headers=auth_header(world.owner))
        assert response.status_code == 422
    assert world.order.status == "PENDING" and not any(q.column_descriptions[0]["entity"] is Order for q in world.db.statements)


@pytest.mark.parametrize("key", [None, SecretStr(""), SecretStr("short-key")])
def test_unconfigured_signing_cannot_issue_or_accept_tokens(monkeypatch, key):
    monkeypatch.setattr(settings,"JWT_SECRET_KEY",key)
    with pytest.raises(HTTPException) as error:
        create_access_token({"sub":str(uuid.uuid4())})
    assert error.value.status_code == 503
    with pytest.raises(HTTPException) as error:
        verify_token(HTTPAuthorizationCredentials(scheme="Bearer",credentials="forged"))
    assert error.value.status_code == 503


@pytest.mark.parametrize("attached", [False, True])
@pytest.mark.parametrize("message", ["check receipt", "buy"])
@pytest.mark.asyncio
async def test_model_receipt_claim_cannot_mutate_payment_or_choose_order(world, attached, message):
    from app.agent import rag
    cm = MagicMock()
    cm.__aenter__ = AsyncMock(return_value=world.db)
    cm.__aexit__ = AsyncMock(return_value=False)
    reply = SimpleNamespace(function_calls=[SimpleNamespace(name="confirm_payment_slip",args={"bank_name":"Fake","amount":0.01,"transaction_ref":"REPLAY","order_id":2})])
    generate = AsyncMock(return_value=reply)
    with patch.object(rag,"AsyncSessionLocal",return_value=cm), patch.object(rag,"retrieve_relevant_products",AsyncMock(return_value=[])), patch.object(rag,"load_image_part",AsyncMock(return_value=None)), patch.object(rag,"check_policy",AsyncMock()), patch.object(rag.client.aio.models,"generate_content",generate):
        result = await rag.run_agent("buyer-a",world.shop.id,message,[],image_url="fake-image" if attached else None, policy_ticket=SimpleNamespace(shop_id=world.shop.id, buyer_id="buyer-a", channel="tiktok", mode="AUTOPILOT"))
    assert "does not verify payment" in result
    assert world.order.status == world.foreign_order.status == "PENDING"
    assert world.customer.lifetime_value_usd == 0 and not world.db.added
    assert generate.await_count == (0 if message == "check receipt" else 1)
