# Architecture

## Batch 7 messaging boundary ? 2026-11-19

`app/integrations/messaging/` owns documented Messenger/Instagram/optional Telegram wire contracts, authentication, normalization, bounded media and provider failure mapping. TikTok keeps its earlier HMAC/normalized boundary; its actual merchant messaging product contract remains unverified. No second agent, order or message queue was introduced.

Verified raw webhook ? confirmed account/channel/tenant binding ? PostgreSQL event/receipt transaction ? best-effort Redis/ARQ notification ? existing channel-qualified inbound turn ? current automation ticket ? existing RAG/business tools ? existing fenced outbox. Redis markers remain advisory `msg:<durable UUID>` NX EX 86400. A lost notification is recovered from PostgreSQL. Unknown generation/send outcomes stay review-only; five proven-rejection attempts remain the maximum.

New connections are encrypted with AES-256-GCM, separate versioned key IDs and tenant/object/purpose AAD. One connection per provider per shop; a confirmed external account is globally exclusive within that provider and remains reserved after disconnect. Unverified rows cannot reserve another merchant's account. Shared Meta app callbacks resolve only confirmed platform bindings; merchant-owned apps use a connection-specific signed callback. Payload shop IDs never authorize.

Credential replacement/disconnect, takeover, current account/session/staff/shop policy and messaging-window checks fence generation, tools and submission. Missing encryption keys also block queued AI work before quota. Staff assignment is shop-qualified. Incoming history commits while AI is paused. Edits/deletes retain original input, update a projection and pause automation; deletion is terminal. Unmapped receipt watermarks never establish delivery. Bounded receipt recovery rotates unmatched rows fairly using last_checked_at.

`DisabledAdapter` remains the runtime default. The documented provider client and tenant-bound `FixtureProviderAdapter` submit only through an explicit `httpx.MockTransport`; no environment switch enables live delivery. Identity verification is a read-only API capability, not webhook registration, scope approval or sandbox certification. Inbound is off by default with no public activation endpoint. No live webhook or provider was enabled.

Head **20261119_0007**, **22 model tables**; additive migration, no legacy credential import or identity adoption. See [Batch 7 report](../development/batch7-report.md) for current evidence and external gates. Batch 6 remains PAUSED, 13 PASS / 14 BLOCKED.

## Redis8 CI compatibility decision — 2026-11-13

[Redis remediation report](../development/batch6-redis-remediation.md) and [sanitized identities](../development/batch6-redis-resources.json) supersede the earlier Redis replay blocker. Use verified official8.4.8 only in fresh synthetic/CI fixtures to fix AOF-loading EXEC ACL replay loss. PostgreSQL remains business/durable-event authority; Redis/ARQ notify/process only within current tenant/policy/session guards. Default account stays off/permissionless, hashed named account has explicit commands. Direct redis-server avoids optional module autoload; official built-in VectorSets is reported and denied, pgvector remains retrieval storage. Production adoption is an unapplied proposal pending owner/license/data/capacity/backup approval. No changed business services/schema/provider contracts.

## Migrated Alpine evaluation and Redis replay boundary - 2026-11-13

[Integration report](../development/batch6-integration-adoption.md) verifies existing Alpine candidate against fresh head0006/18-table PostgreSQL and Redis,509 application tests, healthy application workers and full synthetic restore. PG client executables remain outside the minimal musl application: two existing client tests use a reviewed cached glibc runner; full custom dump/restore uses the pinned PG16 service. No duplicate business pipeline, schema/architecture change or production image promotion.

Redis transaction replay fails with restricted-default ACL even though individual writes recover. PostgreSQL events/turns/outbox remain completion authority; Redis notifications/markers cannot authorize repeats. Shared runtime recovery now tests scalar plus transaction/zset persistence. Candidate adoption remains blocked until a verified upstream-safe Redis remedy; no permissive ACL change. Runtime readiness200 verifies current connectivity/schema/media/heartbeat, not durable replay or production acceptance.

## Batch6 candidate evaluation boundary - 2026-11-13

Native FastAPI/Python3.12/SQLAlchemy2.0/PostgreSQL/Redis/ARQ/GenAI and all tenant/session/payment/inventory/outbox/automation safeguards remain unchanged. [Finalization](../development/batch6-finalization.md) evaluates supported Alpine3.24 binary-wheel Python runtime, with clean scans/native checks/181 regressions, without adopting it into production Dockerfiles or Debian-specific CI tooling. Frontend source gains the validated official zlib patch; candidate artifacts are test-only, not deployment approvals.

