"""Reconcile the released schema without discarding legacy data.

Revision ID: 20261109_0004
Revises: 20261109_0003

Snapshot is frozen at authoring time: never import evolving application metadata
for a historical migration. Unknown identities/money/types abort transactionally.
Legacy source columns remain available for reviewed reconciliation/rollback.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261109_0004"
down_revision = "20261109_0003"
branch_labels = None
depends_on = None

SCHEMA = {'conversations': {'checks': [('ck_conversation_channel',
                               "channel IS NULL OR channel IN ('tiktok', 'messenger', 'instagram')")],
                   'columns': {'bargain_offered_price': ('FLOAT', True),
                               'bargain_pending_product_id': ('UUID', True),
                               'channel': ('VARCHAR', True),
                               'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                               'customer_platform_id': ('VARCHAR', False),
                               'id': ('UUID', False),
                               'is_human_takeover': ('BOOLEAN', False),
                               'last_bargain_at': ('TIMESTAMP WITH TIME ZONE', True),
                               'policy_version': ('INTEGER', False),
                               'seller_id': ('UUID', False),
                               'shop_id': ('UUID', True),
                               'takeover_reason': ('VARCHAR', True),
                               'updated_at': ('TIMESTAMP WITH TIME ZONE', False)},
                   'foreign_keys': [('fk_conversation_owner_tenant',
                                     ('seller_id', 'shop_id'),
                                     'shops',
                                     ('owner_id', 'id'),
                                     None),
                                    ('fk_conversation_product_owner',
                                     ('bargain_pending_product_id', 'seller_id'),
                                     'products',
                                     ('id', 'seller_id'),
                                     None),
                                    ('fk_conversations_bargain_pending_product_id',
                                     ('bargain_pending_product_id',),
                                     'products',
                                     ('id',),
                                     'SET NULL'),
                                    ('fk_conversations_seller_id',
                                     ('seller_id',),
                                     'sellers',
                                     ('id',),
                                     'CASCADE'),
                                    ('fk_conversations_shop_id', ('shop_id',), 'shops', ('id',), None)],
                   'indexes': [('ix_conversations_customer_platform_id',
                                ('customer_platform_id',),
                                False,
                                'CREATE INDEX ix_conversations_customer_platform_id ON conversations '
                                '(customer_platform_id)'),
                               ('ix_conversations_seller_id',
                                ('seller_id',),
                                False,
                                'CREATE INDEX ix_conversations_seller_id ON conversations (seller_id)'),
                               ('ix_conversations_shop_id',
                                ('shop_id',),
                                False,
                                'CREATE INDEX ix_conversations_shop_id ON conversations (shop_id)')],
                   'unique': [('uq_conversation_identity', ('shop_id', 'channel', 'customer_platform_id'))]},
 'customers': {'checks': [('ck_customer_channel', "platform_source IN ('tiktok', 'messenger', 'instagram')")],
               'columns': {'buyer_tier': ('VARCHAR', False),
                           'communication_style_notes': ('VARCHAR', True),
                           'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                           'id': ('UUID', False),
                           'last_active_at': ('TIMESTAMP WITH TIME ZONE', True),
                           'last_purchased_skus': ('JSONB', False),
                           'lifetime_value_usd': ('FLOAT', False),
                           'name': ('VARCHAR', True),
                           'phone': ('VARCHAR', True),
                           'platform_id': ('VARCHAR', False),
                           'platform_source': ('VARCHAR', False),
                           'preferred_sizes_variants': ('JSONB', False),
                           'shipping_address': ('VARCHAR', True),
                           'shop_id': ('UUID', False),
                           'total_orders': ('INTEGER', False)},
               'foreign_keys': [('fk_customers_shop_id', ('shop_id',), 'shops', ('id',), None)],
               'indexes': [('ix_customers_platform_id',
                            ('platform_id',),
                            False,
                            'CREATE INDEX ix_customers_platform_id ON customers (platform_id)'),
                           ('ix_customers_shop_id',
                            ('shop_id',),
                            False,
                            'CREATE INDEX ix_customers_shop_id ON customers (shop_id)')],
               'unique': [('uq_customer_binding', ('id', 'shop_id', 'platform_source', 'platform_id')),
                          ('uq_customer_identity', ('shop_id', 'platform_source', 'platform_id'))]},
 'faqs': {'checks': [],
          'columns': {'answer': ('TEXT', False),
                      'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                      'id': ('UUID', False),
                      'question': ('TEXT', False),
                      'seller_id': ('UUID', False)},
          'foreign_keys': [('fk_faqs_seller_id', ('seller_id',), 'sellers', ('id',), 'CASCADE')],
          'indexes': [('ix_faqs_seller_id',
                       ('seller_id',),
                       False,
                       'CREATE INDEX ix_faqs_seller_id ON faqs (seller_id)')],
          'unique': []},
 'messages': {'checks': [],
              'columns': {'audio_duration_sec': ('FLOAT', True),
                          'content': ('TEXT', False),
                          'conversation_id': ('UUID', False),
                          'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                          'delivery_status': ('VARCHAR', False),
                          'id': ('UUID', False),
                          'is_draft': ('BOOLEAN', False),
                          'media_type': ('VARCHAR', False),
                          'media_url': ('VARCHAR', True),
                          'role': ('VARCHAR', False),
                          'transcription': ('TEXT', True)},
              'foreign_keys': [('fk_messages_conversation_id',
                                ('conversation_id',),
                                'conversations',
                                ('id',),
                                'CASCADE')],
              'indexes': [('ix_messages_conversation_id',
                           ('conversation_id',),
                           False,
                           'CREATE INDEX ix_messages_conversation_id ON messages (conversation_id)')],
              'unique': []},
 'orders': {'checks': [],
            'columns': {'action_key': ('VARCHAR(128)', True),
                        'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                        'customer_phone': ('VARCHAR', True),
                        'delivery_address': ('VARCHAR', True),
                        'delivery_fee_usd': ('NUMERIC(10, 2)', False),
                        'id': ('INTEGER', False),
                        'items': ('JSONB', False),
                        'khqr_md5': ('VARCHAR', True),
                        'khqr_string': ('VARCHAR', True),
                        'logistics_provider': ('VARCHAR', True),
                        'payment_method': ('VARCHAR', False),
                        'request_fingerprint': ('VARCHAR(64)', True),
                        'shop_id': ('UUID', False),
                        'status': ('VARCHAR', False),
                        'stock_released': ('BOOLEAN', False),
                        'total_amount_usd': ('NUMERIC(10, 2)', False),
                        'tracking_number': ('VARCHAR', True),
                        'user_id': ('INTEGER', False),
                        'waybill_url': ('VARCHAR', True)},
            'foreign_keys': [('fk_order_buyer_tenant',
                              ('user_id', 'shop_id'),
                              'users',
                              ('id', 'shop_id'),
                              None),
                             ('fk_orders_shop_id', ('shop_id',), 'shops', ('id',), None),
                             ('fk_orders_user_id', ('user_id',), 'users', ('id',), None)],
            'indexes': [('ix_orders_shop_id',
                         ('shop_id',),
                         False,
                         'CREATE INDEX ix_orders_shop_id ON orders (shop_id)'),
                        ('ix_orders_user_shop',
                         ('user_id', 'shop_id'),
                         False,
                         'CREATE INDEX ix_orders_user_shop ON orders (user_id, shop_id)')],
            'unique': [('uq_order_tenant_binding', ('id', 'shop_id')),
                       ('uq_orders_shop_action', ('shop_id', 'action_key'))]},
 'payment_transactions': {'checks': [],
                          'columns': {'amount_khr': ('FLOAT', True),
                                      'amount_usd': ('FLOAT', False),
                                      'bank_name': ('VARCHAR', False),
                                      'bank_ref_id': ('VARCHAR', False),
                                      'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                                      'id': ('UUID', False),
                                      'order_id': ('INTEGER', True),
                                      'raw_payload': ('JSONB', True),
                                      'sender_account': ('VARCHAR', True),
                                      'sender_name': ('VARCHAR', True),
                                      'shop_id': ('UUID', False),
                                      'slip_image_url': ('VARCHAR', True),
                                      'status': ('VARCHAR', False)},
                          'foreign_keys': [('fk_payment_order_tenant',
                                            ('order_id', 'shop_id'),
                                            'orders',
                                            ('id', 'shop_id'),
                                            None),
                                           ('fk_payment_transactions_order_id',
                                            ('order_id',),
                                            'orders',
                                            ('id',),
                                            'SET NULL'),
                                           ('fk_payment_transactions_shop_id',
                                            ('shop_id',),
                                            'shops',
                                            ('id',),
                                            'CASCADE')],
                          'indexes': [('ix_payment_transactions_bank_ref_id',
                                       ('bank_ref_id',),
                                       True,
                                       'CREATE UNIQUE INDEX ix_payment_transactions_bank_ref_id ON '
                                       'payment_transactions (bank_ref_id)'),
                                      ('ix_payment_transactions_order_id',
                                       ('order_id',),
                                       False,
                                       'CREATE INDEX ix_payment_transactions_order_id ON '
                                       'payment_transactions (order_id)'),
                                      ('ix_payment_transactions_shop_id',
                                       ('shop_id',),
                                       False,
                                       'CREATE INDEX ix_payment_transactions_shop_id ON payment_transactions '
                                       '(shop_id)'),
                                      ('ix_payment_transactions_shop_ref',
                                       ('shop_id', 'bank_ref_id'),
                                       False,
                                       'CREATE INDEX ix_payment_transactions_shop_ref ON '
                                       'payment_transactions (shop_id, bank_ref_id)')],
                          'unique': []},
 'products': {'checks': [],
              'columns': {'allow_free_delivery_negotiation': ('BOOLEAN', True),
                          'category': ('VARCHAR', True),
                          'cost_price_usd': ('FLOAT', True),
                          'created_at': ('TIMESTAMP WITHOUT TIME ZONE', True),
                          'description': ('TEXT', True),
                          'embedding': ('VECTOR(768)', True),
                          'id': ('UUID', False),
                          'image_url': ('VARCHAR', True),
                          'min_negotiation_price': ('FLOAT', True),
                          'name': ('VARCHAR', False),
                          'name_kh': ('VARCHAR', True),
                          'negotiation_step_usd': ('FLOAT', True),
                          'price': ('FLOAT', False),
                          'reorder_threshold': ('INTEGER', True),
                          'seller_id': ('UUID', False),
                          'sku': ('VARCHAR', True),
                          'stock': ('INTEGER', False),
                          'variants': ('JSONB', True)},
              'foreign_keys': [('fk_products_seller_id', ('seller_id',), 'sellers', ('id',), 'CASCADE')],
              'indexes': [('ix_products_embedding_hnsw',
                           ('embedding',),
                           False,
                           'CREATE INDEX ix_products_embedding_hnsw ON products USING hnsw (embedding '
                           'vector_cosine_ops)'),
                          ('ix_products_seller_id',
                           ('seller_id',),
                           False,
                           'CREATE INDEX ix_products_seller_id ON products (seller_id)'),
                          ('ix_products_seller_sku',
                           ('seller_id', 'sku'),
                           False,
                           'CREATE INDEX ix_products_seller_sku ON products (seller_id, sku)'),
                          ('ix_products_sku',
                           ('sku',),
                           False,
                           'CREATE INDEX ix_products_sku ON products (sku)')],
              'unique': [('uq_product_owner_binding', ('id', 'seller_id'))]},
 'seller_persona_profiles': {'checks': [],
                             'columns': {'avg_reply_length_chars': ('INTEGER', False),
                                         'avg_voice_duration_sec': ('FLOAT', False),
                                         'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                                         'historical_samples_embedding': ('VECTOR(768)', True),
                                         'id': ('UUID', False),
                                         'opening_hooks': ('JSONB', False),
                                         'persuasion_tactics': ('JSONB', False),
                                         'preferred_reply_modality': ('VARCHAR', False),
                                         'raw_training_transcripts': ('TEXT', True),
                                         'selling_signature_summary': ('TEXT', True),
                                         'shop_id': ('UUID', False),
                                         'updated_at': ('TIMESTAMP WITH TIME ZONE', False)},
                             'foreign_keys': [('fk_seller_persona_profiles_shop_id',
                                               ('shop_id',),
                                               'shops',
                                               ('id',),
                                               'CASCADE')],
                             'indexes': [('ix_seller_persona_profiles_shop_id',
                                          ('shop_id',),
                                          True,
                                          'CREATE UNIQUE INDEX ix_seller_persona_profiles_shop_id ON '
                                          'seller_persona_profiles (shop_id)')],
                             'unique': []},
 'sellers': {'checks': [],
             'columns': {'ai_enabled': ('BOOLEAN', False),
                         'ai_message_limit': ('INTEGER', False),
                         'ai_token_usage': ('INTEGER', False),
                         'ai_trust_mode': ('VARCHAR', False),
                         'automation_version': ('INTEGER', False),
                         'bot_tone': ('VARCHAR', False),
                         'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                         'email': ('VARCHAR', False),
                         'hashed_password': ('VARCHAR', False),
                         'id': ('UUID', False),
                         'is_active': ('BOOLEAN', False),
                         'is_superadmin': ('BOOLEAN', False),
                         'role': ('VARCHAR', False),
                         'shop_id': ('UUID', True),
                         'subscription_tier': ('VARCHAR', False),
                         'token_version': ('INTEGER', False)},
             'foreign_keys': [('fk_sellers_shop_id', ('shop_id',), 'shops', ('id',), None)],
             'indexes': [('ix_sellers_email',
                          ('email',),
                          True,
                          'CREATE UNIQUE INDEX ix_sellers_email ON sellers (email)')],
             'unique': []},
 'shops': {'checks': [],
           'columns': {'bakong_merchant_id': ('VARCHAR', True),
                       'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                       'escalation_rules': ('JSONB', False),
                       'facebook_access_token': ('VARCHAR', True),
                       'facebook_page_id': ('VARCHAR', True),
                       'id': ('UUID', False),
                       'is_active': ('BOOLEAN', False),
                       'max_voice_seconds': ('INTEGER', False),
                       'name': ('VARCHAR', False),
                       'owner_id': ('UUID', True),
                       'preferred_reply_modality': ('VARCHAR', False),
                       'tiktok_access_token': ('VARCHAR', True),
                       'tiktok_page_id': ('VARCHAR', False),
                       'voice_clone_enabled': ('BOOLEAN', False),
                       'voice_model_id': ('VARCHAR', True)},
           'foreign_keys': [('fk_shops_owner_id', ('owner_id',), 'sellers', ('id',), None)],
           'indexes': [('ix_shops_facebook_page_id',
                        ('facebook_page_id',),
                        False,
                        'CREATE INDEX ix_shops_facebook_page_id ON shops (facebook_page_id)'),
                       ('ix_shops_tiktok_page_id',
                        ('tiktok_page_id',),
                        True,
                        'CREATE UNIQUE INDEX ix_shops_tiktok_page_id ON shops (tiktok_page_id)')],
           'unique': [('uq_shop_owner_binding', ('owner_id', 'id')), ('uq_shops_owner_id', ('owner_id',))]},
 'users': {'checks': [('ck_user_channel',
                       "channel IS NULL OR channel IN ('tiktok', 'messenger', 'instagram')"),
                      ('ck_user_link_channel', 'customer_id IS NULL OR channel IS NOT NULL')],
           'columns': {'channel': ('VARCHAR', True),
                       'created_at': ('TIMESTAMP WITH TIME ZONE', False),
                       'customer_id': ('UUID', True),
                       'delivery_address': ('VARCHAR', True),
                       'id': ('INTEGER', False),
                       'phone_number': ('VARCHAR', True),
                       'shop_id': ('UUID', False),
                       'tiktok_open_id': ('VARCHAR', False)},
           'foreign_keys': [('fk_user_customer_identity',
                             ('customer_id', 'shop_id', 'channel', 'tiktok_open_id'),
                             'customers',
                             ('id', 'shop_id', 'platform_source', 'platform_id'),
                             None),
                            ('fk_users_shop_id', ('shop_id',), 'shops', ('id',), None)],
           'indexes': [('ix_users_shop_id',
                        ('shop_id',),
                        False,
                        'CREATE INDEX ix_users_shop_id ON users (shop_id)'),
                       ('ix_users_tiktok_open_id',
                        ('tiktok_open_id',),
                        False,
                        'CREATE INDEX ix_users_tiktok_open_id ON users (tiktok_open_id)')],
           'unique': [('uq_buyer_identity', ('shop_id', 'channel', 'tiktok_open_id')),
                      ('uq_user_tenant_binding', ('id', 'shop_id'))]}}


# Safe configuration/unknown-state defaults for columns absent in the initial
# schema. Never manufacture money, inventory, identity, timestamps or merchant IDs.
ADDITIONS = {
    ("shops", "voice_clone_enabled"): "false",
    ("shops", "max_voice_seconds"): "30",
    ("shops", "preferred_reply_modality"): "'ADAPTIVE'",
    ("shops", "escalation_rules"): "'{}'::jsonb",
    ("customers", "buyer_tier"): "'UNKNOWN'",
    ("customers", "preferred_sizes_variants"): "'{}'::jsonb",
    ("customers", "last_purchased_skus"): "'[]'::jsonb",
    ("messages", "media_type"): "'legacy_unknown'",
}


def fail_if_rows(connection, label, sql):
    count = connection.execute(sa.text("SELECT count(*) FROM (" + sql + ") AS incompatible")).scalar_one()
    if count:
        raise RuntimeError(f"A07 preflight: {label}: {count} incompatible records; review source evidence and retry. No records were discarded.")


def columns(connection, table):
    return {c["name"]: c for c in sa.inspect(connection).get_columns(table)}


def preserve_column(connection, table, column, backup, sql_type):
    if backup in columns(connection, table):
        raise RuntimeError(f"A07: existing {table}.{backup} needs review before conversion")
    op.execute(f'ALTER TABLE "{table}" ADD COLUMN "{backup}" {sql_type}')
    op.execute(f'UPDATE "{table}" SET "{backup}" = "{column}"')


def reconcile_types(connection):
    for table, definition in SCHEMA.items():
        actual = columns(connection, table)
        for name, (expected, _) in definition["columns"].items():
            found = str(actual[name]["type"].compile(dialect=connection.dialect))
            if found == expected or (expected == "FLOAT" and isinstance(actual[name]["type"], sa.Float)):
                continue
            using = f'"{name}"::{expected}'
            if table == "orders" and name in {"total_amount_usd", "delivery_fee_usd"} and isinstance(actual[name]["type"], (sa.Float, sa.Numeric)):
                fail_if_rows(connection, "non-cent/invalid order money", f"""
                    SELECT id FROM orders WHERE "{name}"::text IN ('NaN','Infinity','-Infinity')
                    OR "{name}" < 0 OR "{name}" >= 100000000
                    OR "{name}"::numeric <> round("{name}"::numeric, 2)
                """)
                preserve_column(connection, table, name, "legacy_" + name, found)
            elif table == "orders" and name == "items" and isinstance(actual[name]["type"], sa.JSON):
                preserve_column(connection, table, name, "legacy_items_json", found)
            elif table == "products" and name == "created_at" and isinstance(actual[name]["type"], sa.DateTime) and actual[name]["type"].timezone:
                # The application uses UTC naive product timestamps. Retain the
                # original instant/representation before producing UTC naive.
                preserve_column(connection, table, name, "legacy_created_at_tz", found)
                using = "\"created_at\" AT TIME ZONE 'UTC'"
            elif {found, expected} <= {"VARCHAR", "TEXT"}:
                pass  # Unbounded text conversion preserves content.
            else:
                raise RuntimeError(f"A07 preflight: unsupported type for {table}.{name}: {found}; expected {expected}. Explicit reviewed mapping required.")
            op.execute(f'ALTER TABLE "{table}" ALTER COLUMN "{name}" TYPE {expected} USING {using}')


def ensure_uniques(connection):
    for table, definition in SCHEMA.items():
        inspector = sa.inspect(connection)
        unique_sets = {tuple(c["column_names"]) for c in inspector.get_unique_constraints(table)}
        unique_sets.update(tuple(i["column_names"]) for i in inspector.get_indexes(table) if i["unique"])
        for name, keys in definition["unique"]:
            quoted = ", ".join(f'"{c}"' for c in keys)
            present = " AND ".join(f'"{c}" IS NOT NULL' for c in keys)
            fail_if_rows(connection, f"duplicate {table} identity ({','.join(keys)})", f'SELECT {quoted} FROM "{table}" WHERE {present} GROUP BY {quoted} HAVING count(*) > 1')
            if keys not in unique_sets:
                op.create_unique_constraint(name, table, list(keys))


def ensure_foreign_keys(connection):
    schema = connection.execute(sa.text("SELECT current_schema()")).scalar_one()
    for table, definition in SCHEMA.items():
        expected_columns = {child for _, child, _, _, _ in definition["foreign_keys"]}
        for existing in sa.inspect(connection).get_foreign_keys(table):
            if tuple(existing["constrained_columns"]) not in expected_columns or existing["referred_schema"] not in {None, schema}:
                raise RuntimeError(f"A07 preflight: unrecognized foreign key on {table}; explicit review required")
        for name, child, parent, keys, ondelete in definition["foreign_keys"]:
            for existing in sa.inspect(connection).get_foreign_keys(table):
                if tuple(existing["constrained_columns"]) == child and (
                    existing["referred_table"] != parent or tuple(existing["referred_columns"]) != keys
                ):
                    raise RuntimeError(f"A07 preflight: incompatible target for {name}; explicit reviewed mapping required")
            present = " AND ".join(f'c."{c}" IS NOT NULL' for c in child)
            match = " AND ".join(f'p."{p}" = c."{c}"' for c, p in zip(child, keys))
            fail_if_rows(connection, f"invalid {name}", f'SELECT 1 FROM "{table}" c WHERE {present} AND NOT EXISTS (SELECT 1 FROM "{parent}" p WHERE {match})')
            same = [f for f in sa.inspect(connection).get_foreign_keys(table)
                    if tuple(f["constrained_columns"]) == child and f["referred_table"] == parent and tuple(f["referred_columns"]) == keys]
            if same and same[0].get("options", {}).get("ondelete") == ondelete:
                continue
            for existing in same:
                op.drop_constraint(existing["name"], table, type_="foreignkey")
            op.create_foreign_key(name, table, parent, list(child), list(keys), ondelete=ondelete)


def upgrade():
    connection = op.get_bind()
    initial_tables = set(sa.inspect(connection).get_table_names())
    required = set(SCHEMA) - {"payment_transactions", "seller_persona_profiles"}
    if not required <= initial_tables:
        raise RuntimeError("A07 preflight: predecessor base tables are missing; do not stamp an unknown schema")
    for table, names in {"sellers": {"token_version", "ai_enabled", "automation_version"},
                         "shops": {"is_active"}, "conversations": {"policy_version", "shop_id", "channel"},
                         "users": {"channel", "shop_id"}, "orders": {"action_key", "stock_released", "request_fingerprint"}}.items():
        if not names <= set(columns(connection, table)):
            raise RuntimeError("A07 preflight: predecessor security columns are missing; do not stamp revisions to bypass upgrades")
    # Block concurrent writes during all data checks and structural changes.
    # Busy applications get a bounded lock failure, never an unsafe partial apply.
    op.execute("SET LOCAL lock_timeout = '5s'")
    existing = sorted(initial_tables & set(SCHEMA))
    op.execute('LOCK TABLE ' + ', '.join('"' + t + '"' for t in existing) + ' IN SHARE ROW EXCLUSIVE MODE')
    for table in existing:
        if sa.inspect(connection).get_pk_constraint(table)["constrained_columns"] != ["id"]:
            raise RuntimeError(f"A07 preflight: incompatible primary key on {table}; explicit review required")
    for table, definition in SCHEMA.items():
        if table not in initial_tables:
            fields = [f'"{name}" {kind}' + (" NOT NULL" if not nullable else "")
                      for name, (kind, nullable) in definition["columns"].items()]
            op.execute(f'CREATE TABLE "{table}" (' + ', '.join(fields) + ', PRIMARY KEY (id))')
        actual = columns(connection, table)
        for name, (kind, _) in definition["columns"].items():
            if name not in actual:
                default = ADDITIONS.get((table, name))
                op.execute(f'ALTER TABLE "{table}" ADD COLUMN "{name}" {kind}' + (" DEFAULT " + default if default else ""))
    # The only automatic legacy tenant repair uses an existing order FK, not a
    # Customer UUID, phone number, channel guess, name or default merchant.
    if not isinstance(columns(connection, "orders")["user_id"]["type"], sa.Integer) or not isinstance(columns(connection, "users")["id"]["type"], sa.Integer):
        raise RuntimeError("A07 preflight: orders.user_id must reference integer users.id; explicit reviewed mapping required")
    fail_if_rows(connection, "buyer belongs to multiple order shops", 'SELECT user_id FROM orders GROUP BY user_id HAVING count(DISTINCT shop_id) > 1')
    op.execute("""UPDATE users u SET shop_id = known.shop_id FROM
        (SELECT DISTINCT user_id, shop_id FROM orders) known
        WHERE u.id = known.user_id AND u.shop_id IS NULL""")
    reconcile_types(connection)
    for table, definition in SCHEMA.items():
        actual = columns(connection, table)
        for name, (_, nullable) in definition["columns"].items():
            if not nullable:
                fail_if_rows(connection, f"unknown required {table}.{name}", f'SELECT 1 FROM "{table}" WHERE "{name}" IS NULL')
            if actual[name]["nullable"] != nullable:
                op.alter_column(table, name, nullable=nullable)
    ensure_uniques(connection)
    # Explicit CRM link: only an exact already-qualified identity may populate it.
    op.execute("""UPDATE users u SET customer_id = c.id FROM customers c
        WHERE u.customer_id IS NULL AND u.channel IS NOT NULL
        AND u.shop_id = c.shop_id AND u.channel = c.platform_source AND u.tiktok_open_id = c.platform_id""")
    # Replace global SKU uniqueness only; checkout still rejects ambiguous tenant
    # SKUs. Do not invent a different catalog policy or modify catalog rows.
    inspector = sa.inspect(connection)
    for constraint in inspector.get_unique_constraints("products"):
        if constraint["column_names"] == ["sku"]:
            op.drop_constraint(constraint["name"], "products", type_="unique")
    for index in inspector.get_indexes("products"):
        if index["unique"] and index["column_names"] == ["sku"] and not index.get("duplicates_constraint"):
            op.drop_index(index["name"], table_name="products")
    for table, definition in SCHEMA.items():
        for name, expression in definition["checks"]:
            fail_if_rows(connection, f"invalid {name}", f'SELECT 1 FROM "{table}" WHERE NOT ({expression})')
            if name not in {c["name"] for c in sa.inspect(connection).get_check_constraints(table)}:
                op.create_check_constraint(name, table, expression)
    ensure_foreign_keys(connection)
    for table, definition in SCHEMA.items():
        actual = {i["name"]: i for i in sa.inspect(connection).get_indexes(table)}
        for name, keys, unique, ddl in definition["indexes"]:
            if name not in actual:
                op.execute(ddl)
            elif tuple(actual[name]["column_names"]) != keys or actual[name]["unique"] != unique:
                raise RuntimeError(f"A07 preflight: incompatible index {name}; explicit review required")
            if name == "ix_products_embedding_hnsw":
                index_sql = connection.execute(sa.text(
                    "SELECT indexdef FROM pg_indexes WHERE schemaname=current_schema() AND indexname=:name"
                ), {"name": name}).scalar_one()
                if "USING hnsw" not in index_sql or "embedding vector_cosine_ops" not in index_sql:
                    raise RuntimeError("A07 preflight: incompatible vector index method/operator class; explicit review required")
    # Existing historical messages keep legacy_unknown; new raw inserts receive
    # the same declared default as the ORM. No delivery history is rewritten.
    op.alter_column("messages", "delivery_status", server_default="received")


def downgrade():
    raise RuntimeError("A07 downgrade would remove identity/history guarantees; use a reviewed backup or forward repair")
