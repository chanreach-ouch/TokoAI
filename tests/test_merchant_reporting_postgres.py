"""Real receipt, tenant and authorization evidence for merchant views."""
from datetime import datetime, timedelta, timezone
import uuid

import pytest
from sqlalchemy import select

import test_payments_postgres as payment_fixtures
import test_tenant_identity_postgres as tenant_fixtures
from test_tenant_identity_postgres import headers
from app.models import Customer, InboundTurn, Order, PaymentTransaction, Product, Seller, Shop
from app.services.merchant_reporting import business_intelligence, merchant_summary, payment_report

payment_database = payment_fixtures.payment_database
tenant_client = tenant_fixtures.tenant_client


async def summary(world, index=0, **options):
    sessions, _, shops = world
    async with sessions() as session:
        shop = (await session.execute(select(Shop).where(Shop.id == shops[index][0]))).scalar_one()
        return await merchant_summary(session, shop, **options)


@pytest.mark.asyncio
async def test_empty_receipts_and_inflated_legacy_crm_are_not_sales(payment_database, tenant_client):
    sessions, owners, shops = payment_database
    client, *_ = tenant_client
    async with sessions.begin() as session:
        customer = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0], Customer.platform_source == 'tiktok'))).scalar_one()
        customer.lifetime_value_usd, customer.total_orders = 999999, 1000
        customer.phone, customer.shipping_address = None, None
        order = (await session.execute(select(Order).where(Order.id == shops[0][2], Order.shop_id == shops[0][0]))).scalar_one()
        order.status = "PAID"
        session.add(PaymentTransaction(shop_id=shops[0][0], order_id=order.id, bank_ref_id="OCR-ONLY", amount_usd=100, status="VERIFIED"))
    report = await summary(payment_database)
    assert report["total_sales_usd"] == report["paid_orders"] == report["ai_assisted_receipts"] == 0
    assert len(report["daily_receipts"]) == 30 and not any(day["attested_usd"] for day in report["daily_receipts"])
    response = await client.get('/api/v1/seller/customers', headers=headers(owners[0]))
    assert response.status_code == 200
    customer = next(row for row in response.json() if row['platform'] == 'TikTok messaging')
    assert customer["ltv"] == 0 and customer["orders"] == 0
    assert customer["phone"] is None and customer["landmark"] is None and customer["carrier"] == "Unknown"
    async with sessions() as session:
        stored = (await session.execute(select(Customer).where(Customer.shop_id == shops[0][0], Customer.platform_source == 'tiktok'))).scalar_one()
        assert stored.lifetime_value_usd == 999999  # read-only reporting does not rewrite legacy history


@pytest.mark.asyncio
async def test_receipts_use_actual_receipt_date_and_never_another_shop(payment_database):
    sessions, owners, shops = payment_database
    await payment_fixtures.attempt(sessions, owners[0], shops[0], "REPORT-OWN")
    await payment_fixtures.attempt(sessions, owners[1], shops[1], "REPORT-FOREIGN")
    now = datetime(2026, 11, 10, 1, tzinfo=timezone.utc)
    async with sessions.begin() as session:
        order = (await session.execute(select(Order).where(Order.id == shops[0][2], Order.shop_id == shops[0][0]))).scalar_one()
        order.created_at = now - timedelta(days=80)
        payment = (await session.execute(select(PaymentTransaction).where(PaymentTransaction.shop_id == shops[0][0]))).scalar_one()
        payment.created_at = datetime(2026, 11, 9, 17, 30, tzinfo=timezone.utc)
    report = await summary(payment_database, now=now)
    assert report["total_sales_usd"] == 100 and report["owner_attested_bank_receipts"] == 1
    assert report["daily_receipts"][-1] == {"date": "2026-11-10", "attested_usd": 100, "ai_assisted_usd": 0, "unattributed_usd": 100}
    assert sum(day["attested_usd"] for day in report["daily_receipts"]) == 100
    async with sessions() as session:
        shop = (await session.execute(select(Shop).where(Shop.id == shops[0][0]))).scalar_one()
        ledger = await payment_report(session, shop, now=now)
        assert [r["reference"] for r in ledger["data"]] == ["REPORT-OWN"]
        assert not (await payment_report(session, shop, skip=1, now=now))["data"]


