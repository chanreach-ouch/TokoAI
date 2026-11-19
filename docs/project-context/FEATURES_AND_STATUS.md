# Features and status

## Batch 6 one-shot acceptance package — 2026-11-16

[Finalization package](../development/batch6-one-shot-finalization.md), [machine gates](../development/batch6-acceptance.json) and [current sanitized evidence](../development/batch6-verification.json) supersede earlier resume points. Batch6 is **PARTIAL:11 PASS/1 FAIL/15 BLOCKED mandatory gates**; roadmap Batch7 remains unstarted. Baseline feature/v7-development/2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab unchanged; existing dirty work preserved.

Today all five original containers are stopped/restart=no, unlike November13's running-data observation. All112 pre-existing container metadata records, original images/volumes/network and prior volumes/networks preserved. Two older unrelated Docera image IDs became unavailable while replacement Docera images appeared; whole-host image preservation is unverified and no repair/deletion was attempted. Five new inactive parser containers/two tool images/one guard-rejected anonymous volume retained;117 containers/65 images/69 volumes/26 networks. No original data access, credentials/network change, app migration, commit/push/deploy or cleanup. Free40.69→36.94GiB; next10GiB full build would violate30GiB projected reserve.

Current165 focused tests pass/no skips; Nginx syntax and Prometheus config/rules/three fixture groups pass in nonroot/read-only/networknone containers; current/proposed Compose isolation and missing-limit rejection pass. Offline locks/scoped Ruff/pip/workflow/actionlint and100-package Python/full npm audits pass/zero. Existing509 Alpine/519 unique/93 Redis/157 host and28 frontend/nine browser evidence is retained, not rerun;75 application/migration files/requirements/recipe still match the cached Alpine image. New paired musl/glibc/native CI patch is prepared, not built/adopted/hosted.

PG16.15 fixture/client pin remains a FAIL despite newly advertised16.16 image metadata; extension/index/scan/migration/restore validation is pending. Redis MEDIUM/license/capacity/permissions/7→8 compatibility, production runtime adoption, original encrypted roles/media/restore and rotations, effective containment, real TLS/receivers/off-site/PITR/load/hosted CI/rollout remain open. Read the concrete release/recovery/network/credential procedures before action; all proposals are unapplied. Actual controls and provider-disabled/manual-business safeguards remain unchanged.

## Infrastructure follow-up: Redis replay verified, release partial — 2026-11-13

[Redis remediation report](../development/batch6-redis-remediation.md) and [sanitized identities](../development/batch6-redis-resources.json) supersede the earlier Redis replay blocker. CI-only official8.4.8, restricted ACL/core-only startup and mandatory raw/ARQ replay gate are implemented/tested. Application worker/readiness/18-table synthetic restore pass;93 app/2 client/157 overlapping host checks.0 HIGH/CRITICAL/secrets,1 MEDIUM zlib in Redis image. Production Redis/Python adoption, legacy recovery, hosted CI/TLS/alert delivery/off-site/PITR/load and provider contracts remain pending. No product behavior, original data or roadmap Batch7 changes.

## Migrated integration verified; adoption blocked - 2026-11-13

[Latest integration](../development/batch6-integration-adoption.md): fresh head0006/18-table migrations,509 Alpine/two glibc client tests and87 overlapping host checks pass; healthy worker/retries/failure/duplicate controls, full synthetic restore, negative tenant/one-shop checks and restored HTTP200 verified. Existing clean candidate scans and patched Node identity reverified without builds/installs/promotion.

**Failed B6-REDIS-REPLAY:** native Redis transaction and pending ARQ records disappear after clean restart; individual SET recovery passes. Source CI recovery gate strengthened, restrictive ACL unchanged. Batch6 remains PARTIAL/adoption BLOCKED; legacy recovery/containment, TLS/monitoring/retention/PITR/hosted CI remain open. No product behavior/provider enablement, production Dockerfile replacement or roadmap Batch7.

## Batch6 finalization status - 2026-11-13

[Final report](../development/batch6-finalization.md): Node24.22.3 actual runtime, frontend type/lint/28 tests/build/nine Chromium flows and dependency audits verified. Exact isolated Alpine backend/frontend candidates have zero vulnerability/secret findings; native server/Pillow/vector paths and181 application regressions pass.202 overlapping host security/tooling checks pass. Fresh PG/Redis/mock ARQ/empty-schema fail-closed API+worker/empty restore/graceful persistence verified without migrations.

