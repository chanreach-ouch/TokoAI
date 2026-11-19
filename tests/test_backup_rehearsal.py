"""Actual pg_dump/restore of a migrated synthetic schema; all databases retained."""

from decimal import Decimal
import os
from pathlib import Path
import uuid

import asyncpg
import pytest
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker

import test_schema_reconciliation as migrations
from app.models import (
    Seller,
    Shop,
    User,
    Customer,
    Order,
    Conversation,
    InboundTurn,
    Message,
    OutboundMessage,
)
from app.ops.backup import backup, restore_disposable
from app.services.outbox import fingerprint
from app.services.payments import confirm_manual_payment, ManualPaymentConfirmation

migration_database = migrations.migration_database


@pytest.mark.asyncio
async def test_real_backup_restores_receipts_tenant_constraints_and_uncertain_delivery(
    migration_database,
):
    engine, schema = migration_database
    await migrations.migrate(engine, schema)
    sessions = async_sessionmaker(
        engine.execution_options(schema_translate_map={None: schema}),
        expire_on_commit=False,
    )
    async with sessions.begin() as session:
        owner = Seller(
            email=f"{uuid.uuid4().hex}@example.invalid",
            hashed_password="unused",
            ai_enabled=False,
        )
        session.add(owner)
        await session.flush()
        shop = Shop(
            owner_id=owner.id,
            name="Backup fixture",
            tiktok_page_id=uuid.uuid4().hex,
            bakong_merchant_id="fixture-merchant",
        )
        session.add(shop)
        await session.flush()
        customer = Customer(
            shop_id=shop.id, platform_id="backup-buyer", platform_source="tiktok"
        )
        session.add(customer)
        await session.flush()
        buyer = User(
            shop_id=shop.id,
            tiktok_open_id="backup-buyer",
            channel="tiktok",
            customer_id=customer.id,
        )
        session.add(buyer)
        await session.flush()
        order = Order(
            shop_id=shop.id,
            user_id=buyer.id,
            items={"sku": "FIXTURE", "qty": 1},
            total_amount_usd=Decimal("12.50"),
            payment_method="KHQR",
        )
        conv = Conversation(
            shop_id=shop.id,
            seller_id=owner.id,
            channel="tiktok",
            customer_platform_id="backup-buyer",
            is_human_takeover=True,
        )
        session.add_all([order, conv])
        await session.flush()
        turn = InboundTurn(
            shop_id=shop.id,
            channel="tiktok",
            buyer_id="backup-buyer",
            conversation_id=conv.id,
            status="review_required",
            generation_started=True,
            trust_mode="AUTOPILOT",
        )
        message = Message(
            conversation_id=conv.id,
            role="assistant",
            content="Fixture unsent output",
            delivery_status="failed",
        )
        session.add_all([turn, message])
        await session.flush()
        session.add(
            OutboundMessage(
                shop_id=shop.id,
                channel="tiktok",
                buyer_id="backup-buyer",
                conversation_id=conv.id,
                message_id=message.id,
                command_key="turn:" + turn.id.hex,
                request_hash=fingerprint(conv.id, message.content),
                source="ai",
                owner_version=0,
                conversation_version=0,
                trust_mode="AUTOPILOT",
                status="review_required",
                error_code="unverified_acknowledgment",
            )
        )
        identity, shop_id, buyer_id, order_id = owner.id, shop.id, buyer.id, order.id
    async with sessions() as session:
        await confirm_manual_payment(
            session,
            actor_id=identity,
            shop_id=shop_id,
            order_id=order_id,
            confirmation=ManualPaymentConfirmation(
                buyer_id=buyer_id,
                merchant_id="fixture-merchant",
                amount="12.50",
                currency="USD",
                bank_name="Fixture",
                transaction_reference="BACKUP-" + uuid.uuid4().hex,
                funds_received=True,
            ),
        )
    folder = Path(".venv") / ("backup-rehearsal-" + uuid.uuid4().hex)
    archive = folder / "fixture.pgdump"
    dsn = os.environ["TOKOAI_TEST_POSTGRES_URL"]
    await backup(dsn, archive, [schema])
    with pytest.raises(FileExistsError):
        await backup(dsn, archive, [schema])
    restored = await restore_disposable(dsn, archive)
    url = make_url(dsn).set(database=restored, drivername="postgresql")
    connection = await asyncpg.connect(url.render_as_string(hide_password=False))
    try:
        await connection.execute(f'SET search_path TO "{schema}",public')
        assert (
            await connection.fetchval("SELECT version_num FROM alembic_version")
            == migrations.HEAD
        )
        assert await connection.fetchval("SELECT count(*) FROM orders") == 1
        assert (
            await connection.fetchval(
                "SELECT count(*) FROM payment_transactions WHERE status='MANUALLY_CONFIRMED' AND amount_usd=12.50"
            )
            == 1
        )
        assert (
            await connection.fetchval(
                "SELECT count(*) FROM inbound_turns WHERE status='review_required' AND generation_started"
            )
            == 1
        )
        assert (
            await connection.fetchval(
                "SELECT count(*) FROM outbound_messages WHERE status='review_required'"
            )
            == 1
        )
        assert not await connection.fetchval("SELECT ai_enabled FROM sellers LIMIT 1")
        assert (
            await connection.fetchval(
                "SELECT count(*) FROM pg_indexes WHERE schemaname=$1 AND indexname='ix_products_embedding_hnsw'",
                schema,
            )
            == 1
        )
        with pytest.raises(asyncpg.UniqueViolationError):
            await connection.execute(
                "INSERT INTO shops(id,owner_id,name,tiktok_page_id,is_active,created_at) SELECT $1,owner_id,'duplicate',$2,true,now() FROM shops LIMIT 1",
                uuid.uuid4(),
                uuid.uuid4().hex,
            )
    finally:
        await connection.close()
    import json

    corrupt = archive.with_name("corrupt.pgdump")
    corrupt.write_bytes(b"corrupt fixture")
    manifest = json.loads(
        archive.with_suffix(".pgdump.json").read_text(encoding="utf-8")
    )
    manifest["file"] = corrupt.name
    corrupt.with_suffix(".pgdump.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="checksum"):
        await restore_disposable(dsn, corrupt)


@pytest.mark.asyncio
async def test_restore_refuses_real_or_non_loopback_database_before_io():
    for dsn in [
        "postgresql://fixture@localhost/tokoai",
        "postgresql://fixture@remote.invalid/tokoai_payment_test",
    ]:
        with pytest.raises(ValueError, match="dedicated loopback"):
            await restore_disposable(dsn, "missing.pgdump")
