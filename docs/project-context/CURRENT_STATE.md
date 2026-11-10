# Current state

## Batch 6 current handoff - 2026-11-10 (Asia/Bangkok)

Implemented the available security/infrastructure work; **production release remains blocked**. Baseline is ab7facd5135c25703e65a23340104a99bf6fbcd3 plus preserved unadded to the repository batches 1-5. [BATCH_6_REPORT.md](BATCH_6_REPORT.md) contains the exact starting-hash manifest and check evidence; [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md) and [PROVIDER_READINESS.md](PROVIDER_READINESS.md) govern continuation. No production deployment, merchant migration, live provider call or schema deletion occurred.

- Browser JWTs now live in host-only HttpOnly SameSite=Strict cookies; production requires HTTPS/Secure __Host cookies. Exact Origin plus session-bound CSRF protects cookie mutations. Browser sessions retain authoritative DB status/membership/token-version revocation and absolute expiry; Bearer API compatibility remains. Legacy localStorage exchange removes old tokens without extending expiry. Opaque view IDs preserve private-image/query guards; cross-tab/logout/late-401 races hide stale data. Local-only logout is explicit if server revocation fails.
- Official Node 24.22.2 is still the latest published patch on review; the November 11 HIGH pre-alert has no replacement yet. Every existing pin is retained consistently rather than inventing a version. Backend auditing found 59 entries (including repeated aliases) in five packages; targeted verified updates to Pillow 13.0.0, PyJWT 2.15.1, pyasn1 0.6.5, certifi 2026.10.23 and pip 26.3 reduce installed Python audit to zero. npm audit remains zero. Other Python dependencies are not fully locked.
- Compose now declares health/readiness, private PG/Redis networking, authenticated Redis 7.4.12 AOF/noeviction, secret files, non-root/read-only app containers, persistent private media, rotating safe logs and worker drain/restart settings. Frontend API URL is built in explicitly. Root/backend images agree on Python 3.12. Guarded disposable bootstrap and startup/restart/persistence CI rehearsal are added to the repository; Compose configuration/shell syntax pass. **Docker daemon is unavailable, so container execution and remote CI remain unverified.**
- Added bounded live/ready probes, schema/vector/media/Redis/worker checks, structured privacy-filtered JSON logging and independently authorized aggregate operational metrics. Alert rules/runbooks exist, but no monitoring server, external receiver, schedule or off-site retention was provisioned. Logical backup tooling refuses overwrite; restore rehearsal only creates retained new loopback test DBs after checksum checks. A real migrated synthetic receipt/tenant/uncertain-messaging restore passed.
- Real Redis now runs locally in isolated WSL during validation. Atomic login/debounce tests, a real killed ARQ worker after the PostgreSQL generation checkpoint, and AOF stop/start persistence passed. Recovery stays review-only without generation replay. Linux clean install, typecheck/lint/tests/build/audit now pass, alongside Windows and fixture Chromium checks. This is not Alpine/container/provider evidence.

Validation: **298 backend passes, zero skips** (128 PostgreSQL cases, three real Redis cases with one overlapping PG/ARQ case); 22 frontend unit passes, nine fixture Chromium flows; Windows/Linux TypeScript, zero-warning lint and production builds pass. Full npm and installed Python audits: zero. Syntax: 104 Python files; pip check/head 0006 pass. New/operations scope Ruff passes; broad Ruff retains 110 pre-existing findings. Head 20261109_0006 / 18 tables unchanged. All exact payment/inventory/policy/outbox/fulfillment/tenancy services and original migrations remain byte-identical to this batch's start.

Remaining blockers: unpublished Node HIGH patch; unavailable full Docker/Alpine/remote-CI evidence; verified provider product/wire/idempotency/sandbox contracts and credentials; actual TLS/secrets/monitoring/off-site backup/PITR/media restore/load/cutover rehearsals; full backend dependency lock/image scanning; MFA/recovery/per-device UX and reviewed legacy/returns/refund workflows. No automatic ledger deletion, OCR settlement, sender/carrier enable flag or trust-mode bypass was added. Test schemas/databases/data are retained. Next: patch Node when officially released, then execute disposable container/alert/restore/load rehearsal in an available Docker environment and separately verify approved provider sandboxes.