**Partial:** Python production/CI adoption, healthy migrated stack/worker, complete PostgreSQL business tests/18-table restore, actual TLS/alerts/monitoring/off-site/PITR/hosted CI. Legacy wildcard data services/credential/encrypted-backup recovery remain open. No product feature/tenant/payment/provider behavior changed, no candidate promoted, no roadmap Batch7 or deployment.

## Batch 7B validation status - 2026-11-11

Implemented and locally verified: isolated full Docker application startup, current tenant/auth/order/payment/messaging safeguards and graceful PostgreSQL/Redis/private-media persistence recovery. Synthetic-only test bootstrap and production fixture-control rejection have regression coverage.378 backend/28 frontend/nine fixture Chromium checks pass; no product UI feature changed. Required image scanning is implemented but fails on remaining backend/worker HIGH findings; Node's announced security patch and actual hosted CI remain pending. Original legacy data/credentials are not recovered; providers and production operations remain unverified. See [BATCH_7B_REPORT.md](BATCH_7B_REPORT.md).

## Batch 6 status - 2026-11-10

Implemented/tested: compatible cookie sessions with CSRF/current DB revocation, opaque private-view guards, legacy JWT removal, local-only logout recovery; targeted backend dependency CVE updates (installed audit now zero); safe logs, readiness, restricted aggregate metrics, alert rules and logical backup/disposable restore tooling. Actual PG/vector/Redis/ARQ crash and AOF restart tests pass. Windows and Linux native frontend gates plus nine fixture Chromium flows pass. No interface redesign or operational demo data was introduced.

Configured but **not executed locally**: full Docker/Alpine Compose startup/restart/persistence CI rehearsal. Not deployed/provisioned: TLS ingress, external secrets manager, metrics/pager receivers, backup scheduler/off-site retention/PITR. Provider product/wire/idempotency contracts and credentials remain incomplete; messaging/carriers stay disabled, bank attestation stays manual and OCR cannot settle. Node's November 11 HIGH patch is unpublished; 24.22.2 pins are retained. MFA/recovery/device sessions, full Python lock/images and historical reconciliation remain release work. See [BATCH_6_REPORT.md](BATCH_6_REPORT.md).

## Batch 5 status (2026-11-10)

Implemented/tested: supported Next/React/lint migration; patched Node pin; full audit remediation (14 affected groups → zero); explicit CI/Docker gates; real dashboard/analytics/CRM/receipt information; actual CSV exports; configured-versus-verified integration states; saved-only settings feedback; one shared onboarding flow with reviewed image drafts and failure/unknown-outcome handling. Fonts, shell, responsive components, private images and order/inbox idempotency remain.

Financial metrics use owner-attested bank or COD receipt evidence. AI-assisted means exact durable-turn provenance, not autonomous delivery. Legacy/unattributed provenance, historical costs/profit and abandonment causes are unknown. No bank/carrier/provider connectivity is claimed from credentials. Billing/search/notification features without a backend contract are disabled or explicitly unavailable. Live inbox simulation buttons are removed; the existing separate AI Simulator remains a test surface with prior business-action guards.

Evidence: 284 backend / 124 PostgreSQL passes, 2 Redis skips; 20 frontend regressions, 8 fixture Chromium flows, type/lint/build pass; zero npm advisories. Node's announced November 11 HIGH update is still pending; providers, operations, historical reconciliation and remote/container validation remain release work. [BATCH_5_REPORT.md](BATCH_5_REPORT.md) supersedes older dependency/A12 statuses below. No deployment or application migration occurred.

## Batch 4 C/D status (2026-11-10)

Implemented and tested: provider-disabled carrier boundary; audited manual preparation/handover/delivery/failure; independent order/shipment/payment/COD states; owner-only exact full USD COD receipt; safe duplicate/retry/cancellation behavior; tenant/session/role checks; truthful Orders/Payments receipt views; additive 0006 migration; reproducible dependency repair; zero-error/warning TypeScript/lint and Windows production build.

Verified: 266 backend tests including 111 PostgreSQL cases, 13 frontend regressions and 3 real Chromium flows with fixture APIs. Private images use authenticated blobs and safe missing states; inbox double clicks save one disabled-delivery command. CI/Docker use npm ci; build suppression is removed. All A/B and earlier safeguards remain.

Unverified/blocked: live carrier/bank/TikTok contracts and delivery, operator-approved migration/reconciliation, real Redis locally, remote/Linux CI and Docker build. npm audit's 14 advisories (one critical) block release; Next 14 needs supported-version migration. Remaining A12 demo/false operational claims elsewhere and returns/refunds/operations are not fixed by build recovery. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md).


## Batch 4 Sub-batch B status (2026-11-09)

