"""Add nullable idempotency keys and reservation release state without rewriting orders.

Revision ID: 20261109_0002
Revises: 20261022_0001

This does not reconcile pre-existing v2 schema drift. No legacy reservation is
invented; cancellation of legacy orders requires separate reconciliation.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261109_0002"
down_revision = "20261022_0001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("orders", sa.Column("action_key", sa.String(128), nullable=True))
    op.add_column("orders", sa.Column("request_fingerprint", sa.String(64), nullable=True))
    op.add_column("orders", sa.Column("stock_released", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.create_unique_constraint("uq_orders_shop_action", "orders", ["shop_id", "action_key"])


def downgrade():
    raise RuntimeError("Downgrade would remove idempotency/reservation history; restore a reviewed backup instead")
