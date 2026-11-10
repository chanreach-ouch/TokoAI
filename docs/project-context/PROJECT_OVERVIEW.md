# Project overview

## Batch 6 implementation update - 2026-11-10

Browser sessions now protect JWTs in HttpOnly Strict cookies with exact-Origin/session-bound CSRF, authoritative DB revocation and safe private-view guards. Backend dependency findings are remediated with targeted published fixes; npm and installed Python audits are zero. Node's announced November 11 HIGH release remains unavailable, so published 24.22.2 pins stay unchanged.

Implemented operations include readiness/safe logging/restricted metrics/alert rules, private authenticated Compose design and exclusive logical backup/disposable restore tools. Real PostgreSQL/Redis/ARQ crash/AOF restart and synthetic migrated backup recovery pass; native Windows/Linux frontend builds/tests and fixture browser checks pass. Docker daemon/Alpine/remote CI, real TLS/monitoring/off-site recovery and provider sandbox evidence remain unavailable/unverified. No real provider, merchant migration or production deployment occurred. Native architecture, one shop per owner, head 0006/18 tables and all earlier business guards remain. See [BATCH_6_REPORT.md](BATCH_6_REPORT.md).

## Batch 5 implementation update (2026-11-10)

Merchant views now use recorded API data rather than demo fallbacks. Dashboard, analytics, customers and receipts separate owner-attested funds from unpaid/legacy/COD states; AI-assisted sales require durable tenant-qualified provenance. Configuring identifiers is not verifying an integration. Both onboarding routes share persisted setup with no fabricated sale or failed-save advancement. Unknown historical costs/profit and drop-off reasons are explicit. Existing native architecture, one shop per owner and all security/transaction/provider-disabled boundaries remain.

The frontend moves to Next 16.4.6 / React 19.3.1 / ESLint 10.14.0 / Node 24.22.2; npm audit is zero. Tests/builds pass locally as recorded in [BATCH_5_REPORT.md](BATCH_5_REPORT.md). The announced November 11 HIGH Node security update, real provider verification, operational rehearsal and remaining legacy/recovery/returns work still block release. No application migration or deployment was performed; head 0006 / 18 tables remains.

## Batch 4 C/D update (2026-11-10)

TokoAI now has audited manual fulfillment while live carrier integration remains disabled. Preparation, actual courier handover, delivery and owner-attested receipt of full USD COD funds are separate; dispatch/delivery never credits payment. Exact inventory/payment/tenant/session safeguards and all earlier durable messaging/security work remain. Historical shipping data is preserved as unverified, not converted into fabricated success.

The frontend dependency/SWC/type/lint/build blockers are repaired with a reproducible lockfile and restored build gates. Windows standalone and three fixture-only Chromium workflows pass. Head 0006 provisions 18 tables; no application/staging/production migration or deployment occurred.

This is not launch approval: dependency audit has 14 advisories including one critical, unsupported Next 14 needs a supported upgrade, and provider contracts/operations/A12 demo-state cleanup remain. [BATCH_4_REPORT.md](BATCH_4_REPORT.md) records evidence, exact files and next priorities.


## Batch 4 Sub-batch B update (2026-11-09)

TokoAI now persists normalized signed inbound events and immutable processing turns in PostgreSQL, with Redis/ARQ as recoverable notifications. Eligible output is an atomic pending chat/outbox intent with claimed attempt history, bounded safe rejection retries and current tenant/session/policy checks. Uncertain generation/submission stops for human review without sales replay. Manual reply request IDs prevent duplicate commands; inbox labels expose saved, disabled, failed, retry and uncertain outcomes.

The user explicitly approved this provider-disabled implementation. Production messaging has no enabled adapter; mock provider acceptance is never represented as delivery. Official provider contracts, pre-ledger cutover reconciliation, latency measurement and production operations remain open. A07 is preserved; head 0005 provisions 15 tables. Native Gemini/FastAPI/PostgreSQL/Redis and one shop per owner remain. Next: C/A13 courier/COD, then D/frontend recovery. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for evidence and prerequisites.

## Production roadmap update - Batch 4 Sub-batch A (2026-11-09)

A07 database provisioning/reconciliation is now implemented for the supported initial/current schema paths and validated on disposable PostgreSQL/pgvector. New installations reach all 11 ORM tables through Alembic; known legacy upgrades preserve source records and fail for incompatible or ambiguous data. Integer checkout users and UUID CRM customers are explicitly linked through tenant/channel identity. One shop per owner and batches 1-3 safeguards are preserved.

