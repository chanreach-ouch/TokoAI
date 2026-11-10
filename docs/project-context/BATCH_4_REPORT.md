# Batch 4 report - A, B, C and D implementation completed

## Current C/D handoff — 2026-11-10 (Asia/Bangkok)

**C/A13 manual courier/COD correctness and D frontend recovery are implemented and functionally verified. Launch is not approved.** A07 schema reconciliation, A10 durable provider-disabled messaging, all batches 1–3 safeguards and one shop per owner are preserved. Baseline remains ab7facd5135c25703e65a23340104a99bf6fbcd3 plus uncommitted work; no commit, deployment or application/staging/production migration occurred. This section supersedes historical pending C/D and frontend-failure statements below.

### C: actual parcel and funds records

- integrations/logistics.py no longer reads live credentials, calls assumed carrier endpoints, derives tracking IDs from hashes, invents hubs/labels/contacts or turns failures into success. Only DisabledCarrierAdapter is available in production. Legacy direct booking helpers refuse to send. Mock acceptance without a verified contract is ambiguous, not a shipment.
- services/fulfillment.py owns explicit manual preparation, actual physical handover, evidence-backed delivery, operational failure and COD receipt. Current active assigned staff may record logistics; current active owners alone attest actual receipt of full exact USD COD funds after delivery. Human work remains possible while AI is paused; suspension and revoked sessions still deny actions.
- Order.order_state is independent of shipment and financial facts. Dispatch/delivery never marks COD paid or credits CRM. A unique COD collection credits the exact tenant/channel customer once, using the actual delivered parcel and per-parcel receipt reference. No partial collection, batch remittance, FX, refund or bank/carrier-verification contract is invented.
- UUID Idempotency-Key, request fingerprints, current permission/session checks, owner -> actor -> shop -> order locks and tenant-composite database keys prevent duplicate parcels, altered command reuse and duplicate funds/CRM credit. Same commands return their recorded receipt. One parcel per order and globally unique carrier/collection references reject cross-shop reuse without leaking another shop's records.
- Checkout remains the stock reservation authority. Fulfillment never decrements/restores inventory. Cancellation restores only an exact reservation once, and atomically cancels an undispatched prepared/definitely failed parcel. In-transit, settled, collected, ambiguous or legacy shipping requires return/refund/reconciliation instead of unsafe release or silent rebooking.
- Legacy /waybill requires a bounded provider enum and command ID, persists disabled failure and returns 503 without tracking/label/dispatch. Unknown mock outcomes enter REVIEW_REQUIRED and cannot be blindly retried. The production API cannot inject a live adapter; future real submission needs a verified contract and durable pre-I/O booking claims, not reuse of a mock as crash-safety proof.
- Orders exposes separate order/payment/shipment/COD states, actual contact/item/quantity, merchant-entered tracking, honest failures, manual controls and pagination. Payments no longer fabricates records on empty/error responses or counts a KHQR method/shipped COD as paid. It uses owner receipt facts, labels attestation honestly and keeps estimated KHR separate from authoritative USD. Backend revenue likewise uses evidence rather than CONFIRMED/SHIPPED alone. Other pre-existing A12 demo/false states are not claimed fixed.

### Migration 0006

Head **20261109_0006** follows unchanged **0005** and provisions **18 model tables**. Frozen additive DDL creates shipments, fulfillment_actions and cod_collections, supporting tenant/reference/idempotency constraints/indexes, and Order.order_state. Existing order_state defaults to LEGACY_UNKNOWN. Original order status, amounts, tracking, labels and financial records are retained exactly; no historical parcel or COD receipt is inferred. A five-second lock timeout bounds acquisition. Downgrade refuses history deletion.

Actual Alembic base/head, initial and already-applied upgrades continue to pass through 0006. A specific 0005/head fixture retains a historical SHIPPED row/tracking URL and creates zero invented shipments/collections. Fixtures alter only their own fresh empty tables/columns to emulate historical shapes, retain generated schemas with TOKOAI_KEEP_TEST_SCHEMAS=1, and never access an application database. Unknown deployed data still needs reviewed backups, restoration rehearsal, maintenance/drained writers and operator-approved reconciliation before any separately authorized migration.

### D: reproducible frontend validation

The existing dependency installation was incomplete: Recharts/Base UI/plugin files were missing and Windows SWC failed to load. The old generated tree was preserved under ignored .venv/frontend-dependencies-before-batch4. A clean **npm ci --include=dev --include=optional** from the committed lockfile installed the real dependencies/native binding; no generated package file was manually patched. Node .nvmrc is 24.12.0 and npm's baseline is 11.6.2. Next/eslint-config-next are patched within the existing 14 line to **14.2.35**; explicit TypeScript ESLint parser/plugin are **8.70.0**.

Undefined Orders Input, data/control/event types, nullable access, error narrowing, unused bindings/imports, JSX escaping and hook dependencies were fixed in source. Inter, Kantumruy Pro, the existing framework/layout/tokens and legitimate login flows remain. Source cleanup mistakes in catch bindings/UTF-8 handling were corrected before passing checks. Inbox has an accessible Save reply control and truthful Save draft reply label; per-session command IDs and delivery-state visibility remain. ProductImage/private-media and manual-reply helpers are byte-for-byte unchanged from the C/D baseline.

