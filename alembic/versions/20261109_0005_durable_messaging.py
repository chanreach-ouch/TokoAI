"""Durable normalized inbound events/turns and provider-disabled outbox attempts.

No legacy message is assumed to have been delivered. No source row is changed.
"""
from alembic import op

revision = "20261109_0005"
down_revision = "20261109_0004"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("SET LOCAL lock_timeout = '5s'")
    op.create_unique_constraint("uq_conversation_delivery_identity", "conversations", ["id", "shop_id", "channel", "customer_platform_id"])
    op.create_unique_constraint("uq_message_conversation", "messages", ["id", "conversation_id"])
    op.execute("""
    CREATE TABLE inbound_turns (
    	id UUID NOT NULL,
    	shop_id UUID NOT NULL,
    	channel VARCHAR NOT NULL,
    	buyer_id VARCHAR(256) NOT NULL,
    	conversation_id UUID,
    	status VARCHAR NOT NULL,
    	attempts INTEGER NOT NULL,
    	run_id UUID,
    	lease_until TIMESTAMP WITH TIME ZONE,
    	generation_started BOOLEAN NOT NULL,
    	quota_reserved BOOLEAN NOT NULL,
    	owner_version INTEGER,
    	conversation_version INTEGER,
    	trust_mode VARCHAR,
    	error_code VARCHAR(64),
    	available_at TIMESTAMP WITH TIME ZONE NOT NULL,
    	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    	PRIMARY KEY (id),
    	CONSTRAINT uq_turn_identity UNIQUE (id, shop_id, channel, buyer_id),
    	CONSTRAINT fk_turn_conversation FOREIGN KEY(conversation_id, shop_id, channel, buyer_id) REFERENCES conversations (id, shop_id, channel, customer_platform_id),
    	CONSTRAINT ck_turn_status CHECK (status IN ('pending','processing','completed','retryable','failed','blocked','review_required')),
    	FOREIGN KEY(shop_id) REFERENCES shops (id)
    )
    """)
    op.execute('CREATE INDEX ix_turn_recovery ON inbound_turns (shop_id, status, available_at)')
    op.execute("""
    CREATE TABLE inbound_events (
    	id UUID NOT NULL,
    	shop_id UUID NOT NULL,
    	channel VARCHAR NOT NULL,
    	buyer_id VARCHAR(256) NOT NULL,
    	provider_event_id VARCHAR(256) NOT NULL,
    	payload_hash VARCHAR(64) NOT NULL,
    	payload JSONB NOT NULL,
    	legacy_review_required BOOLEAN NOT NULL,
    	turn_id UUID,
    	message_id UUID,
    	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    	PRIMARY KEY (id),
    	CONSTRAINT uq_inbound_event UNIQUE (shop_id, channel, buyer_id, provider_event_id),
    	CONSTRAINT fk_event_turn_identity FOREIGN KEY(turn_id, shop_id, channel, buyer_id) REFERENCES inbound_turns (id, shop_id, channel, buyer_id),
    	FOREIGN KEY(shop_id) REFERENCES shops (id),
    	UNIQUE (message_id),
    	FOREIGN KEY(message_id) REFERENCES messages (id)
    )
    """)
    op.execute('CREATE INDEX ix_inbound_pending ON inbound_events (shop_id, channel, buyer_id, turn_id, created_at)')
    op.execute("""
    CREATE TABLE outbound_messages (
    	id UUID NOT NULL,
    	shop_id UUID NOT NULL,
    	channel VARCHAR NOT NULL,
    	buyer_id VARCHAR(256) NOT NULL,
    	conversation_id UUID NOT NULL,
    	message_id UUID NOT NULL,
    	command_key VARCHAR(128) NOT NULL,
    	request_hash VARCHAR(64) NOT NULL,
    	source VARCHAR NOT NULL,
    	actor_id UUID,
    	actor_version INTEGER,
    	owner_version INTEGER NOT NULL,
    	conversation_version INTEGER NOT NULL,
    	trust_mode VARCHAR NOT NULL,
    	faq_question TEXT,
    	status VARCHAR NOT NULL,
    	attempts INTEGER NOT NULL,
    	claim_id UUID,
    	lease_until TIMESTAMP WITH TIME ZONE,
    	error_code VARCHAR(64),
    	provider_message_id VARCHAR(256),
    	reviewed_by UUID,
    	reviewed_at TIMESTAMP WITH TIME ZONE,
    	available_at TIMESTAMP WITH TIME ZONE NOT NULL,
    	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    	PRIMARY KEY (id),
    	CONSTRAINT uq_outbound_tenant UNIQUE (id, shop_id),
    	CONSTRAINT uq_outbound_command UNIQUE (shop_id, command_key),
    	CONSTRAINT fk_outbound_conversation FOREIGN KEY(conversation_id, shop_id, channel, buyer_id) REFERENCES conversations (id, shop_id, channel, customer_platform_id),
    	CONSTRAINT fk_outbound_message FOREIGN KEY(message_id, conversation_id) REFERENCES messages (id, conversation_id),
    	CONSTRAINT ck_outbound_status CHECK (status IN ('pending','sending','sent','failed','retryable','blocked','review_required')),
    	CONSTRAINT ck_outbound_source CHECK (source IN ('ai','manual')),
    	CONSTRAINT ck_outbound_acceptance CHECK (status <> 'sent' OR provider_message_id IS NOT NULL),
    	CONSTRAINT ck_manual_actor CHECK (source <> 'manual' OR (actor_id IS NOT NULL AND actor_version IS NOT NULL)),
    	FOREIGN KEY(shop_id) REFERENCES shops (id),
    	UNIQUE (message_id),
    	FOREIGN KEY(actor_id) REFERENCES sellers (id),
    	FOREIGN KEY(reviewed_by) REFERENCES sellers (id)
    )
    """)
    op.execute('CREATE INDEX ix_outbound_ready ON outbound_messages (shop_id, status, available_at)')
    op.execute("""
    CREATE TABLE delivery_attempts (
    	id UUID NOT NULL,
    	outbound_id UUID NOT NULL,
    	shop_id UUID NOT NULL,
    	attempt_number INTEGER NOT NULL,
    	claim_id UUID NOT NULL,
    	status VARCHAR NOT NULL,
    	error_code VARCHAR(64),
    	provider_message_id VARCHAR(256),
    	started_at TIMESTAMP WITH TIME ZONE NOT NULL,
    	finished_at TIMESTAMP WITH TIME ZONE,
    	PRIMARY KEY (id),
    	CONSTRAINT uq_delivery_attempt UNIQUE (outbound_id, attempt_number),
    	CONSTRAINT fk_attempt_tenant FOREIGN KEY(outbound_id, shop_id) REFERENCES outbound_messages (id, shop_id),
    	FOREIGN KEY(shop_id) REFERENCES shops (id)
    )
    """)


def downgrade():
    raise RuntimeError("Outbox/attempt/event history must not be discarded; restore a reviewed backup or forward repair")