## Batch 5 implemented — current handoff (2026-11-10, Asia/Bangkok)

Supported frontend dependencies and the requested A12 merchant reliability changes are implemented. Baseline remains ab7facd5135c25703e65a23340104a99bf6fbcd3 plus the preserved uncommitted batches 1–4. Native Gemini/FastAPI/PostgreSQL/Redis, one shop per owner, payment/stock/session/tenant/policy guards, private images, disabled outbox/carrier adapters and migration head 0006 / 18 model tables remain.

- Next 16.4.6, React/DOM 19.3.1, React types 19.3.0, ESLint 10.14.0 and typescript-eslint 8.72.2; Node 24.22.2/npm 11.19.1. Full npm audit: **0 vulnerabilities**, replacing the previous 14 affected package groups. Scoped patched matcher overrides and official Next compatibility adapters retain lint coverage. npm still reports three bundled plugins' older ESLint peer declarations; tests execute their rules. No force fix, advisory exclusion, rule weakening or build suppression.
- Flat ESLint CLI replaces removed next lint; automatic JSX/Next type configuration is updated. CI runs distinct Windows/Linux install/type/lint/test/build/full-audit steps. Docker pins patched Node and runs the same gates. Local verification uses a checksum-verified workspace portable Node; the system installation was not replaced.
- Dashboard, analytics, CRM, payments, integrations, both onboarding routes and settings use recorded APIs with loading/empty/error/denied states. Fake sales/customers/receipts/charts/growth, clipboard/export success claims, quota/verification badges and failed-save advancement are removed. CSV exports create real files and neutralize spreadsheet formulas. Private previews and existing order/reply command IDs remain.
- Reporting uses existing exact owner-attested bank/COD evidence. Receipt dates use Cambodia time; AI-assisted attribution requires the exact shop/channel/buyer generation turn. Unattributed does not mean human. Historical costs/profit/drop-off reasons stay unknown; no 55% COGS is invented. Legacy records and counters are retained, not rewritten. Integration identifiers never imply connectivity; onboarding does not enable providers.

**Evidence:** 284 backend tests passed, including 124 PostgreSQL cases; 2 real-Redis checks skipped. New reporting/consultant and migration rechecks pass. Frontend: 20 regression tests, 8 fixture-only Chromium flows, typecheck, zero-warning lint and Windows Turbopack/standalone build pass. Full audit has zero advisories. Python syntax (90 files), pip check, changed-scope Ruff and head 0006 pass. Broad Ruff still has 112 findings outside the cleaned scope. See [BATCH_5_REPORT.md](BATCH_5_REPORT.md) for exact results, files and limitations.

**Release remains blocked:** Node announced a further HIGH-severity security release for November 11; the patch/CVE details are unavailable on this November 10 review. Patch and revalidate when released; npm audit does not audit Node itself. Real TikTok/bank/carrier contracts, migration/data/restore rehearsal, Redis/container/Linux/remote-CI execution, retention/alerts/load testing, account recovery/MFA and historical reconciliation remain open. No provider was enabled, application/staging/production database migrated or deployment performed. Isolated test schemas are retained.

**Next batch:** apply the announced Node security patch first; then provider-contract/sandbox verification and operational readiness (backup/restore, monitoring, retention and reviewed cutover). Add historical cost/returns/refund workflows through separately reviewed business contracts. Older handoffs below are historical.

## Batch 4 C/D completed — current handoff (2026-11-10, Asia/Bangkok)

C/A13 manual courier/COD correctness and D frontend build recovery are implemented. Earlier A07/A10 and batches 1–3 remain preserved; one shop per owner and the provider-disabled messaging boundary remain mandatory. Baseline is ab7facd5135c25703e65a23340104a99bf6fbcd3 plus the uncommitted working tree. No deployment or application/staging/production migration occurred.

