# Database and API reference

## Batch 10 deployment/restore boundary — 2026-11-22

Head remains20261119_0007/22 application model tables, no migration. `database_options` supplies a certificate/hostname-verifying SSLContext for ssl=verify-full to both async sessions and online Alembic. Production requires this exact TLS contract and explicit credentials; actual server/key/CA permissions remain external deployment checks. API/worker share strict runtime validation, exact allowed hosts and independent secret requirements. Existing tenant/session/CSRF/payment/inventory/outbox contracts are unchanged.

`app.ops.backup.restore_disposable` retains its dedicated loopback tokoai_payment_test/checksum/new-target guard. It now inventories the archive and omits only duplicate SCHEMA public creation; tables/data/ledger/extension entries stay present, and the generated restore list is retained. No --clean/drop/default-schema recreation. Synthetic row/catalog/constraints/vector comparison and tenant violations pass, with CHECK SQL reparsed by the same server. This does not establish original roles/media/key/off-site/PITR recovery or authorize restored cutover. Clean-catalog migration fixtures are separate from the populated pilot DB.

## Batch 9 catalog write safeguards — 2026-11-20

Application head remains **20261119_0007 /22 model tables**, no new migration/model. The pilot creates fresh servers only and adds an explicit test-only `synthetic_pilot_guard` table alongside Alembic metadata. Never apply this fixture bootstrap to an original/unknown database.

Owner product PATCH (`app/api/v1/products.py`) validates bounded positive prices/nonnegative whole stock and reviewed unique variants; invalid UUIDs return404. It rechecks current token version under existing owner/shop/product locks. Optional `expected_stock` is an optimistic comparison, returning409 after another inventory change; it is not inventory authority by itself. A single variant stays aligned with total stock. Multi-variant total changes require explicit reviewed variants; total mismatch returns422, omission returns409. Name/price edits can retain existing stock/variants. Hostile nonfinite validation errors on this route return a static422 without echoing raw input or secrets (`app/main.py`).

Frontend quick stock adjustment sends expected_stock and disables multi-variant shortcuts; full variant editing is available through reviewed API writes, not a new UI editor. Create UI requires explicit price/variant/stock review and leaves cost unknown. Existing product-create API semantics outside this UI/PATCH scope are not broadly rewritten. Exact source/tests/evidence: [Batch9 report](../development/batch9-report.md), `tests/test_pilot_postgres.py`. Current order/payment/fulfillment/channel/cookie contracts remain unchanged.

## Batch 7 channel and inbox contracts ? 2026-11-19

Current source head: **20261119_0007 / 22 model tables**. Adds channel_connections, channel_audits, provider_receipts and message_attachments, plus nullable channel/version/provider chronology, receipt timestamps, private attachment references, assignment/unread cursor and edit/deletion projections. Composite tenant/provider FKs and a confirmed-account partial unique index enforce bindings. Legacy rows and payment/shipping history are unchanged. TikTok page ID is optional for a new non-TikTok shop. Downgrade refuses automatic loss of credential/receipt history. Original databases were not migrated.

All seller routes require current DB-authorized membership; cookie clients retain exact-Origin/session/CSRF requirements. Only owners manage connections or assignment. Neither JWT role/shop claims nor webhook tenant fields authorize.

| Method and path (prefix /api/v1) | Contract |
| --- | --- |
| GET /seller/channels | Curated channel status/capabilities, owner-management permission and active shop staff; no secrets/ciphertext |
| POST /seller/channels | provider, numeric account_id, label, webhook_mode (merchant/platform), credentials, optional future timezone-aware expires_at; one channel/provider/shop; generic bounded validation errors |
| POST /seller/channels/{id}/verify | Read-only provider identity validation; does not activate/register/subscribe or prove permission/sandbox readiness |
| POST /seller/channels/{id}/credentials | expected_version, replacement credentials, optional expires_at; increments epoch, disables ingress and pauses queued work |
| POST /seller/channels/{id}/disconnect | expected_version; idempotent local credential removal/pause, history retained, remote_revoked=false |
| GET /seller/channels/{id}/audit | Last 100 owner-visible action/version records; no secrets |
| GET/POST /webhooks/messaging/{id} | Merchant-owned Meta challenge/raw HMAC, or Telegram secret header; confirmed tenant binding required before persistence |
| GET/POST /webhooks/messaging/meta/{messenger\|instagram} | Operator shared-app challenge/raw HMAC; exact confirmed external-account routing |
| POST /seller/inbox/{id}/takeover | Prefer explicit enabled boolean; repeated same desired state preserves epoch; resume checks current binding/window and uncertain-send review |
| POST /seller/inbox/{id}/assignment | assigned_to UUID or null; active shop AGENT only; assignment change pauses AI and fences previous work |
| POST /seller/inbox/{id}/read | through_message_id of a loaded inbound message; monotonic shared-shop read cursor, no provider read-receipt claim |
| GET /seller/inbox/{id}/attachments/{id} | Tenant/conversation-bound private bytes, no-store/nosniff, bounded fetch/cache; deleted messages return 410 |

