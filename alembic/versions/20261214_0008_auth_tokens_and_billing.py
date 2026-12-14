"""Add account verification/reset tokens, seller billing/verification columns, and SaaS subscription invoices.

Additive migration only; preserves all existing seller, shop, order, payment, and messaging history.
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20261214_0008"
down_revision = "20261119_0007"
branch_labels = None
depends_on = None
UUID = postgresql.UUID(as_uuid=True)
TZ = sa.DateTime(timezone=True)


def upgrade():
    op.add_column("sellers", sa.Column("subscription_expires_at", TZ, nullable=True))
    op.add_column("sellers", sa.Column("stripe_customer_id", sa.String(128), nullable=True))
    op.add_column(
        "sellers",
        sa.Column("email_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.add_column("sellers", sa.Column("email_verified_at", TZ, nullable=True))

    op.create_table(
        "account_tokens",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("seller_id", UUID, sa.ForeignKey("sellers.id"), nullable=False),
        sa.Column("purpose", sa.String(24), nullable=False),
        sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("expires_at", TZ, nullable=False),
        sa.Column("used_at", TZ, nullable=True),
        sa.Column("created_at", TZ, nullable=False),
        sa.CheckConstraint(
            "purpose IN ('email_verify','password_reset')",
            name="ck_account_token_purpose",
        ),
    )
    op.create_index("ix_account_tokens_seller_id", "account_tokens", ["seller_id"])
    op.create_index(
        "ix_account_tokens_seller_purpose", "account_tokens", ["seller_id", "purpose"]
    )

    op.create_table(
        "subscription_invoices",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("seller_id", UUID, sa.ForeignKey("sellers.id"), nullable=False),
        sa.Column("shop_id", UUID, sa.ForeignKey("shops.id"), nullable=True),
        sa.Column("invoice_number", sa.String(32), nullable=False, unique=True),
        sa.Column("target_tier", sa.String(24), nullable=False),
        sa.Column("target_message_limit", sa.Integer(), nullable=False),
        sa.Column("amount_usd", sa.Numeric(10, 2), nullable=False),
        sa.Column("currency", sa.String(8), nullable=False, server_default="USD"),
        sa.Column("billing_months", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("payment_method", sa.String(24), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="PENDING_PAYMENT"),
        sa.Column("khqr_payload", sa.Text(), nullable=True),
        sa.Column("bank_name", sa.String(80), nullable=True),
        sa.Column("payment_reference", sa.String(128), nullable=True),
        sa.Column("merchant_note", sa.String(500), nullable=True),
        sa.Column("stripe_checkout_session_id", sa.String(128), nullable=True, unique=True),
        sa.Column("reviewed_by", UUID, sa.ForeignKey("sellers.id"), nullable=True),
        sa.Column("reviewed_at", TZ, nullable=True),
        sa.Column("rejection_reason", sa.String(500), nullable=True),
        sa.Column("paid_at", TZ, nullable=True),
        sa.Column("created_at", TZ, nullable=False),
        sa.CheckConstraint(
            "target_tier IN ('STARTER','PRO','ENTERPRISE')",
            name="ck_sub_invoice_tier",
        ),
        sa.CheckConstraint(
            "target_message_limit >= 1 AND target_message_limit <= 100000",
            name="ck_sub_invoice_limit",
        ),
        sa.CheckConstraint("amount_usd > 0", name="ck_sub_invoice_amount"),
        sa.CheckConstraint("currency = 'USD'", name="ck_sub_invoice_currency"),
        sa.CheckConstraint(
            "billing_months >= 1 AND billing_months <= 24",
            name="ck_sub_invoice_months",
        ),
        sa.CheckConstraint(
            "payment_method IN ('BAKONG_KHQR','STRIPE')",
            name="ck_sub_invoice_method",
        ),
        sa.CheckConstraint(
            "status IN ('PENDING_PAYMENT','SUBMITTED','PAID','REJECTED','CANCELLED')",
            name="ck_sub_invoice_status",
        ),
    )
    op.create_index("ix_subscription_invoices_seller_id", "subscription_invoices", ["seller_id"])
    op.create_index(
        "ix_sub_invoices_seller_created",
        "subscription_invoices",
        ["seller_id", "created_at"],
    )
    op.create_index(
        "uq_sub_invoice_active_payment_ref",
        "subscription_invoices",
        ["payment_reference"],
        unique=True,
        postgresql_where=sa.text(
            "payment_reference IS NOT NULL AND status IN ('SUBMITTED','PAID')"
        ),
    )


def downgrade():
    raise RuntimeError(
        "Billing invoice ledger and account verification history require reviewed forward recovery; automatic downgrade is prohibited"
    )
