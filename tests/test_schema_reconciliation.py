"""Real Alembic chain tests; only fresh schemas in the dedicated local test DB.

Schemas are retained for inspection in this batch; no schema is dropped.
"""
import os
import uuid
from decimal import Decimal

from alembic import command
from alembic.config import Config
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
import pytest
from sqlalchemy import inspect, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.exc import IntegrityError

from app.models import Base, Seller, Shop, Customer, User, Order, Conversation, Product, PaymentTransaction
import test_payments_postgres as payment_fixtures

payment_database = payment_fixtures.payment_database

HEAD = '20261214_0008'


async def pre_channel_fixture(connection):
    """Model an old release only inside this newly created, empty fixture schema."""
    schema = connection.sync_connection.get_execution_options()['schema_translate_map'][None]
    assert schema.startswith('payment_test_') and len(schema) == len('payment_test_') + 32
    for table in (
        'account_tokens',
        'subscription_invoices',
        'channel_connections',
        'channel_audits',
        'provider_receipts',
        'message_attachments',
    ):
        assert await connection.scalar(text(f'SELECT count(*) FROM {table}')) == 0
    await connection.execute(text('DROP TABLE subscription_invoices, account_tokens'))
    for table, columns in {
        'sellers': ('subscription_expires_at', 'stripe_customer_id', 'email_verified', 'email_verified_at'),
        'conversations': ('connection_id', 'assigned_to', 'unread_count', 'read_through_at', 'read_through_id'),
        'inbound_events': ('provider_message_id', 'connection_id', 'connection_version', 'provider_occurred_at', 'provider_sequence'),
        'outbound_messages': ('connection_id', 'connection_version', 'delivered_at', 'read_at'),
        'messages': ('provider_edited_at', 'provider_edit_sequence', 'provider_deleted'),
    }.items():
        for column in columns:
            await connection.execute(text(f'ALTER TABLE {table} DROP COLUMN {column}'))
    await connection.execute(text('DROP TABLE message_attachments, provider_receipts, channel_audits, channel_connections'))
    await connection.execute(text('ALTER TABLE sellers DROP CONSTRAINT uq_staff_shop_binding'))
    await connection.execute(text('ALTER TABLE inbound_events DROP CONSTRAINT uq_event_tenant'))


def upgrade_on(sync, revision='head'):
    cfg = Config('alembic.ini')
    cfg.attributes['connection'] = sync
    command.upgrade(cfg, revision)


@pytest.fixture
async def migration_database():
    dsn = os.getenv('TOKOAI_TEST_POSTGRES_URL')
    if not dsn:
        pytest.skip('Requires explicitly configured disposable local PostgreSQL/pgvector')
    url = make_url(dsn)
    if url.database != 'tokoai_payment_test' or url.host not in {'localhost', '127.0.0.1'} or url.drivername != 'postgresql+asyncpg':
        pytest.fail('Refusing migration tests outside disposable localhost tokoai_payment_test')
    engine = create_async_engine(url, connect_args={'server_settings': {'application_name': 'tokoai-migration-tests'}})
    schema = 'migration_test_' + uuid.uuid4().hex
    async with engine.begin() as connection:
        await connection.execute(text('CREATE EXTENSION IF NOT EXISTS vector'))
        await connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    try:
        yield engine, schema
    finally:
        # Retain only our generated test schema. Never drop schemas in this batch.
        await engine.dispose()


async def migrate(engine, schema, revision='head'):
    async with engine.begin() as connection:
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        await connection.run_sync(lambda sync: upgrade_on(sync, revision))


def schema_diffs(sync):
    # Retained source fields are deliberate extras, never automatic drop targets.
    retained = {'bakong_account_id', 'carrier', 'notes', 'legacy_total_amount_usd',
                'legacy_delivery_fee_usd', 'legacy_items_json', 'legacy_created_at_tz'}
    def include(obj, name, kind, reflected, compare_to):
        return not (kind == 'column' and reflected and compare_to is None and
                    (name in retained or (obj.table.name == 'customers' and name == 'updated_at')))
    ctx = MigrationContext.configure(sync, opts={'compare_type': True, 'include_object': include})
    return compare_metadata(ctx, Base.metadata)