Implemented under explicit user approval: durable normalized inbound deduplication, immutable input turns, stable action IDs and quota reservations, crash/Redis recovery, transactional outbox/attempt history, bounded proven-rejection retries, current tenant/channel/role/session/policy gates, owner ambiguous-send review and honest inbox delivery labels. Manual replies require and retain request IDs across double clicks/lost responses. Current head 0005 provisions 15 tables through real Alembic tests. Prior payment, upload, inventory, session and private-image safeguards remain.

**Live messaging is disabled, including manual reply transmission.** Saved is not sent; sent represents verified adapter acceptance only, never delivery/read. Mock adapters verify retry/ack/race behavior; no official TikTok provider contract or real message was verified. Legacy raw jobs and interrupted generations require review without business replay. Recovery/visibility is implemented; production retention, alerts, latency measurement and pre-ledger cutover remain open.

A07 remains complete for supported fixtures. Resume C/A13 courier/COD, then D dependency/type/lint/SWC/build recovery. The inbox changes preserve existing composition/tokens; no unrelated UI redesign or dependency change occurred. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for exact checks and files.

## Batch 4 progress - Sub-batch A (2026-11-09)

| Work | Current status |
|---|---|
| A07 fresh installation | Implemented: actual Alembic chain provisions all 11 models and expected tenant/vector indexes |
| A07 incremental upgrade | Tested from original 0001 data and already-applied 0003 ORM schema; original source values retained |
| User/Customer identity | Explicit nullable UUID CRM link on integer checkout User; qualified FK prevents cross-shop/channel association |
| Tenant integrity | PostgreSQL composite FKs enforce order/user, payment/order, conversation/owner/shop and bargain/product ownership |
| Legacy reconciliation | Known exact associations only; ambiguous/invalid data aborts with review errors, no guessing/deletion/rounding |
| A10 durable messaging | Pending Sub-batch B; current retry/outbox/delivery gaps remain |
| A13 courier/COD | Pending Sub-batch C; fake courier fallback remains a release blocker |
| Frontend build recovery | Pending Sub-batch D; current type/lint/SWC failures reproduced; six private-image integration tests pass |

Full batch 4 is not complete. Deployment remains blocked pending operator data review, backup/restore rehearsal and the remaining sub-batches. [BATCH_4_REPORT.md](BATCH_4_REPORT.md) contains evidence and exact files.

## Phase 1 batch 3 feature status (2026-11-09)

Latest implementation supersedes conflicting baseline entries below; evidence is in [BATCH_3_REPORT.md](BATCH_3_REPORT.md).

| Capability | Status and limit |
|---|---|
| Active account/current role/admin/staff authorization | Implemented and tested; no stale JWT privilege authority |
| Session revocation/logout | All-account version revocation; seven-day access expiration retained; no refresh/MFA/self-service password recovery/device-session UI yet |
| Login abuse protection | Shared Redis IP/account limits, fail-closed outage/timeout; real Redis test CI-enabled, locally skipped without server |
| Tenant/channel identity and CRM/inbox | Implemented for active qualified identities; unknown legacy identities require reviewed attribution |
| Independent shop suspension | Admin status API and enforcement in membership/automation/payment/media; policy changes invalidate in-flight work |
| CAUTIOUS/BALANCED/AUTOPILOT | Real backend draft/FAQ/validated-tool policy; takeover/pause races covered by PostgreSQL tests |
| Draft review | Persisted text drafts, visible unsent/failure status and manual edit/send; no financial/business-action approvals |
| Private product thumbnails/previews | Authenticated blob adapter for catalog/dashboard/onboarding, cancellation/cleanup/placeholders; no public upload mount |
| Social comment ingestion and legacy follow-ups | Disabled pending verified tenant/provider contracts and durable delivery ledger |
| Production frontend validation | Still blocked by pre-existing Orders Input, installed dependency types, ESLint plugin and Windows SWC failures; isolated image/Axios/SSR tests pass |
| Fresh production database installation | Blocked by full A07 schema drift; narrow 0003 upgrades and uniqueness tested in disposable PostgreSQL only |

## Batch 2 acceptance and limits

144 backend tests pass, including 24 real disposable PostgreSQL/pgvector cases. A03 persona configuration is active-owner-only; cross-tenant and staff attacks are tested. A04 new uploads use private, validated/re-encoded, bounded opaque tenant paths; all active image/STT fetches share a default-deny approved-HTTPS boundary. A06 checkout/cancellation is now deterministic and transactional rather than inline model-controlled mutation.