Existing Next type/lint build suppression was removed only after source checks passed. Native Windows build compiles, type/lint checks and prerenders all 21 generated pages; the actual standalone server was served on loopback with public/static assets and tested in isolated Chromium. CI and Docker use npm ci, committed lockfile and Node version; CI now covers Windows/Linux type/lint/tests/build and **npm audit --audit-level=high**. There is no allow-failure security bypass. Remote CI and Linux/Docker execution were not performed locally.

### Current validation

| Check | Result |
|---|---|
| Full backend tests/ | **266 passed, 2 skipped**, 99 known dependency/datetime warnings, 174.26 seconds |
| Real PostgreSQL/pgvector cases included | **111 passed**, including **17 new fulfillment cases** and **13 full reconciliation cases** |
| C regression coverage | Invalid evidence, COD phase separation/collection, exact amount/reference, duplicate commands/credit, cross-shop references/access, staff/owner/suspension, disabled/failing/ambiguous bookings, concurrent prepare/dispatch/cancel/collection and evidence-based revenue |
| Final scoped recheck after lint-only cleanup | **42 passed**, 37 known warnings, 56.70 seconds; readiness checked after the interrupted session recovered |
| Python syntax/dependencies | **87 app/alembic/tests files parse**; pip check: No broken requirements found |
| Alembic | Single head **20261109_0006**, actual fresh/incremental/legacy-preservation tests included |
| Scoped Ruff | Changed C implementation/tests pass; repository-wide scan **fails with 128 existing findings** in unrelated modules/older test patterns |
| Frontend TypeScript | **Pass**, npm run typecheck; no build-error suppression |
| Frontend lint | **Pass, zero warnings/errors**, npm run lint; rules were not disabled to pass |
| Frontend production build | **Pass on Windows**, Next 14.2.35/native SWC, full type/lint/prerender/trace stages; standalone serving verified |
| Frontend Node/Axios/SSR regressions | **13 passed**: image/session 6, manual reply 4, fulfillment 3 |
| Real Chromium flows against standalone | **3 passed**: manual parcel/COD phases, one saved inbox command after double click, private authenticated blob + safe missing image. All API replies are fixtures; foreign requests blocked; no live backend/provider used |
| Desktop/mobile inspection | Captures inspected under ignored .venv/batch4-browser; existing layouts preserved |
| Real Redis | **2 skipped locally**: no local executable; Docker daemon pipe absent. CI service remains configured; no real Redis/remote CI success invented |
| Dependency security audit | **FAIL: 14 advisories — critical 1, high 6, moderate 7**. CI now exposes this release blocker |

The first C run found one unqualified test-buyer lookup; its channel qualification was corrected and the subsequent full suite passed. The first browser pass found a selector mismatch and an unlabeled inbox control; corrected source/selectors then all three flows passed. A turn transition interrupted the last scoped recheck and stopped background services; one premature retry encountered test-database startup/recovery (10 unit passes/32 fixture setup errors). That attempt is not treated as passing evidence; after readiness was verified, the scoped retry passed all 42 cases. Test data/schemas remain retained; no real merchant records were involved. The dedicated test database is stopped at handoff.

### Remaining release risks and deployment prerequisites