@pytest.mark.asyncio
async def test_fresh_alembic_install_matches_all_models_and_indexes(migration_database):
    engine, schema = migration_database
    await migrate(engine, schema)
    async with engine.begin() as connection:
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        assert (await connection.execute(text('SELECT version_num FROM alembic_version'))).scalar_one() == HEAD
        diffs = await connection.run_sync(schema_diffs)
        assert diffs == []
        tables = await connection.run_sync(lambda sync: set(inspect(sync).get_table_names()))
        assert set(Base.metadata.tables) <= tables
        indexes = (await connection.execute(text("SELECT indexdef FROM pg_indexes WHERE schemaname = :schema AND indexname = 'ix_products_embedding_hnsw'"), {'schema': schema})).scalars().all()
        assert len(indexes) == 1 and 'hnsw' in indexes[0] and 'vector_cosine_ops' in indexes[0]
    # A second upgrade is a no-op, not duplicate DDL/backfill.
    await migrate(engine, schema)


@pytest.mark.asyncio
async def test_0005_fulfillment_upgrade_preserves_unverified_legacy_shipping(payment_database):
    sessions, _, shops = payment_database
    async with sessions() as session:
        connection = await session.connection()
        schema = connection.sync_connection.get_execution_options()['schema_translate_map'][None]
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        # These newly created fixture tables contain no shipment/collection data.
        await pre_channel_fixture(connection)
        await connection.execute(text('DROP TABLE cod_collections, fulfillment_actions, shipments'))
        await connection.execute(text('ALTER TABLE orders DROP COLUMN order_state'))
        await connection.execute(text("UPDATE orders SET status='SHIPPED', tracking_number='OLD-UNVERIFIED', waybill_url='https://example.invalid/old', logistics_provider='Old text' WHERE shop_id=:s"), {'s':shops[0][0]})
        def upgrade(sync):
            cfg = Config('alembic.ini')
            cfg.attributes['connection'] = sync
            command.stamp(cfg, '20261109_0005')
            command.upgrade(cfg, 'head')
        await connection.run_sync(upgrade)
        row = (await connection.execute(text('SELECT status,order_state,tracking_number,waybill_url FROM orders WHERE shop_id=:s'), {'s':shops[0][0]})).one()
        assert tuple(row) == ('SHIPPED','LEGACY_UNKNOWN','OLD-UNVERIFIED','https://example.invalid/old')
        assert (await connection.execute(text('SELECT count(*) FROM cod_collections'))).scalar_one() == 0
        assert (await connection.execute(text('SELECT count(*) FROM shipments'))).scalar_one() == 0
        assert await connection.run_sync(schema_diffs) == []


@pytest.mark.asyncio
async def test_outbox_upgrade_preserves_legacy_message_without_claiming_acceptance(migration_database):
    engine, schema = migration_database
    await migrate(engine, schema, '20261109_0004')
    owner, shop, conversation, message = (uuid.uuid4() for _ in range(4))
    sessions = async_sessionmaker(engine.execution_options(schema_translate_map={None: schema}), expire_on_commit=False)
    async with sessions.begin() as session:
        # Seed the frozen 0004 contract; current ORM fields do not exist yet.
        await session.execute(text(f'INSERT INTO "{schema}".sellers (id,email,hashed_password,role,created_at) VALUES (:o,\'outbox-legacy@example.invalid\',\'unused\',\'OWNER\',now())'), {'o':owner})
        await session.execute(text(f'INSERT INTO "{schema}".shops (id,owner_id,name,tiktok_page_id,created_at) VALUES (:s,:o,\'Retained shop\',\'retained-page\',now())'), {'s':shop,'o':owner})
        await session.execute(text(f'INSERT INTO "{schema}".conversations (id,seller_id,shop_id,channel,customer_platform_id,created_at,updated_at) VALUES (:c,:o,:s,\'tiktok\',\'buyer\',now(),now())'), {'c':conversation,'o':owner,'s':shop})
        await session.execute(text(f'INSERT INTO "{schema}".messages (id,conversation_id,role,content,delivery_status,created_at) VALUES (:m,:c,\'ai\',\'Retain historical text\',\'submitted\',now())'), {'m':message,'c':conversation})
    await migrate(engine, schema)
    async with engine.begin() as connection:
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        retained = (await connection.execute(text('SELECT content,delivery_status FROM messages WHERE id=:m'), {'m':message})).one()
        assert retained.content == 'Retain historical text' and retained.delivery_status == 'submitted'
        assert (await connection.execute(text('SELECT count(*) FROM outbound_messages WHERE shop_id=:s'), {'s':shop})).scalar_one() == 0
        assert await connection.run_sync(schema_diffs) == []