Channel credentials contain access_token plus Telegram webhook_secret (32?256 URL-safe characters), or merchant Meta app_secret/verify_token (32+ characters). Platform mode forbids merchant-supplied app secrets and uses operator secrets. No activation field is accepted. Replies keep UUID Idempotency-Key and exact stored intent. Inbox exposes actual provider delivered/read timestamps separately from acceptance, unread_count, assigned_to, provider edits/deletion and private attachment metadata. Existing history has no inferred read state.

Legacy /seller/shop and /seller/integrations now reject new plaintext provider-token fields without echoing input; existing stored values are retained and never silently imported. Shop creation no longer requires a fabricated TikTok identifier. API credentials never appear in GET responses or URLs.

## Batch 6 session and operations contracts - 2026-11-10

Schema remains **20261109_0006 / 18 model tables**. No revision or existing migration changed. Actual fresh/incremental and synthetic pg_dump/pg_restore checks run in retained disposable databases/schemas; no merchant database migration occurred.

- POST /api/v1/auth/browser-login uses existing login/password/Redis limits, trusted Origin and a host-only HttpOnly Strict cookie; response contains no JWT. Production adds Secure and __Host prefix, requiring HTTPS. Legacy /auth/login Bearer JSON remains compatible.
- POST /auth/browser-exchange requires current DB-authorized Bearer identity and trusted Origin, then sets the original token/expiry cookie. GET /auth/session requires current cookie/DB authorization and returns profile, expires_at, opaque session_id and csrf_token (never JWT). Profile is no-store. Browser headers X-Session-ID and unsafe-request X-CSRF-Token preserve view/CSRF fences; cookie mutations require exact Origin and reject cross-site Fetch Metadata. JWT role/admin/shop claims never authorize.
- POST /auth/logout preserves all-session token_version and automation epoch revocation and clears the browser cookie after commit. POST /auth/browser-clear is exact-Origin local cookie clearing only; it makes no server revocation claim. UI removes legacy localStorage credentials and distinguishes failed global revoke/local logout. Seven-day absolute expiry remains; no refresh or per-device session table was added.
- GET /health or /health/live is liveness. GET /health/ready checks actual Alembic head/pgvector, Redis, private-media access and ARQ heartbeat; failure is 503. GET /internal/metrics requires independent OPS_METRICS_TOKEN >=32 ASCII characters; merchant/admin JWTs are insufficient. Operational reads enumerate authorized control-plane shops then scope each data query, return aggregate counts only, and fail 503 on dependency errors.
- app.ops.backup requires explicit --database-env, creates exclusive custom-format archive + SHA256 manifest, and never logs a DSN/password. restore-disposable accepts only loopback tokoai_payment_test, creates a unique new restore DB and never cleans/drops/stamps existing DBs. Trusted backups, private-media/role snapshots, revocation/key recovery and uncertain-effect reconciliation are required before any separately approved real restore/cutover.

See [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md), [PROVIDER_READINESS.md](PROVIDER_READINESS.md) and [BATCH_6_REPORT.md](BATCH_6_REPORT.md). Payments, stock, current-role/session/policy locks, tenant FKs and provider-disabled manual operations are unchanged.

## Batch 5 reporting and merchant contracts (2026-11-10)

No new schema/revision: head **20261109_0006**, **18 tables**, original migrations/history preserved. Tests verify actual base/head and incremental upgrades in retained UUID test schemas. No application database was migrated.

- GET /seller/analytics requires the active current owner and authorized active shop. Existing total_sales_usd/paid_orders now share read-only receipt reporting with /payments and BI; exact prior settlement predicates remain. New fields include owner-attested bank/COD counts, bank_verified_receipts=0, pending/legacy/uncollected counts, exact AI-assisted receipts/funds and 30 daily_receipts rows using Asia/Phnom_Penh receipt dates. Unattributed is unknown provenance. Conversion rate is NULL without a recorded funnel. tokens_used remains a deprecated alias for the message quota counter; use ai_messages_used/ai_message_limit, never call these model tokens. Any KHR field is a 4,100 display estimate, not a verified rate.
- GET /seller/analytics/payments?skip=0&limit=50 (limit 1–100) returns summary plus real reference/order/amount/received_at/source/ai_assisted receipt records. Only exact current settlement evidence qualifies. Legacy PAID/SHIPPED/OCR VERIFIED strings do not. Shipping/delivery cannot collect COD.
- GET /seller/analytics/business-intelligence uses exact product snapshots and attested receipts; forecasts are estimates. Unknown historical COGS/profit/margin and abandonment reasons are NULL. No 55% fallback or 99-day no-history forecast. Consultant tools reuse this report; model failure is 503, never successful analysis.
- GET /seller/customers returns recorded contacts or NULL, no invented address/carrier. Orders and funds derive from exact tenant-linked User orders/receipts, not old CRM counters. Metrics_source identifies owner attestations; prefix carrier estimates are labeled as such. Staff membership remains scoped.
- GET/POST /seller/integrations expose saved identifiers separately from provider-disabled/unverified capability flags. POST requires an existing shop, current owner/session under owner/shop locks, validates page conflicts and invalidates automation epochs. No synthetic temp shop or successful handshake is invented. Create the named shop through /seller/shop with a real page identifier. That route rechecks the locked session and cannot claim another/unowned legacy shop. Known ownership conflicts remain fail-closed.