Fresh `infra_only.py` reuses the existing synthetic ownership/private-directory/stop controls. It intentionally leaves the database empty: readiness and application-worker startup fail closed until reviewed migrations. A pure synthetic ARQ job verifies Redis connectivity independently. Empty-database backup/restore and persistence do not certify the18-table transactional/message-ledger schema. No original records, queues, mounts or network are used. Healthy migrated full-stack recovery and production operations remain separate gates; roadmap Batch7 has not started.

## Overnight tooling boundary - 2026-11-13

Native application/database/messaging architecture and business safeguards are unchanged. Runtime and image-scanning tools now share private-state/current-container ownership checks; state-file IDs never independently authorize a signal or image export. Full-runtime build capacity is30GiB. Scans retain unique private evidence and fail closed on invalid inventories while preserving the existing HIGH/CRITICAL/secret policy. Source targets Node24.22.3's verified official image; no patched image was built or certified. Python base/native compatibility and provider enablement remain separately gated. See [overnight-progress.md](../development/overnight-progress.md).

## Batch 7B runtime validation boundary - 2026-11-11

The native Gemini/FastAPI/SQLAlchemy2.0/PG16-pgvector/Redis-ARQ/Next architecture and head0006/18 model tables are unchanged. A separate shared synthetic Compose harness now verifies complete startup, real API authorization/business controls and graceful persistence recovery on internal/no-host-port resources. Test controls are rejected outside test mode; reviewed migrations remain explicit and never run at application startup. Runtime application images are non-root/read-only with no-new-privileges; optional installer tooling is removed. CI adds an unsuppressed local-image gate, currently failing on backend OS/SBOM findings. This is disposable local evidence, not hosted CI or production/provider deployment. See [BATCH_7B_REPORT.md](BATCH_7B_REPORT.md).

## Batch 7A reproducible validation boundary - 2026-11-11

Native Gemini/FastAPI/async SQLAlchemy/PostgreSQL/pgvector/Redis/ARQ/Next behavior and head0006/18 tables are unchanged. pyproject/uv.lock + hash-checked pip exports pin Python3.12 dependencies and SQLAlchemy2.0.54; npm lock/SRI/pinned runtime remain authoritative. Digest-pinned backend builds copy a locked /opt/venv into the same runtime path, preserving non-root operation and worker/probe commands. No build/startup runs migrations.

The CI-only orchestrator owns fresh Internal=true/no-data-port PostgreSQL16/Redis namespaces, separate migrated-app/regression DBs, synthetic fixture credentials and egress-guarded mocked workers/tests. Real durable/payment/inventory/tenant/session/automation guards remain the application authority. Node24/full-SHA/least-privilege workflows have no production secrets/deployments/uploads/caches. Private Compose overlay preserves the existing startup/recovery job with no external service access. Local verification is distinct from hosted/production readiness; see [BATCH_7A_REPORT.md](BATCH_7A_REPORT.md). Original and Step2H retained data/evidence are outside this boundary and remain untouched.

## Batch 6 runtime and operations - 2026-11-10

Native Gemini/FastAPI/SQLAlchemy/PostgreSQL/pgvector/Redis/ARQ/Next architecture is preserved. Browser transport now uses HttpOnly Strict host-only cookies plus exact-Origin/session-bound CSRF; Bearer clients/current DB authorization still work. Frontend token context is an opaque view fence, not a credential. Production requires same-site HTTPS topology and Secure __Host cookies. See [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md).

Compose uses private PG/Redis services, authenticated Redis 7.4.12 AOF, health-dependent startup, private shared media, file secrets, explicit compiled API URL, read-only non-root app containers, safe rotating logs and worker grace > job timeout. Root and backend Dockerfiles share Python 3.12. Startup never applies migrations; schema head/vector/Redis/media/worker probes fail readiness. Shutdown closes async pools. Operational metrics require an independent secret; per-shop reads expose only global counts. Single-worker heartbeat/process-local counters must be redesigned for fleet aggregation before scaling.

Windows/Linux native builds and real PG/Redis/ARQ recovery/backup tests pass; Compose config parses but full Docker/Alpine/remote CI remain unverified. No TLS ingress, remote metrics/pager/off-site backup deployment or provider adapter was enabled. Node remains official 24.22.2 pending the announced unavailable November 11 HIGH patch. Head 0006/18 tables and deterministic business authority remain unchanged. Full evidence: [BATCH_6_REPORT.md](BATCH_6_REPORT.md).