async def seed_initial(engine, schema, *, money='10.25', orphan=False, second_shop=False):
    owner, shop, customer = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    async with engine.begin() as connection:
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        await connection.execute(text("INSERT INTO shops (id,owner_id,name,tiktok_page_id,created_at,bakong_account_id) VALUES (:s,:o,'Legacy shop','legacy-page',now(),'unreviewed-account')"), {'s': shop, 'o': owner})
        await connection.execute(text("INSERT INTO sellers (id,email,hashed_password,created_at) VALUES (:o,'legacy@example.invalid','unused',now())"), {'o': owner})
        await connection.execute(text("INSERT INTO users (id,tiktok_open_id,created_at) VALUES (1,'buyer',now())"))
        await connection.execute(text("INSERT INTO customers (id,shop_id,platform_id,created_at,notes) VALUES (:c,:s,'buyer',now(),'retain original CRM notes')"), {'c': customer, 's': shop})
        if not orphan:
            await connection.execute(text("INSERT INTO orders (id,shop_id,user_id,items,total_amount_usd,created_at) VALUES (1,:s,1,CAST(:items AS json),:m,now())"), {'s': shop, 'm': float(money), 'items': '{"sku":"OLD","qty":1}'})
        if second_shop:
            second_owner, second = uuid.uuid4(), uuid.uuid4()
            await connection.execute(text("INSERT INTO sellers (id,email,hashed_password,created_at) VALUES (:o,'second@example.invalid','unused',now())"), {'o': second_owner})
            await connection.execute(text("INSERT INTO shops (id,owner_id,name,tiktok_page_id,created_at) VALUES (:s,:o,'Other','other-page',now())"), {'s': second, 'o': second_owner})
            await connection.execute(text("INSERT INTO orders (id,shop_id,user_id,items,total_amount_usd,created_at) VALUES (2,:s,1,'{}',10,now())"), {'s': second})
        await connection.execute(text("INSERT INTO products (id,seller_id,name,sku,price,created_at) VALUES (:p,:o,'Original product','SHARED',10, TIMESTAMPTZ '2026-10-22 12:00:00+07')"), {'p': uuid.uuid4(), 'o': owner})
    return owner, shop, customer


@pytest.mark.asyncio
async def test_initial_upgrade_preserves_history_and_unknown_identities(migration_database):
    engine, schema = migration_database
    await migrate(engine, schema, '20261022_0001')
    owner, shop, customer = await seed_initial(engine, schema)
    await migrate(engine, schema)
    async with engine.begin() as connection:
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        row = (await connection.execute(text('SELECT shop_id,channel,customer_id FROM users WHERE id=1'))).one()
        assert row.shop_id == shop and row.channel is None and row.customer_id is None
        order = (await connection.execute(text('SELECT user_id,total_amount_usd,legacy_total_amount_usd,legacy_items_json,stock_released,action_key FROM orders WHERE id=1'))).one()
        assert order.user_id == 1 and order.total_amount_usd == Decimal('10.25') and order.legacy_total_amount_usd == 10.25
        assert order.action_key is None and not order.stock_released
        assert order.legacy_items_json == {'sku': 'OLD', 'qty': 1}
        assert (await connection.execute(text('SELECT notes FROM customers WHERE id=:c'), {'c': customer})).scalar_one() == 'retain original CRM notes'
        merchant = (await connection.execute(text('SELECT bakong_account_id,bakong_merchant_id FROM shops WHERE id=:s'), {'s': shop})).one()
        assert merchant.bakong_account_id == 'unreviewed-account' and merchant.bakong_merchant_id is None
        product = (await connection.execute(text('SELECT created_at,legacy_created_at_tz FROM products'))).one()
        assert product.created_at.hour == 5 and product.legacy_created_at_tz.hour == 5
        assert await connection.run_sync(schema_diffs) == []
    from app.api.v1.customers import get_customers
    sessions = async_sessionmaker(engine.execution_options(schema_translate_map={None: schema}), expire_on_commit=False)
    async with sessions() as session:
        records = await get_customers(q=None, seller_id=str(owner), db=session)
        assert len(records) == 1 and records[0]['lastActive'] == 'unknown'


