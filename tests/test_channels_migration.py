"""Fresh and incremental real PostgreSQL migrations, preserving legacy data."""
import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from test_schema_reconciliation import migrate, schema_diffs
import test_schema_reconciliation as schema_fixtures

migration_database = schema_fixtures.migration_database


@pytest.mark.asyncio
@pytest.mark.parametrize("baseline", ["base", "20261109_0006"])
async def test_channel_head_matches_models_and_keeps_legacy_channel_identity(migration_database, baseline):
    engine, schema = migration_database
    if baseline != "base":
        await migrate(engine, schema, baseline)
        owner, shop = uuid.uuid4(), uuid.uuid4()
        async with engine.begin() as c:
            await c.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
            await c.execute(text("INSERT INTO sellers(id,email,hashed_password,role,created_at) VALUES(:id,:email,'synthetic','OWNER',now())"),
                {"id": owner, "email": str(owner)+'@example.invalid'})
            await c.execute(text("INSERT INTO shops(id,owner_id,name,tiktok_page_id,created_at) VALUES(:id,:owner,'Legacy fixture','legacy-page',now())"), {"id": shop, "owner": owner})
    await migrate(engine, schema)
    async with engine.begin() as c:
        await c.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        assert await c.scalar(text('SELECT version_num FROM alembic_version')) == '20261119_0007'
        assert await c.scalar(text("SELECT count(*) FROM information_schema.tables WHERE table_schema=:schema AND table_name<>'alembic_version'"), {"schema": schema}) == 22
        assert await c.run_sync(schema_diffs) == []
        if baseline != "base":
            assert await c.scalar(text('SELECT tiktok_page_id FROM shops WHERE id=:id'), {"id": shop}) == 'legacy-page'
            assert await c.scalar(text('SELECT count(*) FROM channel_connections')) == 0


@pytest.mark.asyncio
async def test_unverified_configuration_cannot_reserve_foreign_provider_identity(migration_database):
    engine, schema = migration_database
    await migrate(engine, schema)
    async with engine.begin() as c:
        await c.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        ids = []
        for _ in range(2):
            owner, shop, connection = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
            await c.execute(text("INSERT INTO sellers(id,email,hashed_password,role,created_at) VALUES(:id,:email,'synthetic','OWNER',now())"), {"id": owner, "email": str(owner)+'@example.invalid'})
            await c.execute(text("INSERT INTO shops(id,owner_id,name,created_at) VALUES(:id,:owner,'Non-TikTok fixture',now())"), {"id": shop, "owner": owner})
            await c.execute(text("INSERT INTO channel_connections(id,shop_id,provider,external_account_id,label,created_at) VALUES(:id,:shop,'telegram','10001','Fixture',now())"), {"id": connection, "shop": shop})
            ids.append(connection)
        await c.execute(text("UPDATE channel_connections SET identity_confirmed=true,status='verified' WHERE id=:id"), {"id": ids[0]})
        # A second confirmed binding must fail even if application checks race.
        with pytest.raises(IntegrityError):
            async with c.begin_nested():
                await c.execute(text("UPDATE channel_connections SET identity_confirmed=true,status='verified' WHERE id=:id"), {"id": ids[1]})