## Batch 5 reporting and frontend compatibility (2026-11-10)

The native FastAPI/async SQLAlchemy/PostgreSQL/Redis/ARQ/Google GenAI architecture is preserved. No new database table, migration, service deployment or provider adapter was added. Existing settlement/stock/outbox/fulfillment/policy services remain authoritative and disabled provider boundaries remain unconditional.

services/merchant_reporting.py is a read-only projection of the existing bank/COD ledger and durable turns. Analytics, receipt pagination, CRM funds and consultant tools consume this evidence instead of status strings, cached legacy counters or synthesized margins. Tenant/channel/buyer joins remain explicit; historical records are not rewritten. Independent queries provide current reporting reads, not a certified accounting snapshot or reconciliation of legacy history.

Next 16 App Router / React 19 client flows keep authenticated Axios and private image blobs. Session-qualified abortable merchant queries distinguish loading/empty/error/denied states; settings and onboarding reuse current backend operations. Official flat lint configs, rule compatibility adapters and narrow matcher overrides preserve checks. Turbopack is used; automatic JSX and generated type includes follow the official upgrade guidance. No Cache Components, React Compiler, middleware/proxy rewrite or theme redesign was introduced.

Node 24.22.2/npm 11.19.1 and the lockfile are pinned for CI/Docker. The forthcoming November 11 Node HIGH patch remains a runtime release blocker even though npm audit is clean. Local Windows results do not establish Linux/container/production readiness. See [BATCH_5_REPORT.md](BATCH_5_REPORT.md).

## Batch 4 C/D service boundaries (2026-11-10)

services/fulfillment.py owns deterministic manual parcel transitions, idempotency, audit receipts, exact COD owner attestations and scoped order views/financial predicates. integrations/logistics.py has only DisabledCarrierAdapter and conservative mock-result classification; legacy direct booking helpers refuse to send. No endpoint, credential or runtime flag enables a live carrier.

lock_operating_shop orders locks owner -> actor -> shop -> order, rechecks role/membership/session, and shares serialization with checkout/cancellation/payment. Parcel effects never mutate stock; checkout reserves it and safe pre-handover cancellation releases it once. COD receipt and CRM credit share one transaction and unique references. Future real carrier submission requires a verified contract and durable pre-I/O booking claims; the disabled/mock transaction is not live crash-safety proof.

Native Gemini/FastAPI/PostgreSQL/Redis and A10 durable messaging remain unchanged. Head 0006 adds three tables and independent order lifecycle (18 tables). Next App Router/React/design tokens/fonts remain; dependency installation is lockfile-driven, build type/lint gates are restored, and Windows standalone serving is verified. Docker/remote CI/Linux execution remains unverified locally; CI adds Windows/Linux and a failing dependency-audit gate. Current deployment blockers and exact evidence: [BATCH_4_REPORT.md](BATCH_4_REPORT.md).


## Batch 4 Sub-batch B - durable worker boundaries (2026-11-09)

Current input flow is signed bounded normalized event -> PostgreSQL unique inbound_event commit -> HTTP acknowledgment -> best-effort Redis SET NX EX/ARQ lane notification. PostgreSQL is the recovery/completion authority. Cron scans bounded shop pages, then tenant-scoped pending rows; Redis interruption leaves those rows intact. ARQ keep_result=0 permits repeated notifications without using result retention as the completion ledger. Legacy Redis buffering uses atomic Lua drain/delete but is no longer the sales input authority.

A separate PostgreSQL transaction holds only a per-shop/channel/buyer advisory lock across processing. Immutable turn membership and run/lease fences use separate short work transactions so human takeover can acquire account/shop/conversation locks during model I/O. Stable turn IDs feed sales action keys. Quota reservation precedes STT/model. A durable generation checkpoint makes post-checkpoint crashes review-only; pre-generation retries retain the batch/action identity. Old raw jobs with unknown completion are quarantined, never regenerated.

automation.finish commits either a draft or a pending Message plus OutboundMessage together with completed turn state. Dispatcher persists a sending claim/DeliveryAttempt before any adapter invocation, then rechecks current owner/shop/conversation/staff/session/FAQ/policy under the existing locks through bounded submission. Definite rejection can retry within limits; expired sending, timeout or unverified acknowledgment becomes review_required and pauses AI. No recovery path retries an ambiguous submission. Owner review records no delivery assertion.