@pytest.mark.parametrize('case', ['money', 'orphan', 'multi_shop', 'uuid_order', 'duplicate_owner', 'duplicate_customer'])
@pytest.mark.asyncio
async def test_incompatible_legacy_data_aborts_without_discard_or_version_advance(migration_database, case):
    engine, schema = migration_database
    await migrate(engine, schema, '20261022_0001')
    await seed_initial(engine, schema, money='10.251' if case == 'money' else '10.25', orphan=case == 'orphan', second_shop=case == 'multi_shop')
    if case == 'uuid_order':
        async with engine.begin() as connection:
            await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
            # Explicitly unsupported historical Customer UUID order reference.
            await connection.execute(text('ALTER TABLE orders DROP CONSTRAINT orders_user_id_fkey'))
            await connection.execute(text('ALTER TABLE orders ALTER COLUMN user_id TYPE uuid USING gen_random_uuid()'))
    elif case in {'duplicate_owner', 'duplicate_customer'}:
        async with engine.begin() as connection:
            await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
            if case == 'duplicate_owner':
                await connection.execute(text("INSERT INTO shops (id,owner_id,name,tiktok_page_id,created_at) SELECT gen_random_uuid(),owner_id,'Duplicate','duplicate-page',now() FROM shops"))
            else:
                await connection.execute(text("INSERT INTO customers (id,shop_id,platform_source,platform_id,created_at) SELECT gen_random_uuid(),shop_id,platform_source,platform_id,now() FROM customers"))
    with pytest.raises(RuntimeError, match='A07 preflight'):
        await migrate(engine, schema)
    async with engine.begin() as connection:
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        assert (await connection.execute(text('SELECT version_num FROM alembic_version'))).scalar_one() == '20261022_0001'
        assert (await connection.execute(text('SELECT count(*) FROM users'))).scalar_one() == 1
        assert (await connection.execute(text('SELECT count(*) FROM products'))).scalar_one() == 1
        assert 'customer_id' not in await connection.run_sync(lambda sync: {c['name'] for c in inspect(sync).get_columns('users')})


@pytest.mark.asyncio
async def test_database_rejects_cross_shop_order_payment_and_crm_links(payment_database):
    sessions, owners, shops = payment_database
    async with sessions() as session:
        customer = (await session.execute(select(Customer).where(Customer.shop_id == shops[1][0]))).scalar_one()
        foreign_customer = customer.id
    invalid = [
        Order(shop_id=shops[0][0], user_id=shops[1][1], items={}, total_amount_usd=10),
        PaymentTransaction(shop_id=shops[0][0], order_id=shops[1][2], bank_ref_id='CROSS', amount_usd=10),
        User(shop_id=shops[0][0], channel='tiktok', tiktok_open_id='other', customer_id=foreign_customer),
        Conversation(shop_id=shops[0][0], seller_id=owners[1], channel='tiktok', customer_platform_id='cross'),
    ]
    for row in invalid:
        with pytest.raises(IntegrityError):
            async with sessions.begin() as session:
                session.add(row)