Private image API URLs require bearer-authenticated reads; existing frontend img tags need a future authenticated-image adapter. Legacy /static URLs now return 404 without deleting old files. Approved media CDN hosts must be configured before remote image/STT processing works. All other frontend source is unchanged.

No live financial/pilot readiness is claimed. The new order columns require reviewed migration deployment, legacy reservations cannot be guessed, discounts/refunds require a separate approved workflow, and public comment/CRM/authentication/courier issues remain release blockers.

Updated 2026-11-09 after Phase 1 batch 2; commit baseline `ab7facd` plus implementation changes. **Implemented** means the source path exists; it is not live acceptance. **Partial** means an important contract or lifecycle is incomplete. **Planned** comes from repo plans/claims. **Unverified** requires unavailable runtime/provider evidence.

## Implemented source paths

- Seller registration/login, JWT claims, account/profile models, password complexity rules, admin listing/activity toggle.
- HMAC-checking TikTok ingress and ARQ enqueue. Two mocked HTTP tests verify rejection/acceptance and queued payload.
- Spoken Khmer/Khmeringlish prompts, configurable tone, native GenAI generation, seller-scoped product retrieval, FAQ context, four sales tool branches.
- Product list/create/update/delete, JSON/form creation, image extraction draft, 768-dimensional product vector column.
- Conversation/message persistence, shop-scoped CRM creation, takeover toggles, manual reply attempt, Redis/DB history.
- Order records, row lock on primary checkout product query, total-stock deduction, phone/address parsing, COD/KHQR fields, cancellation restoration code.
- Analytics SQL totals and BI velocity/P&L heuristics; merchant consultant endpoint.
- Persona ingest/read/update endpoints, voice STT, comment capture, reminder cron definitions, and merchant pages exist.

The seven historical tests are supplemented by payment service/API regressions and opt-in real PostgreSQL concurrency tests; see CURRENT_STATE for final counts. The three old stock tests still simulate logic locally rather than invoke checkout, so variant enforcement remains unverified/broken. One shop per owner is now confirmed product policy; schema enforcement is pending.

## Partial or unsafe workflows

| Feature | Actual limitation |
|---|---|
| Multitenant isolation | Current membership/one-shop checks protect personas, images and order actions; other inbox CRM/cron filters and identity constraints remain incomplete |
| Staff access | Persona configuration/upload is owner-only; assigned active staff can read own-shop images/list orders/change allowed order states. Staff invitation and other subject-vs-owner flows still need repair |
| Seller suspension / global pause | Sensitive new operations recheck active account/owner. Global login/worker generation and topbar pause contract remain incomplete |
| CAUTIOUS/BALANCED/AUTOPILOT | Automated checkout now requires current AUTOPILOT; other modes fail closed for order creation. Complete draft approval persistence/settings contract still missing |
| Human escalation | Checkout locks/rechecks unpaused conversation before mutation; pre-STT pause, last-moment send checks and real manager notification remain incomplete |
| Product knowledge | Embedding failures become zero vectors, no relevance threshold, stale embeddings on edits, duplicate detector bind syntax broken |
| Inventory and checkout | Exact SKU/variant, strict quantity 1-100, required phone/address/city, deterministic cents/fees, atomic reservation/order/CRM, action uniqueness and once-only cancellation implemented. Legacy or changed reservations require reconciliation |
| Bargaining | Unapproved negotiated/list-price mismatches now block checkout rather than charging another price; accepted quote/expiry and safe win-back pricing still need implementation |
| KHQR | Checkout explicitly passes tenant merchant/name, validates TLV UTF-8 lengths and removes fabricated fallback; bank acceptance and in-chat QR image delivery remain unverified/missing |
| Payment settlement | Callback disabled (503); receipts cannot settle. Exact full-USD owner-attested settlement API is implemented with fresh authorization, tenant/buyer/merchant/amount checks and replay protection. No dashboard manual-confirmation control, supported bank contract or KHR settlement; schema reconciliation remains a prerequisite |
| Dispatch | New non-COD ledger gate rejects historical OCR VERIFIED/state-only payments; provider normalization, COD mismatch, synthetic success and fabricated contacts remain unresolved |
| AI simulator | No trusted event ID means no order creation; receipt settlement remains impossible. Full simulator history/tone/quota/draft isolation remains incomplete |
| Comments | Public endpoint, no signature/dedup, first-shop fallback; public reply only returned, DM always TikTok |
| CRM memory | New checkout atomically synchronizes contact details to User/Order/Customer and increments placed-order count once. Historical metrics/contact repair remains pending |
| Analytics | Aggregate counts exist, but CONFIRMED/SHIPPED do not necessarily mean collected payment; no AI-vs-human attribution; consultant tools use separate approximations |
| Background reminders | Cart job compares Customer UUID to User integer; bargain job order query unscoped and price unsafe; no reliable delivery state |
| Provisioning | Two revisions exist; additive order-action migration is tested, but full initial v2 schema drift still blocks reproducible provisioning |