- Head **20261109_0006**, **18 model tables**: independent Order.order_state plus shipments, fulfillment_actions and cod_collections. Historical amounts/status/tracking/labels are retained; old order_state is LEGACY_UNKNOWN. No shipment, receipt or identity is invented.
- No carrier network code remains. Current staff may record manual preparation, actual handover, delivery and problems; only the owner may attest full USD COD funds after delivery. UUID commands, current sessions/membership, row locks and unique parcel/reference bindings prevent duplicate shipments, credit and stock restoration. Dispatch/delivery leave COD uncollected. Unknown/legacy/in-transit outcomes require reconciliation; returns/refunds are not invented.
- Orders and Payments show independent receipt/shipment facts, merchant-entered tracking and disabled carrier state. Payments no longer fabricates records or counts KHQR/shipped orders as paid. Revenue uses actual attestation evidence. ProductImage and inbox command helpers remain unchanged; browser tests prove header-authenticated blobs, missing-image handling and one saved reply after a double click.
- npm ci repaired incomplete dependencies/native Windows SWC. Next/eslint-config-next are 14.2.35, explicit TypeScript ESLint packages 8.70.0; Node .nvmrc is 24.12.0. Source types, errors, hook dependencies, imports and JSX were fixed. Build type/lint suppression is removed. CI/Docker use the lockfile; CI now checks Windows/Linux and fails on high-severity advisories.

**Evidence:** 266 backend tests passed (111 real PostgreSQL cases), 2 Redis skips; 13 frontend regressions and 3 fixture-only Chromium flows passed. TypeScript, lint (zero warnings/errors), native Windows production build/standalone serving, 87 Python syntax checks, pip check and head 0006 passed. The report records the final targeted recheck separately.

**Launch is blocked:** npm audit reports **14 advisories: 1 critical, 6 high, 7 moderate**, including unsupported Next 14. CI's audit gate intentionally fails; no forced major upgrade was applied. Repository-wide Ruff has **128 existing findings** outside the cleaned C scope. Docker daemon/Redis are unavailable locally; Linux/remote CI results are not claimed. Real TikTok/bank/carrier contracts, backup/migration rehearsal, retention/alerts and remaining A12 demo/false UI states are still open.

Next batch: supported Next/React/tooling and dependency-audit remediation first, then A12 truthful dashboards/CRM/integration states and launch operations/provider verification. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for exact files, checks, prerequisites and limits. New sections supersede historical handoffs below.


## Batch 4, Sub-batch B - current handoff (2026-11-09)

**A10 durable messaging is implemented within the explicitly approved provider-disabled boundary.** A07 remains complete. Native Gemini/FastAPI/PostgreSQL/Redis, one shop per owner and all batches 1-3 payment/tenant/media/inventory/session/policy safeguards remain. Commit baseline remains ab7facd5135c25703e65a23340104a99bf6fbcd3 plus uncommitted work. This section supersedes the historical A10 approval request below: the user approved a provider-disabled, mock-tested outbox with manual review of ambiguous submissions.

- PostgreSQL commits a bounded, normalized, signed inbound event before HTTP acknowledgment. A tenant/channel/buyer/provider-event unique key handles concurrent retries; changed content for the same identity is rejected. Redis SET NX EX 86400 and ARQ are wake-up hints; Redis loss cannot erase the durable event or prove completion.
- Immutable input turns persist event membership, stable business action IDs, quota reservations, run claims and leases. A per-buyer PostgreSQL advisory lock serializes workers. Before-generation failures can retry with bounded backoff; interruption after generation starts requires review instead of replaying tools. Old raw queue jobs with unknown prior effects are quarantined before STT/model/tools.
- Draft/output creation and turn completion commit together. Eligible replies create an outbox and pending chat message atomically. Separate claimed attempts enforce current owner/shop/staff permissions, session and policy epochs, takeover and FAQ validity again under locks through submission. Only a verified adapter rejection proving no submission can retry (maximum five attempts, backoff/jitter). Timeout, missing acknowledgment and expired sending leases require owner review, never automatic resend.
- The production adapter is unconditionally disabled; no HTTP provider implementation or environment switch enables it. Mock acceptance requires a provider message ID and means provider acceptance only, never delivered/read. Inbox API/UI show pending, retry, blocked, failed, disabled and uncertain states. Human replies require a UUID Idempotency-Key; double clicks/lost HTTP responses reuse it. Owner acknowledgment records review without resending or claiming delivery.
- Alembic head **20261109_0005**, **15 ORM tables**. The additive frozen migration adds four durable messaging tables, tenant/conversation/message keys and recovery indexes; historical messages are unchanged and never backfilled as accepted. A07 fresh/incremental/negative reconciliation tests continue through the new head.

