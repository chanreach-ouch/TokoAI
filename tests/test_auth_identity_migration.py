import importlib.util

import pytest
from sqlalchemy import text
from alembic.operations import Operations
from alembic.migration import MigrationContext

import test_payments_postgres as payment_fixtures
from test_schema_reconciliation import pre_channel_fixture

payment_database = payment_fixtures.payment_database


@pytest.mark.parametrize('old_unique', ['index', 'constraint'])
@pytest.mark.asyncio
async def test_auth_identity_migration_preserves_rows_and_quarantines_unknown_channel(payment_database, old_unique):
    sessions, owners, shops = payment_database
    spec = importlib.util.spec_from_file_location('auth_revision', 'alembic/versions/20261109_0003_auth_identity_policy.py')
    revision = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(revision)
    async with sessions() as session:
        connection = await session.connection()
        schema = connection.sync_connection.get_execution_options()['schema_translate_map'][None]
        await connection.execute(text(f'SET LOCAL search_path TO "{schema}", public'))
        # Freeze this new empty fixture at the pre-channel contract before
        # exercising the older identity revision. Retain actual legacy rows.
        await pre_channel_fixture(connection)
        await connection.execute(text("DROP TABLE delivery_attempts, inbound_events, outbound_messages, inbound_turns, cod_collections, fulfillment_actions, shipments"))
        # Remove only fields from this revision, inside the disposable fixture.
        for table, constraint in [('users', 'uq_buyer_identity'), ('customers', 'uq_customer_identity'),
                                  ('conversations', 'uq_conversation_identity')]:
            await connection.execute(text(f'ALTER TABLE {table} DROP CONSTRAINT {constraint}'))
        def owner_constraint(sync):
            import sqlalchemy as sa
            return next(c['name'] for c in sa.inspect(sync).get_unique_constraints('shops') if c['column_names'] == ['owner_id'])
        name = await connection.run_sync(owner_constraint)
        await connection.execute(text(f'ALTER TABLE shops DROP CONSTRAINT "{name}"'))
        for table, columns in [('sellers', ['token_version', 'ai_enabled', 'automation_version']),
            ('shops', ['is_active']),
            ('conversations', ['shop_id', 'channel', 'policy_version']), ('messages', ['is_draft', 'delivery_status']), ('users', ['channel'])]:
            for column in columns:
                await connection.execute(text(f'ALTER TABLE {table} DROP COLUMN {column}'))
        await connection.execute(text('DROP INDEX ix_users_tiktok_open_id'))
        if old_unique == 'index':
            await connection.execute(text('CREATE UNIQUE INDEX ix_users_tiktok_open_id ON users (tiktok_open_id)'))
        else:
            await connection.execute(text('ALTER TABLE users ADD CONSTRAINT old_user_open_id UNIQUE (tiktok_open_id)'))
        def upgrade(sync):
            with Operations.context(MigrationContext.configure(sync)):
                revision.upgrade()
        await connection.run_sync(upgrade)
        sellers = (await connection.execute(text('SELECT id, token_version, ai_enabled FROM sellers'))).all()
        users = (await connection.execute(text('SELECT id, channel FROM users'))).all()
        assert {s.id for s in sellers} == set(owners)
        assert all(s.token_version == 0 and s.ai_enabled for s in sellers)
        assert {u.id for u in users} == {shop[1] for shop in shops} and all(u.channel is None for u in users)
        assert (await connection.execute(text('SELECT count(*) FROM orders'))).scalar_one() == 2