@pytest.mark.parametrize('case', ['matching', 'foreign_shop', 'foreign_channel', 'not_generated'])
@pytest.mark.asyncio
async def test_ai_attribution_requires_exact_generation_identity(payment_database, tenant_client, case):
    sessions, owners, shops = payment_database
    _, conversations, *_ = tenant_client
    await payment_fixtures.attempt(sessions, owners[0], shops[0], "REPORT-AI")
    turn_id = uuid.uuid4()
    index = 1 if case == 'foreign_shop' else 0
    async with sessions.begin() as session:
        session.add(InboundTurn(id=turn_id, shop_id=shops[index][0], buyer_id='shared-buyer',
            channel='messenger' if case == 'foreign_channel' else 'tiktok',
            conversation_id=None if case == 'foreign_channel' else conversations[index],
            status='review_required', generation_started=case != 'not_generated', trust_mode='AUTOPILOT'))
        order = (await session.execute(select(Order).where(Order.shop_id == shops[0][0], Order.id == shops[0][2]))).scalar_one()
        order.action_key = 'turn:' + turn_id.hex
    report = await summary(payment_database)
    assert report['ai_assisted_sales_usd'] == (100 if case == 'matching' else 0)
    assert report['ai_assisted_receipts'] == (1 if case == 'matching' else 0)


@pytest.mark.asyncio
async def test_profit_and_stock_forecast_do_not_guess_missing_history(payment_database):
    sessions, owners, shops = payment_database
    await payment_fixtures.attempt(sessions, owners[0], shops[0], "REPORT-COST")
    async with sessions.begin() as session:
        session.add(Product(seller_id=owners[0], name='No sales evidence', sku='DUPLICATE', price=20, stock=50, cost_price_usd=0))
        session.add(Product(seller_id=owners[1], name='Foreign product', sku='DUPLICATE', price=20, stock=1))
    async with sessions() as session:
        shop = (await session.execute(select(Shop).where(Shop.id == shops[0][0]))).scalar_one()
        report = await business_intelligence(session, shop)
    assert report['pnl_summary']['gross_revenue_usd'] == 100
    assert report['pnl_summary']['gross_profit_usd'] is report['pnl_summary']['total_cogs_usd'] is None
    assert len(report['products_forecast']) == 1
    product = report['products_forecast'][0]
    assert product['days_until_stockout'] is None and product['cost_price_usd'] is None
    assert product['units_sold_30d'] == 0
    assert report['drop_off_metrics']['bargain_exit'] is None


@pytest.mark.parametrize('path', ['/seller/analytics','/seller/analytics/payments','/seller/analytics/business-intelligence','/seller/integrations','/seller/settings'])
@pytest.mark.asyncio
async def test_reporting_denies_unauthorized_staff_and_suspended_shop(payment_database, tenant_client, path):
    sessions, owners, shops = payment_database
    client, _, staff, _ = tenant_client
    assert (await client.get('/api/v1'+path)).status_code == 401
    assert (await client.get('/api/v1'+path, headers=headers(staff, role='OWNER'))).status_code == 403
    async with sessions.begin() as session:
        shop = (await session.execute(select(Shop).where(Shop.id == shops[0][0]))).scalar_one()
        shop.is_active = False
    response = await client.get('/api/v1'+path, headers=headers(owners[0]))
    # Account-only settings remain readable while a shop is suspended; they
    # cannot activate a suspended account/shop or enable automation through it.
    assert response.status_code == (200 if path == '/seller/settings' else 403)


@pytest.mark.asyncio
async def test_saved_identifiers_never_claim_provider_verification(payment_database, tenant_client):
    sessions, owners, shops = payment_database
    client, *_ = tenant_client
    auth = headers(owners[0])
    response = await client.post('/api/v1/seller/integrations', headers=auth, json={'bakong_merchant_id':'ACTUAL-ID'})
    assert response.status_code == 200
    data = response.json()
    assert data['bakong']['configured'] and not data['bakong']['connection_verified']
    assert not data['tiktok']['delivery_enabled'] and not data['carrier']['booking_enabled']
    assert (await client.get('/api/v1/seller/integrations', headers=auth)).json()['bakong_merchant_id'] == 'ACTUAL-ID'
    assert (await client.post('/api/v1/seller/integrations', headers=auth, json={'tiktok_page_id':''})).status_code == 422
    async with sessions() as session:
        other = (await session.execute(select(Shop).where(Shop.id == shops[1][0]))).scalar_one()
        foreign_page = other.tiktok_page_id
    assert (await client.post('/api/v1/seller/integrations', headers=auth, json={'tiktok_page_id':foreign_page})).status_code == 409
    async with sessions.begin() as session:
        seller = Seller(email=f'{uuid.uuid4().hex}@example.invalid', hashed_password='unused', role='OWNER')
        session.add(seller)
        await session.flush()
        identity = seller.id
    empty = await client.get('/api/v1/seller/integrations', headers=headers(identity))
    assert empty.status_code == 200 and not empty.json()['shop_exists']
    assert (await client.post('/api/v1/seller/integrations', headers=headers(identity), json={'bakong_merchant_id':'SAVED?'})).status_code == 409