Frontend/backend changes should be rolled out together after approved release review. Historical cost defaults and CRM counters remain available for reconciliation; no backfill/merge/financial rewrite was performed. See [BATCH_5_REPORT.md](BATCH_5_REPORT.md).

## Batch 4 C/D contracts (2026-11-10)

Head **20261109_0006** follows preserved 0005; 18 ORM tables. Orders add order_state (PENDING/CONFIRMED/CANCELLED/LEGACY_UNKNOWN); migration defaults old rows to LEGACY_UNKNOWN and retains legacy status and all financial/shipping fields. New Shipment has one row per shop/order; FulfillmentAction has unique shop/UUID command and immutable evidence/result; CODCollection has one row per parcel/order and globally unique carrier/per-parcel receipt reference. Composite FKs bind order, shipment, action and collection to one tenant. Downgrade refuses history deletion.

GET /api/v1/orders/ is bounded/paginated and returns order_status, payment_status, shipment_status, cod_status, carrier_enabled=false and merchant-entered/unverified tracking metadata. Legacy status fields remain compatibility evidence, not payment proof.

POST /api/v1/orders/{id}/fulfillment requires UUID Idempotency-Key and current shop membership/session. Actions: prepare, dispatch (explicit physical handover), deliver (explicit evidence), fail, request_carrier and collect_cod. Only the owner can collect_cod: delivered COD parcel, full exact USD amount, actual funds received and per-parcel reference are mandatory. No partial/FX/batch-remittance contract is inferred. Same command returns its original receipt; changed reuse is 409. New commands cannot replace dispatched/uncertain parcels.

POST /api/v1/orders/{id}/waybill accepts only J&T/VET plus the command header; it records a disabled booking result and returns 503 without tracking/label/dispatch. Unknown mock acknowledgments become review_required; production cannot enable carrier calls. Manual outcomes and financial attestations are explicitly not provider verification.

PATCH cancellation restores only an exact safe reservation once and cancels a prepared/definitely failed parcel atomically. Actual handover, unknown outcomes, settlement, legacy shipping or collected COD block cancellation pending return/refund reconciliation. Analytics counts receipt evidence, never CONFIRMED/SHIPPED alone. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md).


## Batch 4 Sub-batch B - durable messaging contracts (2026-11-09)

Latest head is **20261109_0005**; there are **15 ORM tables**. The new frozen additive migration creates inbound_events, inbound_turns, outbound_messages and delivery_attempts. Inbound uniqueness is (shop_id, channel, buyer_id, provider_event_id); turn/event and turn/conversation composite FKs bind complete tenant/channel/buyer identity. Outbox uniqueness is (shop_id, command_key), with composite conversation identity and message/conversation FKs; attempt uniqueness is (outbound_id, attempt_number) and its FK includes shop_id. Recovery indexes start with tenant. Existing messages are not assumed accepted or copied into the new ledger. Historical raw jobs are marked legacy_review_required and cannot run sales tools.

- POST /api/v1/webhooks/tiktok/ accepts the bounded local normalized TikTok event shape, verifies HMAC over exact bytes, commits ingestion before 200 accepted, and schedules best-effort Redis notification after the response. It returns event_id and duplicate, not a delivery assertion. Unknown bindings 404, invalid signature 401, unsupported body 422, conflicting event identity 409, over 64 KiB 413 and failed persistence 503. This is not a verified official TikTok wire/signature contract; no model work occurs here.
- POST /api/v1/seller/inbox/{conversation_id}/reply requires active current shop membership, nonblank bounded content and UUID Idempotency-Key header. It returns 202 with status, outbox_id, message_id, is_human_takeover, delivery_enabled=false and a disabled-delivery notice. Same identity/content returns the original record; changed content/conversation for that command is 409. Saves and takeover commit together. There is no live send.
- GET /api/v1/seller/inbox and /{conversation_id} expose scoped last-delivery state/error, message delivery metadata (attempts, next_attempt_at, review status, provider ID, delivered=false) and the most recent 20 automation-turn statuses. Sent means provider accepted, not delivered. Legacy submitted remains unverified.
- POST /api/v1/seller/inbox/{conversation_id}/delivery/{outbound_id}/acknowledge requires the current active owner. It records reviewed_by/reviewed_at only for an ambiguous review_required record. State stays review_required, resent=false and delivered=false; staff/foreign tenants cannot acknowledge it. No retry or payment override is provided.
- Resuming AI takeover state returns 409 while any ambiguous outbound record lacks owner review. Policy checks independently block generation/tools in that state, even if a stale writer clears the takeover flag. Recording review does not resume AI; an authorized explicit resume remains required.