Only DisabledAdapter exists in production; tests inject mock contracts. The old send_message entry point refuses direct sends. Provider accepted requires an adapter-validated message ID, and never means delivered/read. CAUTIOUS/BALANCED/AUTOPILOT and all existing payment/inventory/tenant checks remain. The normalized inbound shape and provider acknowledgments still need official contract verification before real integration; webhook latency remains a target awaiting measurement. Head 0005 provides 15 tables. C courier/COD and D frontend recovery remain next; [BATCH_4_REPORT.md](BATCH_4_REPORT.md) has deployment prerequisites.

## Batch 4 Sub-batch A - migration boundary (2026-11-09)

A07 now has a complete tested migration path to head 20261109_0004. alembic/env.py loads all model metadata, uses native asyncpg/SQLAlchemy async engine with NullPool and deterministic disposal, and accepts an injected connection for real migration tests. Data-dependent reconciliation requires an online reviewed connection; offline --sql fails explicitly. No application startup migration was added.

0003 receives only the missing nullable User.shop_id compatibility prerequisite and duplicate-identity diagnostics. 0004 is a frozen schema snapshot plus transactional validation/reconciliation; it does not import mutable ORM metadata for historical DDL. Existing source fields remain available for review. A five-second lock timeout and a write-blocking migration lock prevent data checks racing with writes; a planned maintenance window is required, especially for vector index creation.

Database constraints now bind order -> checkout user -> qualified CRM and payment -> order within a shop; conversations bind to the actual owner/shop and bargain product owner. Integer User and UUID Customer are connected explicitly rather than conflated. New services populate exact verified associations; legacy unknowns remain quarantined. Existing native Gemini/FastAPI/PostgreSQL/Redis and business service transaction/policy boundaries are unchanged.

Sub-batch B durable messaging/outbox and C courier/COD remain next. No provider behavior, real delivery or production migration is verified here. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md).

## Batch 3 service boundaries (2026-11-09)

This section supersedes dated behavior below. [BATCH_3_REPORT.md](BATCH_3_REPORT.md) records validation and deployment blockers.

- core/auth.py verifies JWT identity/expiry/session version and loads current database authorization through a separate get_auth_db session; protected route transactions keep their own get_db session. core/tenancy.py enforces active accounts, current staff membership, active shops and the owner's single shop. JWT role/admin claims cannot confer permissions.
- core/login_limit.py uses atomic Redis Lua budgets shared by API replicas (hashed IP/account keys, finite TTL, two-second fail-closed deadline); API startup validates JWT configuration before serving. Authenticated logout/suspension revoke sessions. Private UI session/profile refresh and media fetches use the existing Axios client.
- services/automation.py and PolicyTicket bind owner/shop/conversation/channel/buyer plus policy epochs. Inbound worker, RAG tools, checkout and outbound finish use this boundary. Owner/shop/conversation locks order current automation actions against settings, admin shop/seller suspension and human takeover. Manual staff replies also take over and record failures truthfully.
- Database composite identities replace implicit omnichannel platform IDs; one owner has one shop. CRM joins require shop/channel. Quarantined legacy rows cannot be inferred into current identities. Unverified social ingestion and unsafe follow-up jobs are disabled.
- ProductImage + product-image.ts fetch private assets with the authenticated API client and own blob lifetimes. API origins are validated before attaching JWT headers. No public filesystem mount or JWT URL parameter is introduced. Existing private storage/remote media validation and deterministic payment/inventory services remain.
- Revision 0003 adds auth/shop/policy and identity fields/constraints without guessing history. It is not a full initial schema migration repair. Delivery idempotency, outbox/retry, provider contracts, secrets encryption and deployment readiness remain open.

## Batch 2 service and storage boundaries

- core/tenancy.py resolves fresh active OWNER/AGENT identities. Persona and uploads require OWNER; assigned staff may read their shop images and operate orders. Multiple shops for an owner fail closed in sensitive owner flows pending reviewed reconciliation.
- services/orders.py owns checkout and status transactions. Locks use account -> shop -> conversation/order -> product/customer. Account/shop locks serialize checkout, cancellation, fulfillment and the existing payment service for the same shop. Explicit product/variant reservation snapshots and stock_released prevent duplicate/guessed restoration.
- Worker derives action_id from sorted inbound message IDs; run_agent passes it to the service, never exposes it as an LLM argument. Orders store action_key/request_fingerprint and a unique shop/action constraint. Model tool failures return deterministic non-success wording. Cancelled actions cannot reserve again.
- services/media.py stores validated JPEG/PNG/WebP under UPLOAD_ROOT/owner_UUID/asset_UUID.ext (default var/media, ignored by Git). Size/pixel/format/animation checks and re-encoding precede exclusive filesystem creation. No filenames, local media paths, redirects or environment proxies are trusted.
- MEDIA_ALLOWED_HOSTS is an explicit JSON list, empty by default. Only approved HTTPS/443 hosts with globally routable resolved addresses may be fetched; the request pins the validated IP and original TLS hostname, streams within limits and rejects redirects/compressed responses. Image and STT paths share this boundary.
- 20261109_0002 adds nullable order action keys/fingerprints, stock_released and uniqueness. This narrow additive migration was exercised on old-shaped disposable orders without losing rows. It does not repair other v2 schema drift; no live upgrade occurred and history-dropping downgrade is deliberately refused.