Validation: **238 backend tests pass, including 93 PostgreSQL cases; 2 optional Redis tests skip locally.** All 10 frontend image/session/reply tests pass. Python syntax/dependency checks and head 0005 pass. Global Ruff 0.9.2 passes the 19-file changed runtime/new-test scope; the broad app/tests/alembic scan reports 139 existing module/fixture/test-pattern findings. Frontend type/lint/build still fail separately on the D blockers. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for exact scope, errors and the 39-file B manifest. No live provider, application database, production/staging migration, dependency install, schema drop or deployment was used. Disposable PostgreSQL schemas are retained; the dedicated test server is stopped at handoff.

**Resume Sub-batch C (A13 courier/COD), then D (frontend build recovery).** Keep the live sender disabled until the official inbound wire, signature, acknowledgment, retry, idempotency and delivery contracts are verified and tested. Deployment requires reviewed migration/backup/maintenance, draining old workers and reviewing pre-ledger events/effects with automation paused. Deduplication cannot retroactively prove the outcome of pre-ledger HTTP retries. Latency targets require real load measurement. Retention/alerting and broader production operations remain release work.

## Batch 4, Sub-batch A - historical handoff (2026-11-09)

**Historical A07 approval pause (resolved):** the provider contract could not be verified, so implementation paused as required. The user subsequently approved provider-disabled/mock-tested A10 with manual review of ambiguous submissions. Current B implementation and remaining provider limits are documented above and in BATCH_4_REPORT.md.

**A07 schema reconciliation implemented; Batch 4 is not complete.** The next work is Sub-batch B (A10 durable messaging), then C (A13 courier/COD) and D (frontend dependency/build recovery), in that order. Preserve all batches 1-3 security controls. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for exact files, checks and deployment prerequisites.

- Alembic now reaches head **20261109_0004** from an empty schema, the real original 0001 schema, and an already-applied 0003 ORM schema. All 11 tables, required columns, types, tenant constraints and indexes are reconciled. Fresh/current-upgrade metadata comparisons have no unexplained type/nullability/index/FK differences; retained historical source columns are intentional extras.
- Revision 0003 has a narrowly scoped additive compatibility fix: create nullable users.shop_id only when absent in the real initial schema, plus duplicate-owner/CRM preflight diagnostics. The revision graph is unchanged. Existing 0003 databases advance through 0004.
- Order.user_id stays integer User identity. Nullable User.customer_id is an explicit UUID CRM association enforced against the exact shop/channel/platform identity. New checkout and manual settlement establish/validate that link. Composite FKs prohibit cross-tenant orders, payments, conversations and bargain-product associations.
- Legacy User shop attribution is inferred only from an existing order relation identifying exactly one shop; no-order/multi-shop ambiguity aborts. Unknown channels remain NULL and cannot establish a CRM link. Original money, JSON items, timezone-aware product timestamps, merchant account text and CRM notes are retained; money conversion rejects rounding or invalid values. Missing historical activity stays NULL and the CRM API reports unknown.
- Missing payment/persona tables, JSONB/numeric fields, voice/CRM/media fields, owner FK, scoped lookup indexes and pgvector cosine HNSW index are supplied by the frozen migration snapshot. Global product SKU uniqueness is removed; existing tenant-ambiguity rejection remains unchanged.