@pytest.mark.asyncio
async def test_already_applied_0003_model_schema_upgrades_and_binds_only_known_identity(payment_database):
    sessions, owners, shops = payment_database
    async with sessions.begin() as session:
        connection = await session.connection()
        schema = connection.sync_connection.get_execution_options()['schema_translate_map'][None]
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        # Only these newly generated, empty fixture tables are removed to model
        # the pre-messaging release. No schema or application history is dropped.
        await pre_channel_fixture(connection)
        await connection.execute(text('DROP TABLE delivery_attempts, inbound_events, outbound_messages, inbound_turns, cod_collections, fulfillment_actions, shipments'))
        await connection.execute(text('ALTER TABLE orders DROP COLUMN order_state'))
        await connection.execute(text('ALTER TABLE conversations DROP CONSTRAINT uq_conversation_delivery_identity'))
        await connection.execute(text('ALTER TABLE messages DROP CONSTRAINT uq_message_conversation'))
        # Build the exact pre-0004 ORM shape in this generated test schema. This
        # is not an adoption/stamp recipe for an unknown application database.
        for table, name in [
            ('payment_transactions', 'fk_payment_order_tenant'), ('orders', 'fk_order_buyer_tenant'),
            ('conversations', 'fk_conversation_owner_tenant'), ('conversations', 'fk_conversation_product_owner'),
            ('users', 'fk_user_customer_identity'), ('users', 'ck_user_link_channel'), ('users', 'ck_user_channel'),
            ('customers', 'ck_customer_channel'), ('conversations', 'ck_conversation_channel'),
            ('users', 'uq_user_tenant_binding'), ('orders', 'uq_order_tenant_binding'),
            ('shops', 'uq_shop_owner_binding'), ('products', 'uq_product_owner_binding'),
            ('customers', 'uq_customer_binding'),
        ]:
            await connection.execute(text(f'ALTER TABLE {table} DROP CONSTRAINT {name}'))
        await connection.execute(text('ALTER TABLE users DROP COLUMN customer_id'))
        for name in ['ix_products_seller_sku', 'ix_products_embedding_hnsw', 'ix_users_shop_id', 'ix_orders_user_shop']:
            await connection.execute(text(f'DROP INDEX {name}'))
        def stamp_0003(sync):
            cfg = Config('alembic.ini')
            cfg.attributes['connection'] = sync
            command.stamp(cfg, '20261109_0003')
        await connection.run_sync(stamp_0003)
        await connection.run_sync(upgrade_on)
        users = (await connection.execute(text('SELECT u.id,u.shop_id,u.customer_id,c.id AS expected FROM users u JOIN customers c ON c.shop_id=u.shop_id AND c.platform_source=u.channel AND c.platform_id=u.tiktok_open_id'))).all()
        assert len(users) == 2 and all(row.customer_id == row.expected for row in users)
        assert await connection.run_sync(schema_diffs) == []
        assert (await connection.execute(text('SELECT count(*) FROM orders'))).scalar_one() == 2


@pytest.mark.asyncio
async def test_migrated_database_supports_checkout_settlement_and_cancellation(migration_database):
    from app.services.orders import create_order, change_order_status
    from app.services.payments import confirm_manual_payment, ManualPaymentConfirmation
    from test_orders import checkout
    engine, schema = migration_database
    await migrate(engine, schema)
    sessions = async_sessionmaker(engine.execution_options(schema_translate_map={None: schema}), expire_on_commit=False)
    owner_id, shop_id, customer_id = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    async with sessions.begin() as session:
        session.add(Seller(id=owner_id, email='migration-commerce@example.invalid', hashed_password='unused', ai_trust_mode='AUTOPILOT'))
        await session.flush()
        session.add(Shop(id=shop_id, owner_id=owner_id, name='Migration shop', tiktok_page_id='migration-page', bakong_merchant_id='migration-merchant'))
        await session.flush()
        session.add(Customer(id=customer_id, shop_id=shop_id, platform_id='buyer', platform_source='tiktok'))
        session.add(Conversation(shop_id=shop_id, seller_id=owner_id, channel='tiktok', customer_platform_id='buyer'))
        session.add(Product(seller_id=owner_id, sku='TEE-A', name='Tee', stock=3, price=10, variants=[{'size':'M','color':'Black','stock':3}]))
    async with sessions() as session:
        first = await create_order(session, shop_id=shop_id, buyer_platform_id='buyer', action_key='MIGRATED-A', request=checkout(payment_method='KHQR'))
    async with sessions() as session:
        await confirm_manual_payment(session, actor_id=owner_id, shop_id=shop_id, order_id=first.id,
            confirmation=ManualPaymentConfirmation(buyer_id=first.user_id, merchant_id='migration-merchant', amount=str(first.total_amount_usd), currency='USD', bank_name='Test bank', transaction_reference='MIGRATED-REF', funds_received=True))
    async with sessions() as session:
        second = await create_order(session, shop_id=shop_id, buyer_platform_id='buyer', action_key='MIGRATED-B', request=checkout())
    async with sessions() as session:
        await change_order_status(session, actor_id=owner_id, order_id=second.id, status='CANCELLED')
    async with sessions() as session:
        user = (await session.execute(select(User).where(User.shop_id == shop_id))).scalar_one()
        product = (await session.execute(select(Product).where(Product.seller_id == owner_id))).scalar_one()
        assert user.customer_id == customer_id and product.stock == product.variants[0]['stock'] == 2
        customer = (await session.execute(select(Customer).where(Customer.id == customer_id, Customer.shop_id == shop_id))).scalar_one()
        assert customer.lifetime_value_usd == float(first.total_amount_usd)
