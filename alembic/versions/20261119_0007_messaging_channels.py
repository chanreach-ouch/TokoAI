"""Add tenant-bound channel configuration, private media and provider receipts.

No legacy token, channel identity, message, money or business history is migrated.
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20261119_0007"
down_revision = "20261109_0006"
branch_labels = None
depends_on = None
UUID = postgresql.UUID(as_uuid=True)
TZ = sa.DateTime(timezone=True)


def upgrade():
    op.create_table("channel_connections",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("shop_id", UUID, sa.ForeignKey("shops.id"), nullable=False),
        sa.Column("provider", sa.String(16), nullable=False),
        sa.Column("external_account_id", sa.String(256), nullable=False),
        sa.Column("label", sa.String(100), nullable=False),
        sa.Column("webhook_mode", sa.String(16), nullable=False, server_default="merchant"),
        sa.Column("encrypted_credentials", sa.Text(), nullable=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="configured"),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("identity_confirmed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("inbound_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("expires_at", TZ), sa.Column("verified_at", TZ), sa.Column("disconnected_at", TZ),
        sa.Column("error_code", sa.String(64)), sa.Column("created_at", TZ, nullable=False),
        sa.UniqueConstraint("shop_id", "provider", name="uq_channel_shop_provider"),
        sa.UniqueConstraint("id", "shop_id", "provider", name="uq_channel_tenant_provider"),
        sa.CheckConstraint("provider IN ('tiktok','messenger','instagram','telegram')", name="ck_channel_provider"),
        sa.CheckConstraint("status IN ('configured','verified','error','disconnected')", name="ck_channel_status"),
        sa.CheckConstraint("NOT inbound_enabled OR (status = 'verified' AND identity_confirmed)", name="ck_channel_ingress_verified"),
        sa.CheckConstraint("version >= 1", name="ck_channel_version"),
        sa.CheckConstraint("webhook_mode IN ('merchant','platform')", name="ck_channel_webhook_mode"))
    op.create_index("ix_channel_connections_shop_id", "channel_connections", ["shop_id"])
    op.create_index("uq_channel_external_account", "channel_connections", ["provider", "external_account_id"],
        unique=True, postgresql_where=sa.text("identity_confirmed"))
    op.create_table("channel_audits",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("shop_id", UUID, sa.ForeignKey("shops.id"), nullable=False),
        sa.Column("connection_id", UUID, nullable=False), sa.Column("provider", sa.String(16), nullable=False),
        sa.Column("actor_id", UUID, sa.ForeignKey("sellers.id"), nullable=False),
        sa.Column("action", sa.String(32), nullable=False), sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("created_at", TZ, nullable=False),
        sa.ForeignKeyConstraint(["connection_id", "shop_id", "provider"],
            ["channel_connections.id", "channel_connections.shop_id", "channel_connections.provider"], name="fk_channel_audit_tenant"))
    op.create_index("ix_channel_audits_shop_id", "channel_audits", ["shop_id"])
    op.create_table("provider_receipts",
        sa.Column("id", UUID, primary_key=True), sa.Column("shop_id", UUID, sa.ForeignKey("shops.id"), nullable=False),
        sa.Column("connection_id", UUID, nullable=False), sa.Column("provider", sa.String(16), nullable=False),
        sa.Column("buyer_id", sa.String(256), nullable=False), sa.Column("event_key", sa.String(256), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False), sa.Column("provider_message_id", sa.String(256)),
        sa.Column("payload_hash", sa.String(64), nullable=False), sa.Column("text", sa.Text(), nullable=False),
        sa.Column("occurred_at", TZ, nullable=False), sa.Column("sequence", sa.BigInteger()), sa.Column("applied_at", TZ), sa.Column("last_checked_at", TZ), sa.Column("resolution", sa.String(32)),
        sa.Column("created_at", TZ, nullable=False),
        sa.UniqueConstraint("connection_id", "event_key", name="uq_provider_receipt_event"),
        sa.CheckConstraint("kind IN ('message','edited','deleted','delivery','read','handoff')", name="ck_receipt_kind"),
        sa.ForeignKeyConstraint(["connection_id", "shop_id", "provider"],
            ["channel_connections.id", "channel_connections.shop_id", "channel_connections.provider"], name="fk_receipt_connection_tenant"))
    op.create_index("ix_receipt_unapplied", "provider_receipts", ["shop_id", "connection_id", "applied_at"])
    op.create_unique_constraint("uq_event_tenant", "inbound_events", ["id", "shop_id", "channel"])
    op.add_column("inbound_events", sa.Column("provider_message_id", sa.String(256)))
    op.add_column("inbound_events", sa.Column("connection_id", UUID))
    op.add_column("inbound_events", sa.Column("connection_version", sa.Integer()))
    op.add_column("inbound_events", sa.Column("provider_occurred_at", TZ))
    op.add_column("inbound_events", sa.Column("provider_sequence", sa.BigInteger()))
    op.create_foreign_key("fk_inbound_connection_tenant", "inbound_events", "channel_connections",
        ["connection_id", "shop_id", "channel"], ["id", "shop_id", "provider"])
    op.create_table("message_attachments",
        sa.Column("id", UUID, primary_key=True), sa.Column("shop_id", UUID, sa.ForeignKey("shops.id"), nullable=False),
        sa.Column("connection_id", UUID, nullable=False), sa.Column("provider", sa.String(16), nullable=False),
        sa.Column("event_id", UUID, nullable=False), sa.Column("kind", sa.String(32), nullable=False),
        sa.Column("encrypted_source", sa.Text(), nullable=False),
        sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
        sa.Column("storage_id", UUID), sa.Column("content_type", sa.String(80)), sa.Column("size", sa.Integer()),
        sa.Column("error_code", sa.String(64)), sa.Column("created_at", TZ, nullable=False),
        sa.CheckConstraint("status IN ('pending','available','blocked')", name="ck_attachment_status"),
        sa.ForeignKeyConstraint(["connection_id", "shop_id", "provider"],
            ["channel_connections.id", "channel_connections.shop_id", "channel_connections.provider"], name="fk_attachment_connection_tenant"),
        sa.ForeignKeyConstraint(["event_id", "shop_id", "provider"],
            ["inbound_events.id", "inbound_events.shop_id", "inbound_events.channel"], name="fk_attachment_event_tenant"))
    op.create_index("ix_attachment_event", "message_attachments", ["shop_id", "event_id"])
    op.create_unique_constraint("uq_staff_shop_binding", "sellers", ["id", "shop_id"])
    for column in [sa.Column("connection_id", UUID), sa.Column("assigned_to", UUID),
            sa.Column("unread_count", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("read_through_at", TZ), sa.Column("read_through_id", UUID)]:
        op.add_column("conversations", column)
    op.create_foreign_key("fk_conversation_connection_tenant", "conversations", "channel_connections",
        ["connection_id", "shop_id", "channel"], ["id", "shop_id", "provider"])
    op.create_foreign_key("fk_conversation_staff_tenant", "conversations", "sellers", ["assigned_to", "shop_id"], ["id", "shop_id"])
    op.create_check_constraint("ck_conversation_connection_identity", "conversations", "connection_id IS NULL OR (shop_id IS NOT NULL AND channel IS NOT NULL)")
    op.create_check_constraint("ck_conversation_unread", "conversations", "unread_count >= 0")
    for table, column, name in [("conversations", "channel", "ck_conversation_channel"),
            ("users", "channel", "ck_user_channel"), ("customers", "platform_source", "ck_customer_channel")]:
        op.drop_constraint(name, table, type_="check")
        op.create_check_constraint(name, table, column + " IN ('tiktok','messenger','instagram','telegram')")
    op.add_column("messages", sa.Column("provider_edited_at", TZ))
    op.add_column("messages", sa.Column("provider_edit_sequence", sa.BigInteger()))
    op.add_column("messages", sa.Column("provider_deleted", sa.Boolean(), nullable=False, server_default=sa.false()))
    for column in [sa.Column("connection_id", UUID), sa.Column("connection_version", sa.Integer()),
            sa.Column("delivered_at", TZ), sa.Column("read_at", TZ)]:
        op.add_column("outbound_messages", column)
    op.create_foreign_key("fk_outbound_connection_tenant", "outbound_messages", "channel_connections",
        ["connection_id", "shop_id", "channel"], ["id", "shop_id", "provider"])
    op.alter_column("shops", "tiktok_page_id", existing_type=sa.String(), nullable=True)


def downgrade():
    raise RuntimeError("Channel credentials, audit/receipt history and tenant bindings require reviewed forward recovery; automatic downgrade is prohibited")