**Verification:** full backend run **210 passed, 1 optional Redis test skipped**, including **66 PostgreSQL cases**, 45 known deprecation warnings. Eleven new migration/identity cases cover the real chain, rollback, constraints and migrated commerce services. Final targeted migration checks are recorded in the report. Python syntax: 87 files; pip check passes; single Alembic head 0004. Six private-image/Axios/SSR tests pass. Frontend type/lint/build failures were reproduced and remain for Sub-batch D. No frontend source/dependencies were changed in A.

No staging/production/application migration, provider call, destructive recreation, schema drop or deployment was performed. Tests used only generated schemas in the dedicated localhost test database with TOKOAI_KEEP_TEST_SCHEMAS=1; schemas remain for inspection. Full release remains blocked by data review/deployment rehearsal and A10/A13/frontend/operational gaps.

## Phase 1 batch 3 ? latest handoff (2026-11-09)

Batch 3 implements A05 authentication hardening, A08 tenant/channel isolation, A09 automation policy enforcement and the private product-image UI adapter. All prior payment, upload, checkout and stock-restoration safeguards remain. This section supersedes older batch status below. See [BATCH_3_REPORT.md](BATCH_3_REPORT.md) for the exact file manifest, validation results and deployment requirements.

- Authentication checks current active Seller records, current role/admin flags and staff membership on every protected request. Separate auth sessions preserve transaction ownership in payment/checkout services. Logout revokes all account sessions; suspension invalidates sessions and automation epochs. HS256 identity/expiration checks and startup signing configuration validation fail closed. Registration/login share Redis IP/account budgets; Redis failure denies login rather than disabling protection.
- Owner configuration/catalog/report APIs require current owner permissions; assigned staff may use their shop's inbox, CRM, orders and private images. Staff invitation now resolves the owned shop when omitted. Owner self-service AI pause cannot suspend/reactivate an account. Explicit Shop.is_active suspension is enforced independently; admin-only PUT /admin/shops/{id}/status changes it and invalidates in-flight automation.
- Shop/channel/buyer qualify Conversation, Customer and checkout User identities. CRM enrichment and settlement updates stay in that identity. TikTok workers resolve only the signed channel's unique page binding; no global/UUID/Facebook fallback. Unverified social-comment ingestion and unsafe legacy follow-up jobs are disabled.
- CAUTIOUS creates text drafts; BALANCED auto-submits only an exact, unambiguous current stored FAQ answer and drafts everything else; AUTOPILOT enables existing validated sales tools. No mode verifies payments or books shipping. Pause, takeover, suspension and epoch changes stop later tool/send execution. Quota reservation precedes STT. Drafts/failed replies do not enter buyer memory. Actual provider/model requests already submitted cannot be recalled.
- New private-image URLs load through authenticated Axios blob fetches in catalog, draft previews, dashboard thumbnails and onboarding. No URL JWT, private path exposure or public directory mount. Missing/expired images use an accessible placeholder. UI session/profile and owner navigation reflect /auth/me; logout clears private previews immediately.

**Validation:** 198 backend tests passed (55 real PostgreSQL/pgvector cases), one optional Redis test skipped locally, 44 known deprecation warnings. Six frontend image/Axios/SSR tests pass. Python syntax (85 files), pip check and single Alembic head 20261109_0003 pass. Ruff is unavailable. Frontend type/lint/build still fail for the exact pre-existing errors recorded in the report. No live application database/provider was used; the disposable test server is stopped at handoff.

**Deployment is still blocked:** reconcile full A07 migration drift and review legacy identities/duplicate owners before applying revision 20261109_0003. NULL legacy channels are quarantined, never guessed. Queue durability/exactly-once delivery, real messaging/bank/carrier contracts, production operations, complete merchant quote/business-action approvals, and unrelated frontend build/type/lint failures remain. Read the report before continuing; no live application database was migrated.

**Updated:** 2026-11-09, Asia/Bangkok, Phase 1 batch 2. Commit baseline remains ab7facd5135c25703e65a23340104a99bf6fbcd3 plus the preserved uncommitted audit/payment work and this implementation. No commit/deployment was performed.

## Completed in this batch

