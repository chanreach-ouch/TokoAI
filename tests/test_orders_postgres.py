import asyncio
from datetime import datetime, timezone
from decimal import Decimal
import importlib.util
import uuid

from fastapi import HTTPException
import pytest
from sqlalchemy import func, select, text

from test_payments_postgres import payment_database
from test_orders import checkout
from app.models import Conversation, Customer, Order, PaymentTransaction, Product, Seller
from app.services.orders import OrderError, change_order_status, create_order
from app.services.payments import ManualPaymentConfirmation, PaymentError, confirm_manual_payment
from app.api.v1.seller import get_shop_persona, update_shop_persona, PersonaUpdateRequest


@pytest.fixture
async def commerce(payment_database):
    sessions, owners, shops = payment_database
    product_id = uuid.uuid4()
    async with sessions.begin() as session:
        owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
        owner.ai_trust_mode = "AUTOPILOT"
        session.add(Product(id=product_id, seller_id=owners[0], sku="TEE-A", name="Tee", price=10, stock=2,
                            variants=[{"size":"M","color":"Black","stock":2}]))
        buyer = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0]))).scalar_one()
        session.add(Conversation(shop_id=shops[0][0], channel="tiktok", seller_id=owners[0], customer_platform_id=buyer.platform_id, is_human_takeover=False))
    return sessions, owners, shops, product_id


async def buy(commerce, action="EVENT-1", **changes):
    sessions, _, shops, _ = commerce
    async with sessions() as session:
        customer = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0]))).scalar_one()
        buyer_id = customer.platform_id
        await session.rollback()
        return await create_order(session, shop_id=shops[0][0], buyer_platform_id=buyer_id,
                                  action_key=action, request=checkout(**changes))


async def inventory(commerce):
    sessions, owners, shops, product_id = commerce
    async with sessions() as session:
        product = (await session.execute(select(Product).where(Product.id == product_id, Product.seller_id == owners[0]))).scalar_one()
        count = (await session.execute(select(func.count(Order.id)).where(Order.shop_id == shops[0][0], Order.action_key.is_not(None)))).scalar_one()
        return product.stock, product.variants[0]["stock"], count


@pytest.mark.asyncio
async def test_concurrent_checkout_cannot_oversell(commerce):
    results = await asyncio.gather(buy(commerce, "EVENT-A", quantity=2), buy(commerce, "EVENT-B", quantity=2), return_exceptions=True)
    assert sum(isinstance(r, OrderError) for r in results) == 1
    assert not any(isinstance(r, Exception) and not isinstance(r, OrderError) for r in results)
    assert await inventory(commerce) == (0, 0, 1)


@pytest.mark.asyncio
async def test_concurrent_checkout_retry_is_idempotent(commerce):
    first, second = await asyncio.gather(buy(commerce), buy(commerce))
    assert first.id == second.id
    assert await inventory(commerce) == (1, 1, 1)
    with pytest.raises(OrderError):
        await buy(commerce, quantity=2)
    assert await inventory(commerce) == (1, 1, 1)


@pytest.mark.parametrize("changes", [
    {"sku":"unknown"}, {"size":"L"}, {"quantity":3},
    {"expected_unit_price":"1.00"}, {"delivery_city":"unknown"},
])
@pytest.mark.asyncio
async def test_bad_checkout_rolls_back_all_effects(commerce, changes):
    with pytest.raises(OrderError):
        await buy(commerce, **changes)
    assert await inventory(commerce) == (2, 2, 0)


@pytest.mark.asyncio
async def test_duplicate_or_foreign_skus_never_pick_first_match(commerce):
    sessions, owners, _, _ = commerce
    async with sessions.begin() as session:
        session.add(Product(id=uuid.uuid4(), seller_id=owners[1], sku="FOREIGN", name="Other", price=10, stock=10))
        session.add(Product(id=uuid.uuid4(), seller_id=owners[0], sku="TEE-A", name="Duplicate", price=10, stock=10))
    for sku in ["TEE-A", "FOREIGN"]:
        with pytest.raises(OrderError):
            await buy(commerce, sku=sku)
    assert await inventory(commerce) == (2, 2, 0)


