"""Manual shipment/collection lifecycle; retain all legacy order/shipping facts."""
from alembic import op
import sqlalchemy as sa

revision = "20261109_0006"
down_revision = "20261109_0005"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("SET LOCAL lock_timeout = '5s'")
    op.add_column("orders", sa.Column("order_state", sa.String(), nullable=False, server_default="LEGACY_UNKNOWN"))
    op.create_check_constraint("ck_order_state", "orders", "order_state IN ('PENDING','CONFIRMED','CANCELLED','LEGACY_UNKNOWN')")
    op.execute("""
    CREATE TABLE shipments (
        id UUID NOT NULL,
        shop_id UUID NOT NULL,
        order_id INTEGER NOT NULL,
        status VARCHAR NOT NULL,
        mode VARCHAR NOT NULL,
        carrier VARCHAR(32) NOT NULL,
        tracking_number VARCHAR(128),
        error_code VARCHAR(64),
        prepared_at TIMESTAMP WITH TIME ZONE,
        dispatched_at TIMESTAMP WITH TIME ZONE,
        delivered_at TIMESTAMP WITH TIME ZONE,
        created_at TIMESTAMP WITH TIME ZONE NOT NULL,
        PRIMARY KEY (id),
        CONSTRAINT uq_shipment_order UNIQUE (order_id, shop_id),
        CONSTRAINT uq_shipment_binding UNIQUE (id, order_id, shop_id),
        CONSTRAINT fk_shipment_order_tenant FOREIGN KEY(order_id, shop_id) REFERENCES orders (id, shop_id),
        CONSTRAINT ck_shipment_status CHECK (status IN ('PREPARED','DISPATCHED','DELIVERED','FAILED','REVIEW_REQUIRED','CANCELLED')),
        CONSTRAINT ck_shipment_mode CHECK (mode IN ('MANUAL','PROVIDER_DISABLED')),
        FOREIGN KEY(shop_id) REFERENCES shops (id)
    )
    """)
    op.execute("""
    CREATE INDEX ix_shipment_shop_status ON shipments (shop_id, status)
    """)
    op.execute("""
    CREATE TABLE fulfillment_actions (
        id UUID NOT NULL,
        shop_id UUID NOT NULL,
        order_id INTEGER NOT NULL,
        shipment_id UUID NOT NULL,
        actor_id UUID NOT NULL,
        command_id UUID NOT NULL,
        request_hash VARCHAR(64) NOT NULL,
        action VARCHAR(32) NOT NULL,
        evidence JSONB NOT NULL,
        result JSONB NOT NULL,
        created_at TIMESTAMP WITH TIME ZONE NOT NULL,
        PRIMARY KEY (id),
        CONSTRAINT uq_fulfillment_command UNIQUE (shop_id, command_id),
        CONSTRAINT fk_fulfillment_shipment_tenant FOREIGN KEY(shipment_id, order_id, shop_id) REFERENCES shipments (id, order_id, shop_id),
        FOREIGN KEY(shop_id) REFERENCES shops (id),
        FOREIGN KEY(actor_id) REFERENCES sellers (id)
    )
    """)
    op.execute("""
    CREATE INDEX ix_fulfillment_order ON fulfillment_actions (shop_id, order_id, created_at)
    """)
    op.execute("""
    CREATE TABLE cod_collections (
        id UUID NOT NULL,
        shop_id UUID NOT NULL,
        order_id INTEGER NOT NULL,
        shipment_id UUID NOT NULL,
        actor_id UUID NOT NULL,
        carrier VARCHAR(32) NOT NULL,
        reference VARCHAR(128) NOT NULL,
        amount_usd NUMERIC(10, 2) NOT NULL,
        currency VARCHAR(3) NOT NULL,
        source VARCHAR(32) NOT NULL,
        created_at TIMESTAMP WITH TIME ZONE NOT NULL,
        PRIMARY KEY (id),
        CONSTRAINT uq_cod_order UNIQUE (order_id, shop_id),
        CONSTRAINT uq_cod_shipment UNIQUE (shipment_id),
        CONSTRAINT uq_cod_carrier_reference UNIQUE (carrier, reference),
        CONSTRAINT fk_cod_shipment_tenant FOREIGN KEY(shipment_id, order_id, shop_id) REFERENCES shipments (id, order_id, shop_id),
        CONSTRAINT ck_cod_attestation CHECK (amount_usd > 0 AND currency = 'USD' AND source = 'OWNER_ATTESTATION'),
        FOREIGN KEY(shop_id) REFERENCES shops (id),
        FOREIGN KEY(actor_id) REFERENCES sellers (id)
    )
    """)
    op.execute("""
    CREATE INDEX ix_cod_shop_order ON cod_collections (shop_id, order_id)
    """)


def downgrade():
    raise RuntimeError("Shipment and COD attestation history must be retained; use reviewed backup restoration or forward repair")