Input processing states: pending/processing/completed/retryable/failed/blocked/review_required. Output states: pending/sending/sent/retryable/failed/blocked/review_required. Chat drafts remain draft. Only explicit adapter proof of rejection can schedule automatic retries, at most five attempts; uncertain submission or generation never replays automatically. Production adapter is disabled in code. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for cutover, migration, test evidence and limitations.

## Batch 4 Sub-batch A - schema reconciliation (2026-11-09)

Latest head is **20261109_0004**. The complete chain now provisions the 11 ORM tables on disposable PostgreSQL/pgvector; initial and already-applied-0003 upgrades are tested. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for prerequisites and failure rules.

User.id and Order.user_id remain integers; Customer.id remains UUID. User adds nullable customer_id UUID, unique (id, shop_id), and an FK (customer_id, shop_id, channel, tiktok_open_id) -> Customer(id, shop_id, platform_source, platform_id). Customer adds the supporting unique binding and supported-channel check. A linked user must have a known channel. Checkout/settlement validate and populate only an exact qualified CRM association.

Order adds unique (id, shop_id) and composite FK (user_id, shop_id) -> User(id, shop_id). PaymentTransaction adds (order_id, shop_id) -> Order(id, shop_id). Shop adds supporting (owner_id, id) uniqueness; Conversation binds seller/shop to it and bargain product/seller to Product(id, seller_id). Tenant and channel guards in services are preserved as defense in depth. One-shop-per-owner uniqueness remains.

0004 creates missing payment_transactions/seller_persona_profiles, adds missing voice/CRM/media/bargain/order fields, reconciles JSONB and NUMERIC(10,2), adds missing owner/other model FKs, replaces global product SKU uniqueness with nonunique scoped lookup, and creates cosine HNSW/tenant lookup indexes. Stock is non-null. Product timestamps retain the established UTC-naive model representation; original timestamptz data is retained. Missing historical Customer.last_active_at is nullable and returned as unknown by CRM.

Only unique persisted order-shop evidence can populate an old User.shop_id. Unattributed channels and CRM links stay NULL. UUID order references, ambiguous/orphan buyers, invalid/cross-tenant associations, duplicate owners/customers, required unknown values or money requiring rounding abort. Old bakong_account_id is not assumed to equal bakong_merchant_id. Legacy notes/carrier/update fields remain, as do legacy_total_amount_usd, legacy_delivery_fee_usd, legacy_items_json and legacy_created_at_tz when a conversion occurs. Downgrade refuses to discard security/history guarantees.

No new business API endpoint is introduced. Order/Customer identifiers keep their existing meanings, preventing a client-breaking UUID/integer conversion. Schema tests exercise the real Alembic environment and services, not just Base.metadata.create_all.

## Batch 3 authoritative schema and API contracts (2026-11-09)

Latest changes supersede conflicting batch 2/baseline statements below. See [BATCH_3_REPORT.md](BATCH_3_REPORT.md) for migration limits and test evidence.