@pytest.mark.parametrize("case", ["pause", "trust", "suspended", "negotiated"])
@pytest.mark.asyncio
async def test_checkout_enforces_current_policy(commerce, case):
    sessions, owners, _, product_id = commerce
    async with sessions.begin() as session:
        owner = (await session.execute(select(Seller).where(Seller.id == owners[0]))).scalar_one()
        conv = (await session.execute(select(Conversation).where(Conversation.seller_id == owners[0]))).scalar_one()
        if case == "pause": conv.is_human_takeover = True
        if case == "trust": owner.ai_trust_mode = "BALANCED"
        if case == "suspended": owner.is_active = False
        if case == "negotiated":
            conv.bargain_pending_product_id = product_id
            conv.bargain_offered_price = 5
            conv.last_bargain_at = datetime.now(timezone.utc)
    with pytest.raises((OrderError, HTTPException)):
        await buy(commerce)
    assert await inventory(commerce) == (2, 2, 0)


@pytest.mark.asyncio
async def test_concurrent_cancellation_restores_exact_reservation_once(commerce):
    created = await buy(commerce)
    sessions, owners, _, _ = commerce
    async def cancel():
        async with sessions() as session:
            return await change_order_status(session, actor_id=owners[0], order_id=created.id, status="CANCELLED")
    results = await asyncio.gather(cancel(), cancel())
    assert all(r.status == "CANCELLED" and r.stock_released for r in results)
    assert await inventory(commerce) == (2, 2, 1)
    with pytest.raises(OrderError):
        await buy(commerce)  # Retrying a cancelled action cannot reserve new stock.
    async with sessions() as session:
        with pytest.raises(OrderError):
            await change_order_status(session, actor_id=owners[0], order_id=created.id, status="CONFIRMED")


@pytest.mark.asyncio
async def test_checkout_and_cancellation_do_not_lose_stock_updates(commerce):
    created = await buy(commerce)
    sessions, owners, _, _ = commerce
    async def cancel():
        async with sessions() as session:
            return await change_order_status(session, actor_id=owners[0], order_id=created.id, status="CANCELLED")
    await asyncio.gather(cancel(), buy(commerce, "EVENT-NEXT"))
    assert await inventory(commerce) == (1, 1, 2)


@pytest.mark.asyncio
async def test_cancellation_never_guesses_legacy_or_changed_variants(commerce):
    sessions, owners, shops, product_id = commerce
    async with sessions() as session:
        with pytest.raises(OrderError):
            await change_order_status(session, actor_id=owners[0], order_id=shops[0][2], status="CANCELLED")
    created = await buy(commerce)
    async with sessions.begin() as session:
        product = (await session.execute(select(Product).where(Product.id == product_id, Product.seller_id == owners[0]))).scalar_one()
        product.variants = [{"size":"L","color":"Black","stock":1}]
    async with sessions() as session:
        with pytest.raises(OrderError):
            await change_order_status(session, actor_id=owners[0], order_id=created.id, status="CANCELLED")
    assert await inventory(commerce) == (1, 1, 1)


@pytest.mark.asyncio
async def test_foreign_accounts_and_unassigned_staff_cannot_cancel(commerce):
    created = await buy(commerce)
    sessions, owners, shops, _ = commerce
    async with sessions() as session:
        with pytest.raises(OrderError):
            await change_order_status(session, actor_id=owners[1], order_id=created.id, status="CANCELLED")
    staff_id = uuid.uuid4()
    async with sessions.begin() as session:
        session.add(Seller(id=staff_id, email=f"{staff_id}@example.invalid", hashed_password="unused", role="AGENT", is_active=True, shop_id=shops[0][0]))
    async with sessions() as session:
        cancelled = await change_order_status(session, actor_id=staff_id, order_id=created.id, status="CANCELLED")
        assert cancelled.status == "CANCELLED"
    assert await inventory(commerce) == (2, 2, 1)


