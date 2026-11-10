"""Opt-in transaction tests for a disposable PostgreSQL/pgvector database only.

Set TOKOAI_TEST_POSTGRES_URL to an asyncpg URL for the local database
tokoai_payment_test. Each test creates and drops only its random test schema.
This checks current ORM/service behavior, not the still-incomplete migrations.
"""

import asyncio
import os
import uuid
from decimal import Decimal

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models import Base, Customer, Order, PaymentTransaction, Seller, Shop, User
from app.services.payments import ManualPaymentConfirmation, PaymentError, confirm_manual_payment


@pytest.fixture
async def payment_database():
    dsn = os.getenv("TOKOAI_TEST_POSTGRES_URL")
    if not dsn:
        pytest.skip("Requires an explicitly configured disposable PostgreSQL database")
    url = make_url(dsn)
    if (
        url.database != "tokoai_payment_test"
        or url.host not in {"127.0.0.1", "localhost"}
        or url.drivername != "postgresql+asyncpg"
    ):
        pytest.fail("Refusing to run payment integration tests against a non-test database")

    engine = create_async_engine(url)
    schema = "payment_test_" + uuid.uuid4().hex
    try:
        async with engine.begin() as connection:
            # This database must be explicitly named/disposable; never use app settings.
            await connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            await connection.execute(text(f'CREATE SCHEMA "{schema}"'))
        isolated = engine.execution_options(schema_translate_map={None: schema})
        async with isolated.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        sessions = async_sessionmaker(isolated, expire_on_commit=False)
        shops, owners = [], []
        async with sessions.begin() as session:
            for index in range(2):
                owner = Seller(
                    id=uuid.uuid4(), email=f"payment-{index}-{schema}@example.invalid",
                    hashed_password="unused-in-this-test", role="OWNER", is_active=True,
                )
                session.add(owner)
                await session.flush()
                shop = Shop(
                    id=uuid.uuid4(), owner_id=owner.id, name=f"Test shop {index}",
                    tiktok_page_id=f"{schema}-{index}", bakong_merchant_id=f"merchant-{index}",
                )
                session.add(shop)
                await session.flush()
                buyer = User(shop_id=shop.id, tiktok_open_id=f"buyer-{schema}-{index}")
                session.add(buyer)
                await session.flush()
                session.add(Customer(
                    shop_id=shop.id, platform_id=buyer.tiktok_open_id,
                    lifetime_value_usd=0, total_orders=1,
                ))
                order = Order(
                    shop_id=shop.id, user_id=buyer.id, items={"sku":"TEST","qty":1},
                    total_amount_usd=Decimal("100.00"), status="PENDING", payment_method="KHQR",
                )
                session.add(order)
                await session.flush()
                owners.append(owner.id)
                shops.append((shop.id, buyer.id, order.id, shop.bakong_merchant_id))
        yield sessions, owners, shops
    finally:
        # schema consists solely of a fixed prefix and a freshly generated UUID.
        if os.getenv("TOKOAI_KEEP_TEST_SCHEMAS") != "1":
            async with engine.begin() as connection:
                await connection.execute(text(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE'))
        await engine.dispose()


async def attempt(sessions, owner_id, shop, reference):
    shop_id, buyer_id, order_id, merchant_id = shop
    async with sessions() as session:
        return await confirm_manual_payment(
            session, actor_id=owner_id, shop_id=shop_id, order_id=order_id,
            confirmation=ManualPaymentConfirmation(
                buyer_id=buyer_id, merchant_id=merchant_id,
                amount="100.00", currency="USD", bank_name="Test bank",
                transaction_reference=reference, funds_received=True,
            ),
        )


@pytest.mark.asyncio
async def test_real_row_lock_serializes_identical_settlement(payment_database):
    sessions, owners, shops = payment_database
    results = await asyncio.gather(
        attempt(sessions, owners[0], shops[0], "BANK-SAME"),
        attempt(sessions, owners[0], shops[0], "BANK-SAME"),
    )
    assert sorted(r.idempotent for r in results) == [False, True]
    async with sessions() as session:
        assert (await session.execute(select(func.count(PaymentTransaction.id)))).scalar_one() == 1
        customer = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0]))).scalar_one()
        assert customer.lifetime_value_usd == 100 and customer.total_orders == 1


@pytest.mark.asyncio
async def test_real_row_lock_rejects_second_reference_for_same_order(payment_database):
    sessions, owners, shops = payment_database
    outcomes = await asyncio.gather(
        attempt(sessions, owners[0], shops[0], "BANK-ONE"),
        attempt(sessions, owners[0], shops[0], "BANK-TWO"),
        return_exceptions=True,
    )
    assert sum(isinstance(r, PaymentError) for r in outcomes) == 1
    assert not any(isinstance(r, Exception) and not isinstance(r, PaymentError) for r in outcomes)
    async with sessions() as session:
        assert (await session.execute(select(func.count(PaymentTransaction.id)))).scalar_one() == 1
        customer = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0]))).scalar_one()
        assert customer.lifetime_value_usd == 100


@pytest.mark.asyncio
async def test_real_unique_reference_rolls_back_losing_shop(payment_database):
    sessions, owners, shops = payment_database
    outcomes = await asyncio.gather(
        attempt(sessions, owners[0], shops[0], "BANK-GLOBAL"),
        attempt(sessions, owners[1], shops[1], "BANK-GLOBAL"),
        return_exceptions=True,
    )
    failures = [r for r in outcomes if isinstance(r, PaymentError)]
    assert len(failures) == 1 and failures[0].status_code == 409
    assert not any(isinstance(r, Exception) and not isinstance(r, PaymentError) for r in outcomes)
    async with sessions() as session:
        assert (await session.execute(select(func.count(PaymentTransaction.id)))).scalar_one() == 1
        customers = (await session.execute(select(Customer))).scalars().all()
        assert sorted(c.lifetime_value_usd for c in customers) == [0, 100]
        orders = (await session.execute(select(Order))).scalars().all()
        assert sorted(o.status for o in orders) == ["PAID", "PENDING"]


@pytest.mark.asyncio
async def test_stale_session_cannot_bypass_current_owner_suspension(payment_database):
    sessions, owners, shops = payment_database
    shop_id, buyer_id, order_id, merchant_id = shops[0]
    async with sessions() as stale_session:
        cached_owner = (await stale_session.execute(
            select(Seller).where(Seller.id == owners[0])
        )).scalar_one()
        await stale_session.commit()
        async with sessions.begin() as current_session:
            current_owner = (await current_session.execute(
                select(Seller).where(Seller.id == owners[0])
            )).scalar_one()
            current_owner.is_active = False
        assert cached_owner.is_active  # Old ORM identity must not be authoritative.
        with pytest.raises(PaymentError) as error:
            await confirm_manual_payment(
                stale_session, actor_id=owners[0], shop_id=shop_id, order_id=order_id,
                confirmation=ManualPaymentConfirmation(
                    buyer_id=buyer_id, merchant_id=merchant_id, amount="100.00",
                    currency="USD", bank_name="Test bank", transaction_reference="BANK-STALE",
                    funds_received=True,
                ),
            )
        assert error.value.status_code == 403
    async with sessions() as session:
        assert (await session.execute(select(func.count(PaymentTransaction.id)))).scalar_one() == 0