This completes only Batch 4 Sub-batch A. Durable messaging (B), courier/COD correctness (C), frontend build recovery (D) and real deployment/provider readiness remain. No staging/production migration or deployment took place. Read [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for the handoff.

## Production roadmap update ? Phase 1 batch 3 (2026-11-09)

The native Gemini/FastAPI/PostgreSQL/Redis architecture and one-shop-per-owner policy are preserved. Requested auth, tenant/channel isolation, automation controls and private product image delivery are implemented; [BATCH_3_REPORT.md](BATCH_3_REPORT.md) contains evidence and exact files.

Active database account/role/membership records authorize requests. Buyer automation follows persisted pause/trust/takeover policy with epochs and transactional enforcement; suspended accounts or shops cannot automate. CAUTIOUS drafts, BALANCED sends exact stored FAQs only and drafts other replies, and AUTOPILOT uses validated sales tools. No mode can verify payments or bypass inventory/tenant checks. Unknown legacy identity data and unverified background/provider paths remain disabled/quarantined.

This is still an unreleased security increment. Full migration/schema reconciliation, durable processing/delivery, real provider/carrier validation, operational readiness and pre-existing frontend validation errors remain. No merchant database, live bank/model/messaging/carrier or production deployment was used for validation.

## Phase 1 batch 2 implementation

A03 persona ownership, A04 image storage/media safety, and A06 deterministic inventory are implemented and regression-tested. New order/cancellation logic lives in services/orders.py, reused by the Gemini branch and merchant status endpoint. Runtime checks require one authorized shop per owner; the database owner uniqueness constraint remains pending reconciliation.

A customer purchase now requires exact SKU, one available variant, quantity 1-100, valid phone/address/supported city and current AUTOPILOT/unpaused policy. All reservation/order/contact/CRM effects commit together. Model discounts have no authority: mismatched prices or unapproved negotiated quotes stop checkout. Trusted worker event IDs prevent repeat order actions. Simulator/direct calls without one cannot create orders.

Private sanitized catalog images are read through authenticated API requests. Existing frontend img tags require a future authenticated-image adapter; no frontend source was changed. Legacy /static uploads remain on disk but are no longer publicly served. Real provider/media-host and bank/courier acceptance remains unverified.

Updated 2026-11-09 after Phase 1 batch 2; commit baseline `ab7facd`, with uncommitted implementation changes. Paths below are repository relative. Confirmed product policy: one shop per owner; schema enforcement is pending.

## Purpose and users

TokoAI aims to help Cambodian retailers convert social-media inquiries into orders while human staff are offline. It addresses slow replies, mixed Khmer/English/Romanized Khmer messages, stock questions, bargaining, payment collection, and delivery details. The repository's abandonment and latency figures are product claims/targets, not measurements validated by this audit.

Primary users are shop owners; staff agents and platform superadmins have account roles. Buyers interact through messages rather than logging into the merchant dashboard. Products range from the older audio-accessory examples to fashion/beauty demo catalogs; this is a general retail engine, not an audio-only product.

## What the code does

1. Merchants register/login, configure shop/channel identifiers and tone, and add products manually or through image metadata extraction. Product creation generates a vector; FAQs become prompt context.
2. `POST /api/v1/webhooks/tiktok/` checks an HMAC signature and queues the raw request for ARQ. The worker expects a flat event with message, sender, and recipient identifiers.
3. The worker deduplicates, batches rapid messages, optionally transcribes audio, resolves the shop, stores conversations/messages/customers, and checks human takeover, escalation keywords, and a message quota.
4. `app/agent/rag.py:run_agent` combines product matches, CRM, persona, FAQs, and history. Gemini can reply or request order creation, negotiation, acknowledgment of unverified receipt evidence, or human escalation. Receipt handling cannot settle payments.
5. Orders persist with stock deduction and COD or KHQR data. Automated bank callbacks are disabled (503). A new owner-only API and centralized service allow explicit manual USD payment confirmation after checking current account, shop, merchant, order, buyer, amount and reference. This is owner attestation, not bank verification.
6. Merchant pages expose inbox/replies, orders/dispatch, catalog, customers, analytics, consultant, integrations, settings, simulator, and admin seller controls.

These paths exist in source; they do not constitute a verified production sales lifecycle. In particular, full trust/draft modes remain incomplete, live bank verification is disabled, migration provisioning is incomplete, and outbound delivery can fail silently.

## Actual stack

| Layer | Repository evidence |
|---|---|
| Backend | Python 3.12 in `Dockerfile.backend`; FastAPI/Uvicorn; Pydantic settings |
| Database | SQLAlchemy async engine/asyncpg; PostgreSQL 16 pgvector image; JSONB and 768-dimensional vectors |
| Queue/cache | Redis 7; ARQ worker and cron; `redis.asyncio` for cache/debounce/dedup |
| AI | `google-genai`, v1beta clients; `gemini-2.5-flash`; product embeddings `gemini-embedding-001`; persona embedding `text-embedding-004` |
| Auth/security | Direct bcrypt, PyJWT HS256, HTTPBearer, HMAC-SHA256, SlowAPI memory limiter |
| Payments/media | Custom TLV+CRC KHQR, `crccheck`, `qrcode`, Pillow; HTTPX for outbound media/API traffic |
| Frontend | Next.js **14.2.15**, React 18 ranges, TypeScript 5 range, Tailwind 3.4.1 range, Axios, React contexts, Lucide, Recharts |
| Fonts/components | Local `@fontsource/inter` and `@fontsource/kantumruy-pro`; custom `design-system.tsx` plus separate UI primitives |
| Operations | Docker Compose; Alembic; GitHub Actions backend pytest/frontend build |

Most Python dependencies are unpinned. Both Google SDK package names are listed, but active code imports `from google import genai`. Runtime code uses `redis.asyncio`, not the separately named legacy aioredis package. The older root `Dockerfile` uses Python 3.11 and is not the Compose backend image. Frontend image stages use Node 20.

## Implementation status

The project has substantial application code and an established merchant UI, with recent v2 work in persona, STT, bargaining, receipt transactions, and BI. Phase 1 batch 1 removes untrusted settlement paths and adds tested manual settlement. It remains development-stage with significant production blockers, including other critical tenant/upload/inventory issues and migration drift. No deployment or provider credentials were exercised. See CURRENT_STATE for the updated test results and FEATURES_AND_STATUS/TECHNICAL_AUDIT for remaining gaps. Payment confirmation currently has an API/Swagger workflow, not a dashboard control.

No separate lead/opportunity/booking pipeline is implemented. Leads are represented as customer/conversation records, including comment-origin notes. Messenger has fields and partial routing; Instagram has descriptive/schema labels only. TikTok itself has an outbound implementation whose live contract/delivery was not verified.