**Dependency security is a hard launch blocker.** npm audit identifies critical Next risk and other high/moderate advisories. Next 14 is outside the current [Next.js support policy](https://nextjs.org/support-policy); the applied 14-line patch follows the [official security update](https://nextjs.org/blog/security-update-2025-12-11) but does not establish present security. A supported Next/React/tooling migration and transitive advisory remediation are required before launch. No forced major upgrade or audit suppression was used. The new CI audit gate is expected to fail until this is resolved.

No live messaging, bank or carrier behavior/acceptance is verified. Keep all provider-disabled boundaries and quarantined callbacks/comments/follow-ups. Manual receipt evidence is owner attestation, not bank verification. Uncertain shipments/legacy records and returns/refunds still need a reviewed operator workflow. Real Redis, Linux/container/remote CI, load/SLA, restoration, retention, alerts, account recovery/MFA and remaining A12 demo/false UI states are not established by these tests.

Before an approved rollout, back up/rehearse restoration, review actual revision/data and legacy shipping/identity conflicts, drain old writers, apply reviewed migrations in the maintenance plan, and retain source/history. Configure the frontend's approved HTTPS API origin at build time and private durable image storage; the local validation build used loopback fixture traffic. No staging/production migration or deployment is authorized by these checks.

**Recommended next batch:** supported Next/React/lint/runtime dependency upgrade with the audit gate passing; then remove remaining A12 fabricated operational/dashboard/CRM/integration states and complete launch monitoring, backup/restore and provider-contract/sandbox verification. Keep the current architecture and all financial/tenant/automation guards.

## Exact files changed in C/D

60 paths, computed against the saved C/D starting hashes; earlier A/B and other unrelated dirty paths were preserved.

- [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
- [AGENTS.md](../../AGENTS.md)
- [Dockerfile.frontend](../../Dockerfile.frontend)
- [alembic/README](../../alembic/README)
- [alembic/versions/20261109_0006_fulfillment.py](../../alembic/versions/20261109_0006_fulfillment.py)
- [app/api/v1/analytics.py](../../app/api/v1/analytics.py)
- [app/api/v1/orders.py](../../app/api/v1/orders.py)
- [app/core/tenancy.py](../../app/core/tenancy.py)
- [app/integrations/logistics.py](../../app/integrations/logistics.py)
- [app/models/__init__.py](../../app/models/__init__.py)
- [app/models/fulfillment.py](../../app/models/fulfillment.py)
- [app/models/order.py](../../app/models/order.py)
- [app/services/fulfillment.py](../../app/services/fulfillment.py)
- [app/services/orders.py](../../app/services/orders.py)
- [docs/project-context/AI_AGENT_WORKFLOW.md](../../docs/project-context/AI_AGENT_WORKFLOW.md)
- [docs/project-context/ARCHITECTURE.md](../../docs/project-context/ARCHITECTURE.md)
- [docs/project-context/BATCH_4_REPORT.md](../../docs/project-context/BATCH_4_REPORT.md)
- [docs/project-context/CODEBASE_MAP.md](../../docs/project-context/CODEBASE_MAP.md)
- [docs/project-context/CONTEXT_INDEX.md](../../docs/project-context/CONTEXT_INDEX.md)
- [docs/project-context/CURRENT_STATE.md](../../docs/project-context/CURRENT_STATE.md)
- [docs/project-context/DATABASE_AND_API.md](../../docs/project-context/DATABASE_AND_API.md)
- [docs/project-context/DEVELOPMENT_GUIDELINES.md](../../docs/project-context/DEVELOPMENT_GUIDELINES.md)
- [docs/project-context/FEATURES_AND_STATUS.md](../../docs/project-context/FEATURES_AND_STATUS.md)
- [docs/project-context/PROJECT_OVERVIEW.md](../../docs/project-context/PROJECT_OVERVIEW.md)
- [docs/project-context/TECHNICAL_AUDIT.md](../../docs/project-context/TECHNICAL_AUDIT.md)
- [frontend/.nvmrc](../../frontend/.nvmrc)
- [frontend/next.config.mjs](../../frontend/next.config.mjs)
- [frontend/package-lock.json](../../frontend/package-lock.json)
- [frontend/package.json](../../frontend/package.json)
- [frontend/src/app/dashboard/admin/page.tsx](../../frontend/src/app/dashboard/admin/page.tsx)
- [frontend/src/app/dashboard/ai-setup/page.tsx](../../frontend/src/app/dashboard/ai-setup/page.tsx)
- [frontend/src/app/dashboard/analytics/page.tsx](../../frontend/src/app/dashboard/analytics/page.tsx)
- [frontend/src/app/dashboard/consultant/page.tsx](../../frontend/src/app/dashboard/consultant/page.tsx)
- [frontend/src/app/dashboard/customers/page.tsx](../../frontend/src/app/dashboard/customers/page.tsx)
- [frontend/src/app/dashboard/inbox/page.tsx](../../frontend/src/app/dashboard/inbox/page.tsx)
- [frontend/src/app/dashboard/integrations/page.tsx](../../frontend/src/app/dashboard/integrations/page.tsx)
- [frontend/src/app/dashboard/knowledge-base/page.tsx](../../frontend/src/app/dashboard/knowledge-base/page.tsx)
- [frontend/src/app/dashboard/layout.tsx](../../frontend/src/app/dashboard/layout.tsx)
- [frontend/src/app/dashboard/onboarding/page.tsx](../../frontend/src/app/dashboard/onboarding/page.tsx)
- [frontend/src/app/dashboard/orders/page.tsx](../../frontend/src/app/dashboard/orders/page.tsx)
- [frontend/src/app/dashboard/page.tsx](../../frontend/src/app/dashboard/page.tsx)
- [frontend/src/app/dashboard/payments/page.tsx](../../frontend/src/app/dashboard/payments/page.tsx)
- [frontend/src/app/dashboard/settings/page.tsx](../../frontend/src/app/dashboard/settings/page.tsx)
- [frontend/src/app/login/page.tsx](../../frontend/src/app/login/page.tsx)
- [frontend/src/app/onboarding/page.tsx](../../frontend/src/app/onboarding/page.tsx)
- [frontend/src/app/page.tsx](../../frontend/src/app/page.tsx)
- [frontend/src/app/register/page.tsx](../../frontend/src/app/register/page.tsx)
- [frontend/src/components/OrderFulfillment.tsx](../../frontend/src/components/OrderFulfillment.tsx)
- [frontend/src/components/Sidebar.tsx](../../frontend/src/components/Sidebar.tsx)
- [frontend/src/components/Topbar.tsx](../../frontend/src/components/Topbar.tsx)
- [frontend/src/components/ui/design-system.tsx](../../frontend/src/components/ui/design-system.tsx)
- [frontend/src/lib/errors.ts](../../frontend/src/lib/errors.ts)
- [frontend/src/lib/fulfillment.ts](../../frontend/src/lib/fulfillment.ts)
- [frontend/src/lib/types.ts](../../frontend/src/lib/types.ts)
- [frontend/tests/browser-smoke.cjs](../../frontend/tests/browser-smoke.cjs)
- [frontend/tests/fulfillment.test.cjs](../../frontend/tests/fulfillment.test.cjs)
- [tests/test_auth_identity_migration.py](../../tests/test_auth_identity_migration.py)
- [tests/test_fulfillment.py](../../tests/test_fulfillment.py)
- [tests/test_fulfillment_postgres.py](../../tests/test_fulfillment_postgres.py)
- [tests/test_schema_reconciliation.py](../../tests/test_schema_reconciliation.py)

## Historical A/B implementation report (2026-11-09)

Date: 2026-11-09 (Asia/Bangkok). Baseline remains ab7facd5135c25703e65a23340104a99bf6fbcd3 plus the preserved uncommitted batches 1-3. No commit, deployment, staging/production/application migration, live provider call, dependency install, database recreation or schema drop occurred.

## Scope and resume point

**Completed: Sub-batch A/A07 schema reconciliation and Sub-batch B/A10 durable messaging within the approved provider-disabled boundary. Batch 4 overall is incomplete.** This is the coherent verified sub-batch handoff explicitly permitted in the request. Sub-batch C (A13 courier/COD), then D (frontend build recovery), remain pending. All batches 1-3 security safeguards and the one-shop-per-owner policy are preserved.

Resume C by tracing app/api/v1/orders.py -> app/integrations/logistics.py and frontend/src/app/dashboard/orders/page.tsx. Remove fake carrier outcomes and define idempotent provider-disabled/manual fulfillment and separate shipment/dispatch/delivery/COD states under existing payment/stock/tenant locks. Use mocked carrier adapters only. Then repair D reproducibly from the actual package/lockfile without suppressing validation or redesigning unrelated UI. Do not re-enable social comments/follow-ups or use live credentials to fill missing contracts.

## A10 provider-contract boundary - user approval received

The Batch 4 request explicitly says: "Stop for approval if provider behavior cannot be verified." After completing A07, the previous sender was found to treat HTTP 200 as submission without a durable verified acknowledgment/idempotency contract. Public official send/get-started pages returned no readable contract through the available browsing tools; targeted official searches did not establish lost-response or idempotency guarantees. No live provider was contacted.

Official sources attempted: [TikTok send-message documentation](https://business-api.tiktok.com/portal/docs/send-a-message-to-a-conversation/v1.3), [Business Messaging setup](https://business-api.tiktok.com/portal/docs/business-messaging-api-get-started/v1.3). No third-party contract was substituted as authority.

The user then explicitly approved: **"Approve a provider-disabled, mock-tested outbox; ambiguous submissions require manual review until the official contract is verified."** B was implemented within that authorization. Production now has only DisabledAdapter, with no live HTTP implementation or environment enable switch. Existing direct send_message refuses to send. The local normalized inbound schema/HMAC shape is not a claim about the official wire/signature contract. Provider verification remains release work; the approval question is resolved and must not be asked again for this disabled scope.

## Implemented A10 changes

- **Durable atomic ingestion:** bounded 64 KiB signed normalized events resolve the unique configured channel binding and commit to PostgreSQL before acknowledgment. Unique shop/channel/buyer/provider-event identity handles concurrent delivery; canonical payload hash detects changed reuse (409). Persistence failure is 503, not a false accepted/queued success. Background Redis SET NX EX 86400 and ARQ are best-effort wake-ups after response; durable recovery does not trust their expiry or availability.
- **Immutable turns and business identity:** persisted event membership, incoming message IDs, run/lease claims, policy capture, generation_started and quota_reserved replace Redis-list ownership. A per-tenant/buyer PostgreSQL advisory lock serializes workers on a separate connection without blocking human takeover during model I/O. Stable turn:<UUID hex> action IDs reach existing deterministic sales services; quota is reserved once before STT. Separate media-bearing events are batched into separate turns, and transcription updates only the source event's incoming message.
- **Conservative input recovery:** before-generation failures retry the same turn at most five times with backoff; expired/replaced runs cannot pass policy fences. Interrupted generation or committed business action followed by a crash is review_required and pauses AI without automatic replay. Old raw queue jobs have no trustworthy historical completion record; they are retained/ingested as legacy_review_required and quarantined before model/STT/tool calls. Existing cancellation/payment/stock services remain authoritative.
- **Transactional output:** finish saves either a draft or a pending chat message plus durable outbox intent and completes the turn in one transaction. Outbox command uniqueness and content hash prevent altered duplicates; manual commands include current actor and required UUID Idempotency-Key. Double clicks and concurrent HTTP retries return the same saved message, not a second takeover epoch/action.
- **Fenced ordered attempts:** sending claim/attempt commits before adapter I/O; dispatch then rechecks owner/shop/staff membership, actor session version, account/shop suspension, takeover, policy epochs, channel and current stored FAQ under the existing account/shop/conversation locks through the bounded submission. Conversation order is preserved across pending/retryable/sending records. Tenant-composite FKs bind turns, conversations, messages and attempts; no cross-shop/customer fallback exists.
- **Honest result/retry rules:** accepted requires a verified adapter-supplied nonblank bounded provider message ID. Sent means provider acceptance only; delivered/read is never asserted. Definite no-submit rejection can retry only allowlisted temporary/rate codes, maximum five attempts, bounded exponential backoff/jitter and bounded Retry-After. Timeout, invalid/missing acknowledgment, lost connection or expired sending claim is review_required, never automatic resend. Recovery does not rewrite a completed attempt's history. Production DisabledAdapter produces failed/provider_disabled with zero network calls.
- **Recovery/merchant controls:** bounded startup/five-second recovery scans enumerate shop IDs, then only tenant-scoped input/turn/output rows. Redis outage preserves rows for a later scan. Inbox lists/history show delivery/error/attempt/due/review metadata and recent automation-turn outcomes. Owner-only review acknowledgment records reviewer/time without resend or a delivery claim; unresolved ambiguous output prevents generation, tools, explicit AI resumption and later submissions until reviewed. Staff/foreign tenants cannot acknowledge. Recording review alone never resumes AI or resends a message.
- **Frontend contract:** manual replies retain one UUID across double clicks/lost HTTP acknowledgments within the authenticated UI session. Saved/disabled, pending, failed, retry, blocked and uncertain statuses are visible; provider acceptance explicitly says delivery unconfirmed. A permanent live-delivery-disabled notice prevents interpreting stored messages as buyer contact. No JWT URL, public media mount, unrelated design change or dependency change was introduced. Existing private-image tests still pass.

## Sub-batch B migration and deployment requirements

Head is **20261109_0005**, following 0004, with **15 ORM tables**. The frozen additive revision adds inbound_turns, inbound_events, outbound_messages, delivery_attempts, composite conversation/message bindings and recovery indexes. It does not import mutable models at migration runtime, backfill old messages as accepted, erase history or alter financial/inventory records. Historical submitted messages remain unverified. Downgrade refuses to discard durable history. Fresh/head, incremental upgrades, metadata alignment and 0004/head message preservation are tested against actual Alembic commands.

Before any separately approved deployment, meet the A07 backup/data/maintenance prerequisites below, drain old API/workers, pause automation and reconcile pre-ledger event/business outcomes. The new ledger cannot retroactively prove whether an old HTTP retry or raw job already produced a sale/reply. Do not guess a backfill or resume old actions. Keep live delivery disabled until official inbound/signature/ack/rate/idempotency/delivery semantics and a reviewed adapter are verified. Normalized ingress is a bounded local contract, not proof of provider compatibility. No migration was applied to an application/staging/production database.

Retain and protect event payloads/message history as tenant data; production retention, monitoring, alerting and load/SLA measurement are still required. Tests establish transaction/recovery behavior, not sub-100ms production acknowledgment or provider exactly-once delivery. Review-only failures require a merchant/operator reconciliation workflow; no automatic stock/payment compensation is guessed.

## Latest validation after Sub-batch B

| Check | Result |
|---|---|
| Full backend pytest tests/ | **238 passed, 2 skipped**, 65 known dependency/datetime deprecation warnings, 112.86 seconds; final owner-review resumption gate included |
| Real PostgreSQL/pgvector cases included | **93 passed**, including **26 durable messaging cases** and **12 schema reconciliation cases** |
| Focused input/outbox/policy/webhook/schema run | **63 passed, 2 skipped**; separate new 0004/head legacy-message preservation case **1 passed** |
| Final durability/migration recheck | **38 passed** after readable frozen-DDL formatting, explicit fixture bindings and the stale-writer/owner-review resumption regression |
| Actual Alembic provisioning/upgrades | Pass through **0005**; 15 model tables, no unexplained metadata drift; repeated upgrade no-op; incompatible legacy rollback and preserved migrated checkout/settlement/cancellation pass |
| Python syntax | **82 app/alembic/tests Python files parse** (scope explicitly excludes root live scripts); no compilation/import of live scripts |
| Dependency check | pip check: **No broken requirements found** |
| Alembic graph | Single head **20261109_0005** |
| Ruff | Global **0.9.2** discovered: changed runtime/new-test scope **19 files passes**; broader app/tests/alembic scan **fails with 139 findings** in existing module and fixture/test patterns; no broad automatic fixes or lint suppression |
| Real Redis integration | **2 skipped** locally: no local server executable/Docker daemon. Shared login budget and atomic bounded debounce tests remain opt-in/CI-enabled; no Redis success invented |
| Frontend image/session/manual-reply integration | **10 passed**, Node/Axios/React SSR tests |
| UI mechanical detector on inbox | Empty result; no detected issues. Browser rendering/E2E remains unverified |
| Frontend TypeScript | Failed: pre-existing Lucide/Recharts/Base UI declaration resolution and Orders Input errors below |
| Frontend lint | Blocked by missing installed @typescript-eslint/eslint-plugin |
| Frontend production build | Blocked by invalid installed Windows SWC binary, same existing failure below |

All backend and PostgreSQL tests use dummy settings and generated schemas in the dedicated localhost:55439 tokoai_payment_test database, with TOKOAI_KEEP_TEST_SCHEMAS=1. No schemas are dropped; schemas remain for inspection. Only newly created empty fixture messaging tables/constraints are removed when constructing deliberate historical test shapes. No live model/bank/messaging/courier service, existing application database or real credentials were used. CI runs both frontend regression files; remote CI itself was not run. No new type/lint/build suppression was added; the existing Next configuration's suppression flags remain a D repair item.

Exact reproduced frontend failures: TS7016 lucide-react declaration missing across existing pages/components (including inbox); TS2307 recharts in analytics, @base-ui/react/button and @base-ui/react/input; Orders `(284,12)` TS2552 Cannot find name 'Input'. Lint: Cannot find module '@typescript-eslint/eslint-plugin' from eslint-config-next/index.js. Build: next-swc.win32-x64-msvc.node is not a valid Win32 application; Failed to load SWC binary for win32/x64; Jest worker encountered 1 child process exceptions, exceeding retry limit. Full browser validation and D dependency recovery are not claimed complete.

Ruff's passing 19-file scope is services/{inbound,outbox,delivery,automation,media}.py, worker/{tasks,worker}.py, core/debouncer.py, api/v1/{inbox,tiktok_webhook}.py, agent/rag.py, integrations/tiktok_client.py, models/{messaging,chat,__init__}.py, migration 0005 and tests/{durable_messaging,webhook,login_limit_redis}.py. The full scan reports F401 unused imports, F811 fixture-import/parameter shadowing, E701 one-line statements, E402 late imports, F841 unused locals, E711 SQL NULL comparison and E731 assigned lambda across analytics/auth/consultant/customers/orders/products/seller/settings/logistics/faq/persona_learner/voice_service and older fixture/test modules. These are recorded rather than silently changing unrelated behavior or ignoring the lint errors.

## Exact files changed in Sub-batch B

- [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
- [AGENTS.md](../../AGENTS.md)
- [alembic/README](../../alembic/README)
- [alembic/versions/20261109_0005_durable_messaging.py](../../alembic/versions/20261109_0005_durable_messaging.py)
- [app/models/__init__.py](../../app/models/__init__.py)
- [app/models/chat.py](../../app/models/chat.py)
- [app/models/messaging.py](../../app/models/messaging.py)
- [app/services/automation.py](../../app/services/automation.py)
- [app/services/delivery.py](../../app/services/delivery.py)
- [app/services/inbound.py](../../app/services/inbound.py)
- [app/services/media.py](../../app/services/media.py)
- [app/services/outbox.py](../../app/services/outbox.py)
- [app/api/v1/tiktok_webhook.py](../../app/api/v1/tiktok_webhook.py)
- [app/api/v1/inbox.py](../../app/api/v1/inbox.py)
- [app/core/debouncer.py](../../app/core/debouncer.py)
- [app/integrations/tiktok_client.py](../../app/integrations/tiktok_client.py)
- [app/agent/rag.py](../../app/agent/rag.py)
- [app/worker/tasks.py](../../app/worker/tasks.py)
- [app/worker/worker.py](../../app/worker/worker.py)
- [frontend/src/app/dashboard/inbox/page.tsx](../../frontend/src/app/dashboard/inbox/page.tsx)
- [frontend/src/lib/manual-reply.ts](../../frontend/src/lib/manual-reply.ts)
- [frontend/tests/manual-reply.test.cjs](../../frontend/tests/manual-reply.test.cjs)
- [tests/test_automation_postgres.py](../../tests/test_automation_postgres.py)
- [tests/test_auth_identity_migration.py](../../tests/test_auth_identity_migration.py)
- [tests/test_durable_messaging.py](../../tests/test_durable_messaging.py)
- [tests/test_login_limit_redis.py](../../tests/test_login_limit_redis.py)
- [tests/test_schema_reconciliation.py](../../tests/test_schema_reconciliation.py)
- [tests/test_webhook.py](../../tests/test_webhook.py)
- [docs/project-context/CURRENT_STATE.md](../../docs/project-context/CURRENT_STATE.md)
- [docs/project-context/TECHNICAL_AUDIT.md](../../docs/project-context/TECHNICAL_AUDIT.md)
- [docs/project-context/DATABASE_AND_API.md](../../docs/project-context/DATABASE_AND_API.md)
- [docs/project-context/ARCHITECTURE.md](../../docs/project-context/ARCHITECTURE.md)
- [docs/project-context/FEATURES_AND_STATUS.md](../../docs/project-context/FEATURES_AND_STATUS.md)
- [docs/project-context/AI_AGENT_WORKFLOW.md](../../docs/project-context/AI_AGENT_WORKFLOW.md)
- [docs/project-context/DEVELOPMENT_GUIDELINES.md](../../docs/project-context/DEVELOPMENT_GUIDELINES.md)
- [docs/project-context/CODEBASE_MAP.md](../../docs/project-context/CODEBASE_MAP.md)
- [docs/project-context/PROJECT_OVERVIEW.md](../../docs/project-context/PROJECT_OVERVIEW.md)
- [docs/project-context/CONTEXT_INDEX.md](../../docs/project-context/CONTEXT_INDEX.md)
- [docs/project-context/BATCH_4_REPORT.md](../../docs/project-context/BATCH_4_REPORT.md)

**39 files** in the B manifest. Files shared with A contain both sub-batches' changes. Prior batches' other dirty/untracked paths were preserved. The following A implementation/evidence is retained as dated history; B sections above supersede its head/counts, pending B and approval status.

## Implemented A07 changes

- Complete Alembic base -> 20261022_0001 -> 20261109_0002 -> 20261109_0003 -> **20261109_0004** now provisions all 11 current ORM tables. Real fresh-install and incremental tests compare types, nullability, indexes and foreign keys against the model metadata with no unexplained differences. Explicit retained history/source columns are intentionally excluded from drop suggestions.
- Revision 0003 receives only a narrowly scoped additive compatibility prerequisite and diagnostics: when users.shop_id is absent in the real initial schema, add it as nullable before the existing composite identity constraint. Check duplicate owners/CRM identities before uniqueness enforcement. Revision IDs, graph and prior safeguards remain. Already-applied-0003 databases upgrade through 0004; no downgrade/replay of 0003 is required.
- Revision 0004 contains a frozen author-time snapshot; historical DDL never imports mutable application models. It creates missing payment/persona tables and adds missing voice, media, CRM, bargaining and order fields; reconciles JSONB/NUMERIC types, missing FK/nullability/index definitions and current delete semantics; and creates the scoped lookup and pgvector cosine HNSW indexes. Global product SKU uniqueness is removed while the existing exact/ambiguous SKU service rejection is preserved. No catalog rows are merged or rewritten.
- **Integer User and UUID Customer remain different identities.** Order.user_id remains an integer User FK. User.customer_id is nullable UUID and binds through (customer_id, shop_id, channel, tiktok_open_id) to the exact Customer(id, shop_id, platform_source, platform_id). A CRM-linked user must have a known supported channel. Checkout/manual settlement validate any existing link and establish only an exact qualified match within their existing transaction.
- PostgreSQL composite FKs prevent cross-tenant Order/User, PaymentTransaction/Order, Conversation/owner/shop and conversation bargain-product associations. Supporting unique bindings and indexes are explicit. One shop per owner remains enforced.
- Legacy User.shop_id can be populated only from existing orders identifying exactly one shop. Orphan/multi-shop ambiguity aborts. Unknown channels are not inferred, so their CRM links stay NULL. UUID historical order references cannot be cast or guessed into User integers. Nullable historical customer activity remains unknown; CRM now reports `unknown` rather than inventing recency.
- Legacy float order money must already be finite, in range and exact to cents; otherwise upgrade aborts. No rounding is performed. Conversion preserves source columns. JSON item originals and original timezone-aware product timestamps are also preserved before representation conversion to the existing JSONB and UTC-naive product model. Old merchant account IDs are not assumed to be configured Bakong merchant IDs. No stock, timestamp, payment, metric or channel history is invented.
- Migration takes write-blocking locks with a five-second acquisition timeout, validates required values, identity uniqueness, keys, supported types/channels, FK targets and vector index method/operator class, and fails transactionally on incompatible data. No automatic record deletion, identity splitting/merging, irreversible mapping choice, schema drop or table drop occurs. Security/history-dropping downgrade is refused.
- Alembic environment loads complete metadata, uses native asyncpg/async SQLAlchemy with NullPool and engine disposal, supports injected real test connections, and rejects offline --sql explicitly because reconciliation needs online schema/data inspection. No automatic startup migration is added. Existing SQL server defaults are retained where compatible; historical message delivery states are not rewritten when setting the new-insert default.

All earlier payment attestation/receipt/callback protections, upload privacy, exact inventory validation, action idempotency, session revocation, tenant authorization, trust modes, pause and human takeover remain. No frontend source or dependency was changed by A.

## Migration prerequisites and data review

1. Have a verified consistent backup of schema/data and extension metadata, and rehearse restoration on a disposable copy. Drain/stop old workers and API writers for an approved maintenance window. HNSW creation/type/constraint checks can take time; this is not advertised as a zero-downtime upgrade.
2. Inspect actual revision/schema before running anything. Do not stamp an unknown schema to 0003/head or use create_all/recreate_db.py as an upgrade. Missing predecessor tables/security fields, incompatible primary/FK targets, unsupported types or indexes require explicit review.
3. Review duplicate owners/CRM identities, null required attributes, missing TikTok page bindings, unsupported channels and cross-tenant associations. Orphan Users with no shop evidence and Users spanning multiple order shops require an operator-approved resolution; the migration will not choose, split, merge or delete them. Unknown legacy channels remain quarantined even after a supported upgrade.
4. Verify order user references are the documented integer users.id relationship. A historical UUID/customer reference needs an explicit evidence-backed mapping and a separately reviewed repair; it is not a cast. New explicit CRM links require complete shop/channel/platform identity.
5. Review non-cent, negative, non-finite or out-of-range legacy float order amounts. Upgrade rejects these instead of altering financial meaning. Preserved legacy source columns must remain until an independently reviewed retention/reconciliation decision.
6. Keep legacy bakong_account_id, notes, carrier/update fields and conditional legacy_total_amount_usd, legacy_delivery_fee_usd, legacy_items_json and legacy_created_at_tz source columns. Unknown activity time stays NULL; missing optional merchant/media/bargain attributes stay unset. New missing CRM tier uses UNKNOWN and empty preference containers rather than invented purchase facts.
7. Ensure PostgreSQL has pgvector available/installed and the migration role has the required DDL privileges. Runtime DATABASE_URL remains an asyncpg URL. Test and review the exact online migration on a disposable copy before seeking permission for staging/production; neither was migrated here.
8. No automatic downgrade removes the added identity/security/history guarantees. Rollback requires an approved backup restoration or forward repair, with treatment of writes since the backup. This implementation makes no irreversible decisions for actual merchant records.

## Sub-batch A validation (historical)

| Check | Result |
|---|---|
| Full backend pytest | **210 passed, 1 skipped**, 45 known deprecation warnings; includes all preserved batch 1-3 regressions |
| Real PostgreSQL/pgvector cases included | **66 passed**, including **11 new** reconciliation/tenant/migrated-workflow cases |
| Fresh Alembic installation | Pass: actual command chain from base through head, all 11 tables, metadata drift comparison, HNSW cosine index, repeated upgrade no-op |
| Incremental upgrades | Pass: original 0001 data and already-applied 0003 ORM-shaped data; preservation of source values and explicit known CRM association |
| Incompatible legacy fixtures | Pass: half-cent money, orphan buyer, multi-shop buyer, UUID order reference, duplicate owner and duplicate CRM identity all abort without discarding rows or advancing the version |
| Migrated service workflow | Pass: checkout, manual settlement, later checkout/cancellation, CRM link/LTV and exact stock restoration on a database provisioned through Alembic |
| Final targeted migration recheck | **11 passed** after final migration guard changes |
| Python syntax/dependencies | **87 files parse**; pip check: No broken requirements found |
| Alembic graph | Single head **20261109_0004** |
| Ruff | Unavailable in installed environment; no dependencies installed in A |
| Redis integration | One optional real Redis test skipped: no local redis-server executable; Docker daemon pipe unavailable (Docker config read also denied). Existing unit fail-closed checks pass; no Redis result invented |
| Private frontend image/session integration | **6 passed**, Node/Axios/React SSR regression tests |
| Frontend type check | Failed on existing errors below; pending Sub-batch D |
| Frontend lint/build | Environment/dependency-blocked as below; pending Sub-batch D |

PostgreSQL tests used only generated UUID schemas in the dedicated loopback database tokoai_payment_test on port 55439 (PostgreSQL 17.7/pgvector). TOKOAI_KEEP_TEST_SCHEMAS=1 (also configured in CI) prevented the existing commerce fixture from dropping schemas; new migration fixtures always retain theirs for inspection. Only their generated fixture contents were altered to emulate older schemas. No application database was accessed, no schemas were dropped, no live model/bank/messaging/carrier was called. The test server is stopped at handoff. CI's PostgreSQL 16/Redis service configuration remains; remote CI was not executed.

Frontend checks were independently re-run without changing its source, package versions or lockfile:

- TypeScript: Orders page `(284,12)` TS2552 `Cannot find name 'Input'. Did you mean 'oninput'?`; TS7016 missing `lucide-react` declaration across existing pages/components; TS2307 missing `recharts` in analytics and `@base-ui/react/button` / `@base-ui/react/input` in UI primitives.
- Lint: `Cannot find module '@typescript-eslint/eslint-plugin'` from installed `eslint-config-next/index.js`.
- Build: installed `@next/swc-win32-x64-msvc/next-swc.win32-x64-msvc.node is not a valid Win32 application`; `Failed to load SWC binary for win32/x64`; `Jest worker encountered 1 child process exceptions, exceeding retry limit`.
- Private image tests pass; no actual browser build/E2E success is claimed. Dependency/lockfile inspection and reproducible installation/recovery are explicitly still Sub-batch D work. No CI/type/lint/build checks were disabled.

## Sub-batch A remaining risks (historical; B status superseded above)

A07 is verified for the supported fresh/legacy fixtures, not for any unknown deployed records. Operator data review, backup/restore rehearsal and approved deployment remain necessary. A10 queue/dedup crash recovery, transactional outbox, retries, supported provider acknowledgment and delivery visibility remain open. A13 fake courier success/COD state issues remain open; existing adapters were not exercised against real providers or changed in this sub-batch. Frontend recovery, broader production operations, account recovery/MFA/browser token storage and full business-action approvals remain open as documented in batch 3. This is not production readiness or full Batch 4 completion.

## Exact files changed in Sub-batch A

- [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
- [AGENTS.md](../../AGENTS.md)
- [alembic/README](../../alembic/README)
- [alembic/env.py](../../alembic/env.py)
- [alembic/versions/20261109_0003_auth_identity_policy.py](../../alembic/versions/20261109_0003_auth_identity_policy.py)
- [alembic/versions/20261109_0004_reconcile_schema.py](../../alembic/versions/20261109_0004_reconcile_schema.py)
- [app/api/v1/customers.py](../../app/api/v1/customers.py)
- [app/models/chat.py](../../app/models/chat.py)
- [app/models/customer.py](../../app/models/customer.py)
- [app/models/order.py](../../app/models/order.py)
- [app/models/payment_transaction.py](../../app/models/payment_transaction.py)
- [app/models/product.py](../../app/models/product.py)
- [app/models/seller.py](../../app/models/seller.py)
- [app/models/shop.py](../../app/models/shop.py)
- [app/models/user.py](../../app/models/user.py)
- [app/services/orders.py](../../app/services/orders.py)
- [app/services/payments.py](../../app/services/payments.py)
- [tests/test_payments.py](../../tests/test_payments.py)
- [tests/test_payments_postgres.py](../../tests/test_payments_postgres.py)
- [tests/test_schema_reconciliation.py](../../tests/test_schema_reconciliation.py)
- [docs/project-context/CURRENT_STATE.md](../../docs/project-context/CURRENT_STATE.md)
- [docs/project-context/TECHNICAL_AUDIT.md](../../docs/project-context/TECHNICAL_AUDIT.md)
- [docs/project-context/DATABASE_AND_API.md](../../docs/project-context/DATABASE_AND_API.md)
- [docs/project-context/ARCHITECTURE.md](../../docs/project-context/ARCHITECTURE.md)
- [docs/project-context/FEATURES_AND_STATUS.md](../../docs/project-context/FEATURES_AND_STATUS.md)
- [docs/project-context/AI_AGENT_WORKFLOW.md](../../docs/project-context/AI_AGENT_WORKFLOW.md)
- [docs/project-context/DEVELOPMENT_GUIDELINES.md](../../docs/project-context/DEVELOPMENT_GUIDELINES.md)
- [docs/project-context/CODEBASE_MAP.md](../../docs/project-context/CODEBASE_MAP.md)
- [docs/project-context/PROJECT_OVERVIEW.md](../../docs/project-context/PROJECT_OVERVIEW.md)
- [docs/project-context/CONTEXT_INDEX.md](../../docs/project-context/CONTEXT_INDEX.md)
- [docs/project-context/BATCH_4_REPORT.md](../../docs/project-context/BATCH_4_REPORT.md)

**31 files** in this Sub-batch A manifest. Other dirty/untracked paths predate this batch and were preserved.