- Seller adds non-null token_version=0, ai_enabled=true and automation_version=0. is_active remains account authorization, independent of AI pause. Shop adds is_active=true and unique nullable owner_id (one shop per owner). Shop suspension denies scoped staff/owner operations and all buyer automation.
- Conversation adds nullable shop_id FK/channel, policy_version=0 and unique (shop_id, channel, customer_platform_id). Legacy NULL shop/channel is quarantined. Customer unique identity is (shop_id, platform_source, platform_id). User drops global tiktok_open_id uniqueness for (shop_id, channel, tiktok_open_id); legacy channel remains NULL and cannot settle until reconciled. Message adds is_draft and delivery_status (received/draft/submitted/failed; migrated historical rows are legacy_unknown).
- GET /auth/me returns database role/admin/current membership; claims are display hints only until profile refresh. POST /auth/logout increments token_version and automation_version, revoking all account sessions. Older signed tokens without ver are version 0 and remain bounded by original expiration; they cannot survive revocation. Admin seller status changes increment both versions. PUT /admin/shops/{shop_id}/status with strict boolean is_active requires current platform-admin permission and increments the owner's automation epoch. No owner or staff can reactivate their own suspended account/shop through settings.
- Register/login preserve email/password JSON and access_token/token_type responses. bcrypt work is offloaded; passwords are bounded to 72 bytes/ASCII registration policy. Redis budgets are 60 requests per client IP and 10 per normalized account in five minutes, shared by register/login; HTTP 429 includes Retry-After, Redis failure/timeout returns 503. Only trusted proxy infrastructure may set client IPs.
- Staff invite shop_id is optional; the authenticated owner's single shop is authoritative. Owner configuration/catalog/FAQ/report endpoints reject current AGENT roles even with an old OWNER JWT. Assigned staff may access only their shop's CRM/inbox/orders/images. Payment attestation remains OWNER-only.
- Seller settings accept partial bot_tone/ai_enabled/ai_trust_mode. Legacy is_active in this API is an AI-pause alias, returned alongside ai_enabled and account_active. Conflicting aliases reject. Every settings write increments automation_version. Takeover POST accepts optional enabled for explicit/idempotent desired state; omitted body retains toggle compatibility. Every takeover/manual reply increments conversation.policy_version under owner/shop/conversation locks.
- Inbox returns channel and persisted message is_draft/delivery_status. Manual replies require current membership, set takeover, and report only provider HTTP submission; failed submission returns 502 while takeover/message failure persist. Non-TikTok outbound adapters are unavailable rather than misrouted. Social-comment ingress returns 503 pending verified provider contracts.
- Product image GET remains Bearer-only, private/no-store, nosniff and 404 for missing/foreign assets. The frontend obtains a blob through the configured API origin; it never appends tokens or exposes a storage path. Legacy /static remains 404.
- Revision 20261109_0003 is additive except replacing User's global uniqueness. Duplicate owner/customer identities abort; no history is deleted/merged/backfilled by guessing. It requires reviewed existing tables/columns, is not a full A07 schema repair, and refuses a history-dropping downgrade. Apply only after staging schema/data review; no application migration ran here.

## Batch 2 schema/API rules (2026-11-09)

Order now adds nullable action_key (String 128), request_fingerprint (String 64), non-null stock_released (default false), and uq_orders_shop_action(shop_id, action_key). Existing rows retain NULL keys and are not assigned invented reservation history. New items include inventory_version=1, product_id, normalized variant identity, positive qty and authorized unit_price. No new ORM table was introduced.

20261109_0002 is additive, tested on disposable old-shaped orders preserving rows, and refuses downgrade that would discard business-action history. The initial nine-table versus eleven-model drift is otherwise unresolved. Do not run revisions against an unknown deployed schema. One shop per owner is runtime-enforced in sensitive flows; owner uniqueness/data reconciliation is still pending a separate reviewed migration.

PATCH /orders/{id} now calls change_order_status under current owner/assigned-staff membership and scoped row locks. Allowed transitions: same-state no-op, PENDING COD -> CONFIRMED, unpaid pending/followed-up/confirmed -> CANCELLED only with an exact new reservation and no settled ledger entry. CANCELLED cannot reopen, paid/shipped cannot cancel, and legacy/missing/altered product or variant reservations require reconciliation. Restoration is once-only and deep-copies JSON variants for persisted updates. Fulfillment shares account/shop/order locks with cancellation; existing courier contract/fallback defects remain open.

GET /orders now resolves assigned staff membership instead of using staff subject as owner identity. Persona GET/PUT/ingest requires a current active OWNER and one owned shop; staff cannot inspect/change persona configuration. Product image reads permit only current active owners or assigned staff in that shop, with no public static fallback.

Upload limits: 5 MiB image bytes, 64 KiB multipart overhead, 16 million decoded pixels; JPEG/PNG/WebP content/extension/MIME must agree. Animated or invalid content is rejected, metadata/trailing payload removed, and generated owner/asset UUID paths use exclusive creation. New image URLs require a bearer-authenticated fetch; legacy /static URLs are deliberately no longer served. No legacy files were deleted or silently moved.

New Checkout service uses a trusted server action ID (not an LLM parameter), exact SKU/variant, quantity 1-100, Cambodian phone, address and supported city. Full USD/cent arithmetic is deterministic. List-price mismatch or unvalidated negotiation blocks checkout; no undocumented discount/FX authority is assumed. User/Customer contact and order count update with the reservation in one transaction. Historical globally unique User.tiktok_open_id can still reject a repeated buyer across shops; the transaction rolls back instead of leaking/reusing another tenant's User.

Updated 2026-11-09 after Phase 1 batch 2; baseline `ab7facd` plus working-tree changes. Live/production schema and external contracts were not queried. Concurrency checks used a newly created disposable PostgreSQL/pgvector database, not an existing application database.

## ORM entities

All entities register through `app/models/__init__.py` and inherit `models/base.py:Base`.