Existing callbacks remain disabled; manual payment attestation remains centralized and tested. Courier fabrication, full draft approvals, delivery retries and old customer identity constraints remain release blockers.

Baseline `ab7facd`, updated 2026-11-09 after Phase 1 batch 2. Diagrams show code paths, not verified deployment health.

## Services and boundaries

```mermaid
flowchart TD
    UI[Next.js merchant UI] -->|Axios and bearer JWT| API[FastAPI app.main]
    TikTok[TikTok event sender] -->|HMAC webhook| API
    API -->|enqueue raw bytes| ARQ[Redis ARQ queue]
    ARQ --> Worker[ARQ process_tiktok_message]
    Worker <--> Cache[Redis dedup debounce and history]
    API <--> DB[(PostgreSQL and pgvector)]
    Worker <--> DB
    Worker --> Agent[Python RAG and tool branches]
    Agent <--> DB
    Agent --> Gemini[Google GenAI API]
    Worker --> Sender[TikTok HTTPX text sender]
    Sender --> Outbound[TikTok outbound API]
    API -->|vision persona simulation consultant| Gemini
    Bank[Payment callback sender] -->|disabled with HTTP 503| API
    API --> Courier[Courier adapter with simulated success fallback]
```

`app/main.py` registers 15 routers, CORS, an in-memory rate limiter, a bounded upload-body middleware, and a process-only `/health`. No public static mount exposes uploads; product images use authenticated reads from private storage. No service readiness check, startup migrations, or application lifespan shutdown/disposal is implemented.

`app/core/db.py` exports `engine`, `AsyncSessionLocal`, and `get_db`; sessions use `expire_on_commit=False`. Configured pool is 20 connections plus 40 overflow **per process**, not a deployment-wide cap. `app/core/redis.py` owns a decoded Redis client and lazily initialized global ARQ pool. Worker code uses its own imported Redis client rather than the supplied ARQ `ctx` pool.

## Communication and persistence

- Browser requests target `NEXT_PUBLIC_API_URL`, otherwise localhost port 8000 under `/api/v1`. Axios reads a JWT from local storage for each request; 401 removes it and redirects to login. There is no Next.js backend proxy or server-side session boundary.
- TikTok HTTP ingestion does HMAC and ARQ enqueue only. It is not a Redis Stream implementation despite README wording. No webhook payload schema validates nested provider events; worker expects a flat envelope.
- ARQ task combines queue orchestration, tenant resolution, persistence, escalation, quota, AI, and delivery. Redis list memory stores six strings for one hour; PostgreSQL stores durable messages. The debouncer adds at least 2.5 seconds to processing.
- `rag.py` opens its own session, including when called by the simulator wrapper that accepts a `session` argument. Tool mutations commit before final text generation and before delivery. There is no transactional outbox connecting order/payment effects and message delivery.
- ORM has 11 tables; the migration has 9 older definitions. Products/FAQs/conversations belong to an owner, while orders/users/customers/personas/payment transactions belong to a shop. Secure order/image/persona operations resolve current membership rather than treating staff ID as owner ID. See [DATABASE_AND_API.md](DATABASE_AND_API.md).

## Workflows outside inbound DMs

