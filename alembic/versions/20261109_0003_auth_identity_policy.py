"""Account revocation, automation epochs and channel-qualified tenant identities.

Legacy conversation/buyer channel attribution is deliberately left NULL. Review
provider evidence before assigning it. Duplicate identities/owners abort this
transaction; never delete/merge customer history to make a migration pass.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261109_0003"
down_revision = "20261109_0002"
branch_labels = None
depends_on = None


def upgrade():
    for table, keys, present in [
        ("shops", "owner_id", "owner_id IS NOT NULL"),
        ("customers", "shop_id, platform_source, platform_id", "true"),
    ]:
        duplicates = op.get_bind().execute(sa.text(
            f"SELECT count(*) FROM (SELECT 1 FROM {table} WHERE {present} GROUP BY {keys} HAVING count(*) > 1) duplicates"
        )).scalar_one()
        if duplicates:
            raise RuntimeError(f"A07 preflight: duplicate {table} identities: {duplicates} groups; explicit review required, no rows merged")
    # Additive compatibility prerequisite for the actual 0001 schema. Already
    # applied 0003 databases have this column; 0004 performs full reconciliation.
    # Never infer tenant/channel here just to make the identity constraint pass.
    if "shop_id" not in {c["name"] for c in sa.inspect(op.get_bind()).get_columns("users")}:
        op.add_column("users", sa.Column("shop_id", sa.UUID(), sa.ForeignKey("shops.id"), nullable=True))
    op.add_column("shops", sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("sellers", sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("sellers", sa.Column("ai_enabled", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("sellers", sa.Column("automation_version", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("conversations", sa.Column("shop_id", sa.UUID(), sa.ForeignKey("shops.id"), nullable=True))
    op.create_index("ix_conversations_shop_id", "conversations", ["shop_id"])
    op.add_column("conversations", sa.Column("channel", sa.String(), nullable=True))
    op.add_column("conversations", sa.Column("policy_version", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("messages", sa.Column("is_draft", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("messages", sa.Column("delivery_status", sa.String(), nullable=False, server_default="legacy_unknown"))
    op.add_column("users", sa.Column("channel", sa.String(), nullable=True))
    inspector = sa.inspect(op.get_bind())
    # ORM v1 used a unique index; deployments may instead have a constraint.
    for constraint in inspector.get_unique_constraints("users"):
        if constraint["column_names"] == ["tiktok_open_id"]:
            op.drop_constraint(constraint["name"], "users", type_="unique")
    for index in inspector.get_indexes("users"):
        if index["unique"] and index["column_names"] == ["tiktok_open_id"] and not index.get("duplicates_constraint"):
            op.drop_index(index["name"], table_name="users")
            op.create_index(index["name"], "users", ["tiktok_open_id"], unique=False)
    op.create_unique_constraint("uq_buyer_identity", "users", ["shop_id", "channel", "tiktok_open_id"])
    op.create_unique_constraint("uq_customer_identity", "customers", ["shop_id", "platform_source", "platform_id"])
    op.create_unique_constraint("uq_conversation_identity", "conversations", ["shop_id", "channel", "customer_platform_id"])
    op.create_unique_constraint("uq_shops_owner_id", "shops", ["owner_id"])


def downgrade():
    raise RuntimeError("Do not remove session revocation or identity history; restore a reviewed backup")