@pytest.mark.asyncio
async def test_settlement_racing_cancellation_cannot_credit_and_restore(commerce):
    created = await buy(commerce, payment_method="KHQR")
    sessions, owners, shops, _ = commerce
    async def cancel():
        async with sessions() as session:
            return await change_order_status(session, actor_id=owners[0], order_id=created.id, status="CANCELLED")
    async def pay():
        async with sessions() as session:
            return await confirm_manual_payment(session, actor_id=owners[0], shop_id=shops[0][0], order_id=created.id,
                confirmation=ManualPaymentConfirmation(buyer_id=created.user_id, merchant_id=shops[0][3], amount=str(created.total_amount_usd), currency="USD", bank_name="Test bank", transaction_reference="BANK-RACE", funds_received=True))
    outcomes = await asyncio.gather(cancel(), pay(), return_exceptions=True)
    assert sum(isinstance(r, (OrderError, PaymentError)) for r in outcomes) == 1
    async with sessions() as session:
        order = (await session.execute(select(Order).where(Order.id == created.id, Order.shop_id == shops[0][0]))).scalar_one()
        customer = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0]))).scalar_one()
        stock, variant_stock, _ = await inventory(commerce)
        if order.status == "CANCELLED":
            assert stock == variant_stock == 2 and customer.lifetime_value_usd == 0
        else:
            assert order.status == "PAID" and stock == variant_stock == 1
            assert customer.lifetime_value_usd == float(created.total_amount_usd)


@pytest.mark.asyncio
async def test_additive_action_migration_preserves_existing_order(payment_database):
    sessions, _, _ = payment_database
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("order_action_revision", Path(__file__).resolve().parents[1] / "alembic/versions/20261109_0002_order_actions.py")
    revision = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(revision)
    from alembic.operations import Operations
    from alembic.migration import MigrationContext
    async with sessions() as session:
        connection = await session.connection()
        schema = connection.sync_connection.get_execution_options()["schema_translate_map"][None]
        # Only this fixture's disposable schema: simulate pre-revision order columns.
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        await connection.execute(text('ALTER TABLE orders DROP CONSTRAINT uq_orders_shop_action'))
        for column in ["action_key", "request_fingerprint", "stock_released"]:
            await connection.execute(text(f'ALTER TABLE orders DROP COLUMN {column}'))
        def upgrade(sync):
            with Operations.context(MigrationContext.configure(sync)):
                revision.upgrade()
        await connection.run_sync(upgrade)
        rows = (await connection.execute(text("SELECT id, action_key, stock_released FROM orders"))).all()
        assert len(rows) == 2 and all(row.action_key is None and row.stock_released is False for row in rows)


@pytest.mark.parametrize("write", [False, True])
@pytest.mark.asyncio
async def test_persona_checks_real_database_ownership_and_current_roles(payment_database, write):
    sessions, owners, shops = payment_database
    staff_id = uuid.uuid4()
    async with sessions.begin() as session:
        session.add(Seller(id=staff_id, email=f"{staff_id}@example.invalid", hashed_password="unused", role="AGENT", is_active=True, shop_id=shops[0][0]))
    async def call(actor, target):
        async with sessions() as session:
            if write:
                return await update_shop_persona(target, PersonaUpdateRequest(selling_signature_summary="Private shop persona"), session, str(actor), auth_payload={"ver":0})
            return await get_shop_persona(target, session, str(actor))
    for actor, target, code in [(owners[0], shops[1][0], 404), (staff_id, shops[0][0], 403), (staff_id, shops[1][0], 403)]:
        with pytest.raises(HTTPException) as error:
            await call(actor, target)
        assert error.value.status_code == code
    assert await call(owners[0], shops[0][0])