| Table / model | Key, ownership, relationships, important fields |
|---|---|
| `sellers` / Seller | UUID; unique email/hash; role OWNER/AGENT, optional `shop_id` FK; superadmin/active, tone/trust, quota and tier |
| `shops` / Shop | UUID; nullable owner FK to sellers; unique non-null TikTok page ID; Facebook page ID, plaintext access tokens, Bakong merchant ID, voice config and escalation JSON |
| `products` / Product | UUID; seller FK; SKU indexed but not ORM-unique, names, price/stock/cost, bargaining config, reorder threshold, JSONB variants, Vector(768) |
| `users` / User | Integer PK; shop FK; globally unique TikTok open ID, phone and address; legacy checkout identity |
| `customers` / Customer | UUID PK; shop FK and platform identity/source; CRM contact, tier, style, JSONB preferences/SKUs, order count/LTV/activity |
| `orders` / Order | Integer PK; shop FK and integer User FK; JSONB items, Numeric(10,2) total/fee, free-string status/method, contact/address, QR/hash, tracking/waybill/provider |
| `conversations` / Conversation | UUID PK; seller FK + customer platform ID; takeover/reason and bargain state/product FK; owns Messages |
| `messages` / Message | UUID PK; conversation FK; free-string role/content, media URL/type, transcription/duration and timestamp |
| `faqs` / FAQ | UUID PK; seller FK; question and answer text |
| `seller_persona_profiles` / SellerPersonaProfile | UUID PK; unique shop FK; summary/hooks/tactics, pacing/modality, raw transcripts, optional Vector(768) |
| `payment_transactions` / PaymentTransaction | UUID PK; shop FK; optional order FK, globally unique bank ref; amounts/bank/sender/slip/raw payload/status |

```mermaid
erDiagram
    SELLER ||--o{ SHOP : owns
    SHOP o|--o{ SELLER : staff_assignment
    SELLER ||--o{ PRODUCT : catalogs
    SELLER ||--o{ FAQ : defines
    SELLER ||--o{ CONVERSATION : manages
    CONVERSATION ||--o{ MESSAGE : contains
    SHOP ||--o{ USER : checkout_identity
    SHOP ||--o{ CUSTOMER : crm_identity
    USER ||--o{ ORDER : places
    SHOP ||--o{ ORDER : receives
    SHOP ||--o| SELLER_PERSONA_PROFILE : has
    SHOP ||--o{ PAYMENT_TRANSACTION : records
    ORDER o|--o{ PAYMENT_TRANSACTION : attributed_to
```

Customer and User have no direct FK relationship. Do not compare `Customer.id` (UUID) with `Order.user_id` (integer). Platform IDs can occur in different tenants; every CRM query must include shop ownership. `User.tiktok_open_id` is globally unique despite shop-scoped lookup, preventing a natural repeated buyer identity across shops. Neither conversation owner/platform nor customer shop/platform has a composite unique constraint. Products and conversations are shared across an owner's shops by current design; the application inconsistently assumes a single shop elsewhere.

Order items produced by active RAG are one object: `{sku, name, qty, unit_price, size, color}`. Tests/older seeds sometimes use `quantity` instead. There is no separate line-item table, negotiated unit-price record, stock movement ledger, or reservation expiry. Persisted status is still a free string. Generic PATCH now accepts only PENDING, CONFIRMED, CANCELLED; PAID requires settlement, SHIPPED requires the booking route. New reservation cancellation is locked/once-only; legacy and paid/shipped cancellation fails closed pending reconciliation/refund policy. COD is a payment method, but dispatch still incorrectly tests it as a status.

## Migration discrepancy

Revisions 20261022_0001 and 20261109_0002 exist. The second only adds order action/reservation fields; the following mismatch table describes the still-incomplete initial v2 schema. An offline comparison captured its `create_table` calls and compared names to registered metadata: **9 migration tables versus 11 ORM tables**.

| Table | Important current fields absent from migration |
|---|---|
| shops | `bakong_merchant_id` (migration instead has `bakong_account_id`), Facebook fields, voice settings, escalation rules |
| users | `shop_id` |
| products | `variants`, cost, negotiation price/free-delivery/step, reorder threshold |
| customers | buyer tier, communication notes, activity timestamp, preferences/SKUs |
| conversations | takeover reason and all bargain fields |
| messages | media type/URL, duration and transcription |
| orders | `khqr_md5` |
| persona/payment tables | Entirely absent |

Other drift includes JSON versus JSONB, order Float versus Numeric, shop owner/page nullability, product SKU uniqueness, and FK/cascade/index differences. No versioned HNSW index exists. `alembic/env.py` uses a synchronous driver derived from settings; importing the models package registers the current metadata, including newer models, despite its older explicit imports.

`recreate_db.py` drops the public schema and seeds a fixed admin account. `create_all` scripts cannot upgrade existing tables. They are not production migration procedures. No migrations were executed by this audit.