## Frontend routes and connection status

The root layout installs fonts and Auth/Toast contexts. Dashboard layout checks `/auth/me`, renders desktop Sidebar, Topbar and mobile bottom navigation. Browser session protection is client-side; backend checks remain essential.

| Route (`frontend/src/app/.../page.tsx`) | Connections and limitations |
|---|---|
| `/` | Marketing, EN/KH display state, scenario demos, pricing/ROI interactions; payment/demo state is local, no sales backend connection |
| `/login` | Calls login and AuthContext login; prefilled seeded admin credentials are unsuitable outside isolated demos |
| `/register` | Register -> login -> writes localStorage directly -> onboarding; does not update mounted AuthContext, so route guard redirects away |
| `/onboarding` | Settings/integrations/product requests; catches failures individually and reports setup success; shop name state is not saved |
| `/dashboard/onboarding` | Second setup wizard with image extraction/product calls; advances even on errors and finishes a timer-only simulation |
| `/dashboard` | Analytics/orders/products APIs; retains sample revenue when real revenue is zero, fallback catalog, static operational/trend/billing elements, exports are toast-only |
| `/dashboard/inbox` | Conversations every 4s; active history every 2.5s; takeover/reply APIs; audio and attachment rendering; draft/local modes not enforced, unsigned inbound simulation fails HMAC |
| `/dashboard/knowledge-base` | Products/FAQs API, vision review, manual variants, stock adjustment/delete; incomplete error/loading UX, image draft may have no stock, generic modal accessibility gaps |
| `/dashboard/orders` | Paginated list and waybill API, tabs/search/card/table/print; undefined Input still blocks rendering; backend cancellation is safe for new reservations, but provider mismatch/fallback labels remain |
| `/dashboard/customers` | CRM/search API; fake records replace empty/error result, export only shows toast; message action only claims to open chat |
| `/dashboard/payments` | Reads orders and seller settings, not payment ledger; fake settlements for empty/error data; includes unpaid KHQR orders in volume; merchant ID read from wrong endpoint |
| `/dashboard/analytics` | Summary API; Recharts series/trends and exports are static/toast, no measured AI-vs-human revenue attribution |
| `/dashboard/consultant` | BI endpoint plus consultant chat; chat history not sent; real BI heuristics differ from consultant's stock/profit placeholders |
| `/dashboard/ai-setup` | Calls simulator with no trusted action ID, so it cannot create orders/payments; history/tone limitations remain |
| `/dashboard/integrations` | Saves page/Bakong IDs; no OAuth/token verification, webhook URLs derived from frontend origin, success text overclaims connection/verification |
| `/dashboard/settings` | Tone/active/quota APIs and invite; trust/dual-currency UI not persisted/enforced as implied; invitation contract broken |
| `/dashboard/admin` | Seller list and suspend API; server guards admin, toggle state not enforced in seller workflows |

Shared topbar search/notifications are disconnected; AI state starts active without fetching stored value. Sidebar only filters admin visibility, not `ownerOnly`, and contains static badges/quota/verification claims. Mobile bottom navigation exposes only five routes with no implemented drawer for the rest. Errors often appear only in console or fall back to demos; an error boundary and polite toast live region do exist.

## Planned, missing, or unverified

- **Planned in repo:** fuller omnichannel expansion, subscription billing/ABA Payway, production staff permissions and safeguards, verified courier/payment workflows, bulk broadcasts and richer automation in competitor strategy notes. Competitor descriptions are not TokoAI implementation evidence.
- **Missing:** actual voice cloning/TTS, Messenger/Instagram-specific authenticated ingress/egress, merchant OAuth onboarding, draft approval server state, payment ledger dashboard/API, a separate lead/opportunity/booking pipeline, streaming responses, robust reconciliation/outbox retries.
- **Unverified:** TikTok event contract and delivery, bank-scannable KHQR, bank/courier APIs, Khmer response quality, production schema/indexes/deployment, provider credentials, uptime/latency/throughput, accessibility in a rendered browser, physical-device/touch behavior, external security/dependency advisory status.

Business rules intended for preservation include tenant separation, HMAC ingress, 24-hour dedup, human takeover, short natural Khmer, SKU/stock truth, tenant payment attribution, and correct CRC. Several are currently violated in edge/core paths; see audit IDs before relying on them.