| Workflow | Boundaries and persistence |
|---|---|
| Manual reply | Inbox route checks conversation owner, sets takeover, commits human message, attempts TikTok send and Redis update; delivery exceptions are hidden |
| Product enrichment | Active owner -> bounded validated image -> pixels-only re-encoding -> opaque private owner path -> vision draft (thread-offloaded SDK); authenticated image API; separate catalog creation |
| Persona learning | Ingest and profile GET/PUT now check current active owner and one owned shop; staff cannot read or change configuration. PUT locks account/shop until commit |
| Simulation | No trusted event ID is supplied, so checkout cannot mutate orders; receipt settlement remains disabled. Full simulator isolation and other AI gates still need work |
| Bank notification | Disabled with 503 before parsing or DB access; no supported provider verification contract |
| Receipt tool | Returns deterministic pending-verification wording; incoming message/media remains unverified evidence; no financial mutations |
| Manual settlement | Owner API -> centralized payments service; current active owner and exact tenant/order/buyer/amount checks; row locks and unique reference; atomic ledger/order/CRM commit |
| Fulfillment | Non-COD orders require a full MANUALLY_CONFIRMED ledger entry; historical OCR VERIFIED entries cannot authorize shipping. Courier adapters still fabricate success (A13 unresolved) |
| Comment capture | Public synchronous route finds a shop, creates CRM/chat records, attempts a TikTok DM; public reply is only returned in JSON |
| Merchant intelligence | Analytics SQL computes totals/velocity; consultant has separate, less accurate query/tool implementations |

`WorkerSettings` registers `process_tiktok_message`, hourly cart reminders (`minute=0`), and bargaining reminders at minutes 15 and 45. These jobs are partial/buggy; schedules do not prove messages are sent correctly.

## Deployment and configuration

Compose defines PostgreSQL, Redis, backend, worker, frontend; ports 5432, 6379, 8000, 3000 are host-published. PostgreSQL and Redis have named data volumes; uploads do not. There are no health checks, migration service, TLS/reverse-proxy configuration, backups, or shared upload/object storage in the checked-in deployment.

`Dockerfile.backend` copies the repo into a Python 3.12 image and runs Uvicorn; worker overrides the command with ARQ. Frontend uses Node 20 multi-stage standalone output, but API URL is only provided as Compose runtime environment: browser `NEXT_PUBLIC_*` values are compiled during build. A production build can retain the localhost fallback. Compose `depends_on` establishes startup order, not service readiness.

Configuration names (values deliberately omitted):

| Source | Names |
|---|---|
| Pydantic `Settings` / `.env.example` | `JWT_SECRET_KEY` (SecretStr, no default signing key), `DATABASE_URL`, `REDIS_URL`, `GEMINI_API_KEY`, `TIKTOK_APP_SECRET`, `TIKTOK_ACCESS_TOKEN`, `BAKONG_MERCHANT_ID`, `BAKONG_ACCOUNT_NAME` |
| Direct process environment | `FRONTEND_URL`, `JNT_API_URL`, `JNT_API_KEY`, `JNT_CUSTOMER_CODE`, `VET_API_URL`, `VET_API_TOKEN` |
| Browser/build | `NEXT_PUBLIC_API_URL`, `NEXT_TELEMETRY_DISABLED` |
| Compose database | `POSTGRES_PASSWORD` |

Auth now reads JWT_SECRET_KEY from Pydantic settings and returns 503 for token issuance/verification without at least 32 bytes. No actual signing key was generated or changed. `BaseSettings(env_file='.env')` does not populate `os.environ`; logistics and `services/gemini.py` still read direct environment variables and can behave differently locally. Their template configuration remains incomplete. No actual secret values were examined or copied into this context.

## Design decisions and unresolved choices

Preserve native GenAI, explicit SQL, async queue separation, localized Khmer prompts, tenant scoping, and merchant handoff. The rationale lives in `docs/why_no_langchain_and_langgraph.md`; its performance/security guarantees overstate current verification.

Confirmed 2026-11-09 by the user: **one shop per owner**. Existing multi-shop data must be reviewed before adding the constraint; no shops were deleted/merged in this batch. Payment decision: until a supported bank contract exists, callbacks stay disabled and only an independently checked owner attestation may settle a full USD transfer. Do not infer verification from OCR or historical VERIFIED ledger rows. This service uses existing columns and the existing unique bank_ref_id constraint; no schema upgrade was performed.

Future decisions still include channel-qualified identity, verified bank contracts and KHR acceptance, inventory reservation lifecycle, simulator isolation, delivery retry/outbox semantics, and UI authority drift. Manual payment is not proof of bank integration or pilot readiness. Real concurrency was checked on disposable PostgreSQL 17/pgvector; CI is configured for pgvector/PostgreSQL 16, but that CI run has not occurred in this session.

Batch 2 storage note: .dockerignore excludes both var/media and legacy app/static/uploads so private images are not embedded in build contexts. Custom UPLOAD_ROOT locations must also stay outside build contexts or be explicitly excluded. The fetcher explicitly rejects multicast/NAT64 ranges as well as non-public addresses; tests cover these despite is_global classifications.