## Authentication and authorization

`core/auth.py` creates seven-day HS256 JWTs with seller subject, email, superadmin, role, and optional shop claim. Guards inspect signed claims; `get_current_seller` returns subject only, `get_current_owner` checks OWNER, `get_superadmin` checks admin claim. `get_current_agent` exists but inbox/orders use the subject-only guard. No guard checks current database activity, role changes, or token revocation. Login also ignores suspension.

JWT signing now reads SecretStr `Settings.JWT_SECRET_KEY` from process environment or `.env`, with no signing fallback. Token issuance/verification returns 503 when it is absent or shorter than 32 bytes. The new payment service rechecks current active OWNER role and ownership in the database under locks, independently of stale token role claims. Other guards/login still lack authoritative suspension/revocation enforcement. Registration/invite enforce password complexity, but hashing is synchronous and no login rate limiter is applied. Frontend stores bearer tokens in local storage; the seeded admin/UI problem is still a release blocker.

## Route inventory

All below are prefixed `/api/v1` unless noted. S = signed seller subject; O = OWNER claim; A = superadmin claim. These guards do not prove correct object ownership. Slash aliases are noted where explicitly declared; FastAPI may redirect other slash variations.

| Method/path | Guard | Implementation and response |
|---|---|---|
| POST `/auth/register` | Public | RegisterRequest -> bcrypt Seller -> seller ID/status |
| POST `/auth/login` | Public | LoginRequest -> JWT/token type |
| GET `/auth/me` | S | Seller profile, role and shop ID |
| POST `/auth/invite` | O | Staff creation; missing `uuid` import currently blocks ownership resolution |
| POST `/webhooks/tiktok/` | HMAC | Enqueue bytes; `{status: success, message: Enqueued}`; 30/min/IP |
| POST `/webhooks/bakong/` | Disabled | Always 503, before body parsing or DB access; no verified bank contract |
| POST `/seller/shops/{shop_id}/orders/{order_id}/confirm-payment` | O + current active DB owner + shop ownership | Explicit independent bank-account check attestation; full USD payment, identity/amount matching, unique reference and idempotent atomic settlement |
| POST `/webhooks/social-comments/` | **Public** | Keyword lead capture, CRM/chat write and DM attempt |
| GET/POST `/products` and `/products/` | S | List array / create from untyped JSON or form; create embeds and returns selected fields |
| POST `/products/extract-vision` | Current active OWNER + owned shop | Bounded validated sanitized private image -> generated metadata + authenticated image URL |
| GET `/products/images/{asset_id}` | Current active owner or assigned active staff | Read only that owner tenant image; 404 for foreign asset; private/no-store |
| PATCH/DELETE `/products/{product_id}` | S + seller filter | Partial product update/delete |
| POST `/seller/shop` | S | Upsert Shop from page ID; ownership check for existing linked owner |
| GET/POST `/seller/integrations` | S + owner query | Read/update identifiers; create shop when absent; assumes single shop |
| POST `/seller/shops/{shop_id}/ingest-history` | S + owner filter | Analyze transcripts and persist persona |
| GET/PUT `/seller/shops/{shop_id}/persona` | S + current active OWNER + owned shop | Staff denied, cross-tenant denied, PUT locks ownership through commit |
| GET/PUT `/seller/shops/{shop_id}/voice-settings` | S + owner filter | Store/read voice config; does not implement voice synthesis |
| GET/PUT `/seller/shops/{shop_id}/escalation-rules` | S + owner filter | Store/read rule JSON |
| GET/POST `/seller/settings` | O | Tone/active flag; GET also quota/tier; no trust mode contract |
| POST `/seller/settings/simulate` | O | Real agent run with merchant shop, no isolation; returns reply/shop/input |
| GET/POST `/seller/faqs` | S | List/create FAQ |
| DELETE `/seller/faqs/{faq_id}` | S + seller filter | Delete FAQ |
| GET `/seller/inbox` | S + conversation seller filter | Array of summaries, but all messages eagerly loaded and CRM join unscoped |
| GET `/seller/inbox/{conversation_id}` | S + conversation seller filter | Full thread and CRM; CRM lookup unscoped |
| POST `/seller/inbox/{conversation_id}/takeover` | S + conversation seller filter | Toggle pause, return state/reason |
| POST `/seller/inbox/{conversation_id}/reply` | S + conversation seller filter | Commit reply/takeover, attempt delivery; 20/min/IP |
| GET `/orders/` | S + owner shops | `{data, total}`, skip/limit pagination |
| PATCH `/orders/{order_id}` | S then shop ownership | Only PENDING/CONFIRMED/CANCELLED; direct PAID/SHIPPED rejected. Cancellation is locked/idempotent for recorded reservations; legacy/paid/shipped/changed reservations fail closed |
| POST `/orders/{order_id}/waybill` | S then shop ownership | Non-COD must have full MANUALLY_CONFIRMED ledger record; carrier booking still needs A13 remediation |
| GET `/seller/customers` | S + owner shops | Searchable UI-shaped CRM array (`name`, `carrier`, `landmark`, `ltv`, etc.) |
| GET `/seller/analytics` | S + owner filters | Counts, sales totals, KHR, conversion rate; counts CONFIRMED as sales |
| GET `/seller/analytics/business-intelligence` | S + owner filters | 7-day velocity / 30-day P&L / stock forecasts / drop-off counts |
| POST `/consultant/chat` | S + owner filters | Reply + selected tool name/data; request history currently unused |
| GET `/admin/sellers` | A | All seller overview array |
| POST `/admin/sellers/{seller_id}/toggle-suspend` or `/toggle-status` | A | Toggle activity; self-toggle disallowed, enforcement elsewhere missing |
| GET `/health` (no prefix) | Public | Constant healthy/version; no infrastructure checks |