- **A03:** core/tenancy.py checks current active account, OWNER versus assigned AGENT, owned shop and one-shop ambiguity. Persona GET/PUT/ingest is active-owner-only; staff cannot inspect or alter configuration. Cross-tenant/stale-role/owner tests use HTTP and real PostgreSQL.
- **A04:** new product images validate MIME/extension/content, 5 MiB bytes, 64 KiB multipart overhead, 16M pixels, non-animation and pixels-only re-encoding. Owner/asset UUID paths are private and exclusively created, outside source/static; client names never choose a storage target. Owner/assigned-staff authenticated reads only. Legacy /static serving is removed, with no old file deletion.
- **Remote media:** shared image/STT fetcher is default-deny until MEDIA_ALLOWED_HOSTS is explicitly configured. HTTPS/443 only; private/reserved DNS results, credentials, local paths, proxies, redirects and compressed responses rejected; validated public IP is pinned while original TLS hostname/Host is preserved. Responses stream within byte/type limits; local file reads are removed.
- **A06:** deterministic services/orders.py replaces inline/fuzzy checkout. Strict quantity 1-100, exact SKU/unique variant, parent+variant stock, required valid phone/address/city, Decimal price/fee and current active/AUTOPILOT/unpaused checks precede a shared reservation/order/contact/CRM transaction.
- **Idempotency:** worker derives trusted action_id from sorted message IDs; models cannot provide it. Unique shop/action plus request fingerprint prevents repeat/altered actions. Simulator/direct calls without an event ID cannot create orders; cancelled actions cannot reserve again. Failed tools return deterministic Khmer non-success wording.
- **A12/new reservations:** locked cancellation uses immutable product/variant snapshots and stock_released, never SKU/name guessing. Same cancellation is idempotent; CANCELLED cannot reopen; paid/shipped/settled/legacy/changed/missing reservations fail closed. Order list/actions resolve assigned staff membership. Fulfillment shares account/shop/order locks with cancellation.
- **QR:** checkout passes explicit tenant merchant/name, removes fake payload fallback, checks UTF-8 TLV byte limits and CRC. Bank acceptance/QR-image delivery remains unverified.
- **Migration:** additive 20261109_0002 adds nullable action_key/request_fingerprint, stock_released and unique shop/action. Disposable upgrade test preserves original order rows. No live migration, schema recreation or legacy inventory backfill occurred; downgrade refuses to discard action history.

## Preserved prior work

Bank callbacks remain disabled (503), model receipts cannot settle, owner manual USD attestation remains centralized/idempotent, legacy OCR VERIFIED rows cannot authorize non-COD fulfillment, direct PAID/SHIPPED PATCH is rejected, and JWT signing still has no fallback. All prior payment/signing regressions pass. No completed work was reverted.

**Confirmed policy: one shop per owner.** Do not ask again. Sensitive runtime ownership ambiguity fails closed; database uniqueness still needs reviewed existing-data reconciliation. No shops were deleted/merged.

## Validation

- **144 backend tests passed**, including **24 real PostgreSQL/pgvector cases**; 21 dependency/datetime deprecation warnings. New coverage includes exact/ambiguous/foreign SKU and variant, malformed quantities/prices/contacts, paused/trust/suspended policies, repeated/competing order actions, concurrent stock depletion and cancellation, settlement-versus-cancellation, profile roles/ownership, image traversal/overwrite/content/size/pixel limits, private reads, URL/DNS/redirect/pinning/size safety and agent delegation.
- Tested on the isolated localhost:55439 PostgreSQL 17.7/pgvector cluster created for prior payment tests, using only fresh per-test schemas in tokoai_payment_test. Fixtures remove only those schemas. Server is stopped at handoff; generated ignored cluster files remain under .venv/payment-postgres-tests-*.
- No existing application database, real bank/customer, messaging provider, courier or model provider was contacted. No dependency installed or production/app migration executed.
- **76 Python files parse**, pip check passes, Alembic reports **20261109_0002** as single head. Ruff unavailable.
- Frontend validation separately: TypeScript still fails (undefined Orders Input plus installed dependency declarations), lint fails to load installed TypeScript ESLint plugin, build fails on invalid installed Windows SWC binary. No frontend source/config changed.
- Whitespace/context-link/common-secret-pattern checks are completed before handoff. CI's existing disposable pgvector/Postgres 16 configuration will run the new cases; no remote CI execution is claimed.

## Compatibility and deployment requirements

- New Order fields require the reviewed additive migration before deployment to a known compatible schema. The original v2 drift remains: initial migration has nine tables while current ORM has eleven and additional columns. The new revision is not a full repair or proof that fresh Alembic installation works.
- Existing orders without exact reservation snapshots are not auto-restocked. Paid/refund/changed-variant cases require explicit reconciliation. Historical false payments/CRM metrics were not changed. Old global User uniqueness and absent customer/conversation composite constraints still require data-safe migration.
- Private /api/v1/products/images/{asset_id} reads require bearer authentication; current frontend img tags need a later authenticated-image adapter. Legacy /static URLs deliberately return 404; files remain for reviewed migration/reconciliation.
- UPLOAD_ROOT defaults to ignored var/media. Configure durable private storage for deployment. MEDIA_ALLOWED_HOSTS defaults to an empty JSON list; remote images/STT are disabled until approved CDN hosts are configured. Do not weaken checks to enable demos.
- Automatic checkout requires current AUTOPILOT and an unpaused conversation. BALANCED/CAUTIOUS need a future approval workflow. Unvalidated negotiated prices block checkout instead of silently charging list price; accepted quote/expiry/refund policy is not invented.

## Exact files changed in batch 2

Runtime/config:
- .gitignore
- .dockerignore
- app/config.py
- app/core/tenancy.py (new)
- app/services/media.py (new)
- app/services/orders.py (new)
- app/api/v1/seller.py
- app/api/v1/products.py
- app/api/v1/orders.py
- app/agent/rag.py
- app/agent/tools/khqr_generator.py
- app/services/voice_service.py
- app/models/order.py
- app/main.py
- app/worker/tasks.py
- alembic/versions/20261109_0002_order_actions.py (new)

Tests:
- tests/test_orders.py (new)
- tests/test_orders_postgres.py (new)
- tests/test_security_media.py (new)
- tests/test_checkout_agent.py (new)
- tests/test_khqr.py

All ten docs/project-context documents updated: CONTEXT_INDEX.md, CURRENT_STATE.md, TECHNICAL_AUDIT.md, PROJECT_OVERVIEW.md, ARCHITECTURE.md, AI_AGENT_WORKFLOW.md, DATABASE_AND_API.md, FEATURES_AND_STATUS.md, DEVELOPMENT_GUIDELINES.md, CODEBASE_MAP.md. AGENTS.md, prior payment service/API/tests, JWT changes, CI service and .env.example work from batch 1 were preserved rather than reimplemented.

## Remaining release blockers and next batch

Phase 1 and production readiness remain incomplete. Priority next: **A05 remaining authentication/account hardening** (seeded admin defaults, authoritative global suspension/role/session enforcement and login abuse controls), then **A08/A09** inbox CRM/identity and pre-AI/global takeover/trust checks. Review public comment ingestion, cron attribution, message delivery/retries, simulator isolation, true courier success and truthful operational UI. Complete A07 migrations on known staging before deployment.

A03/A04/A06 and safe new-reservation cancellation have code/regression evidence, not live acceptance. A11/A16/A20 are improved as described; bank contracts, QR-image delivery, full simulator policy and operational media/provider acceptance remain unresolved. Complete approved negotiation/draft/refund paths later. Existing frontend failures are explicitly separate blockers, not hidden by test/build settings.

Batch 2 storage note: .dockerignore excludes both var/media and legacy app/static/uploads so private images are not embedded in build contexts. Custom UPLOAD_ROOT locations must also stay outside build contexts or be explicitly excluded. The fetcher explicitly rejects multicast/NAT64 ranges as well as non-public addresses; tests cover these despite is_global classifications.