FastAPI OpenAPI/docs are available through framework defaults. There is no payment-transaction listing endpoint, subscription checkout, OAuth callback, formal refund endpoint, or provider-specific Messenger/Instagram DM ingress/egress.

## Integration contracts and consistency

- TikTok inbound accepts a flat app-specific event envelope; only HMAC/queue behavior is tested. Its outbound client posts text to a hardcoded TikTok URL with shop token/global fallback and logs failures without raising. Provider acceptance is unverified.
- Bank callbacks are disabled and receipt tools acknowledge unverified evidence without financial writes. `services/payments.py` owns the only current PAID transition; the manual owner workflow below is not a provider integration. Callback-supplied conversation IDs are not parsed or trusted.
- Courier adapters use environment credentials if present, then return synthetic success on missing credentials, HTTP errors, or exceptions. No booking or label authenticity was verified.
- Manual payment ledger/order/LTV effects now share one transaction; existing other mutation pipelines still span commits. General `Order` mutations still fetch globally before later ownership checks; the payment service scopes its initial order query by shop and order.
- Broad catches conceal operational failures and sometimes report success. Product duplicate SQL uses `:emb::vector`, which SQLAlchemy parses with bind name `em`, not `emb`; errors are swallowed. Typed validation, bounded pagination, structured delivery outcomes, and consistent rollback/state transitions need work.

## Manual payment confirmation contract (batch 1)

Use Swagger/API with an OWNER bearer token and explicit shop/order IDs. No dashboard button is implemented yet. Body fields:

- `buyer_id`: positive integer **User.id**, matching Order.user_id and User.shop_id (not Customer UUID).
- `merchant_id`: exact currently configured Shop.bakong_merchant_id.
- `amount`: positive finite decimal, at most two decimal places, equal to the full Order.total_amount_usd.
- `currency`: USD only. KHR/partial payments are rejected; no provider-backed FX contract exists.
- `bank_name`, `transaction_reference`: independent bank-account observation; reference is mandatory, immutable and never generated from OCR.
- `funds_received`: strict boolean true; owner explicitly attests funds were independently checked in their merchant account. Unknown fields, including caller-selected chat IDs, are rejected.

Fresh active owner -> owned shop -> shop-scoped locked order -> same-shop User -> shop-scoped matching CRM identity. A missing or ambiguous CRM identity fails closed for reconciliation. Pending KHQR orders (PENDING or PENDING_FOLLOWED_UP) can become PAID. Existing terminal/unbacked PAID records cannot be silently reconciled by this API. COD collection is not implemented here.

Rows are locked in account/shop/order/customer order; the order/customer identity-map state is refreshed. The existing global unique bank_ref_id rejects cross-shop reuse. Exact replay returns the original payment ID with `idempotent: true` and no new LTV/count effect. A changed bank/buyer/order/merchant/currency/amount or competing reference fails with 409; uniqueness conflicts roll back the transaction. Concurrent duplicate and competing-reference cases were checked with real PostgreSQL sessions.

Ledger status is **MANUALLY_CONFIRMED**, with source OWNER_ATTESTATION and confirmer/time/merchant/buyer/currency recorded in raw_payload. It does not assert bank API verification. Default ORM status is now PENDING_VERIFICATION, and legacy OCR-created VERIFIED rows are not accepted as shipment proof. Settlement adds LTV once and leaves total_orders unchanged because checkout already counts placed orders. No fabricated tracking reference or untrusted conversation message is inserted.

The service uses the existing model columns; no migration was applied. A07 remains a release blocker because the historical migration lacks this ledger and other current fields. Existing bad settlements/CRM values were not retroactively changed. Order amounts and CRM/ledger floats need migration reconciliation; the API validates USD cents with Decimal before writing existing columns.
