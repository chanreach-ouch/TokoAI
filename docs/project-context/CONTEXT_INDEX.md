# Project context index

## Latest: Batch 6 available work implemented; external release gates remain (2026-11-10)

Read [CURRENT_STATE.md](CURRENT_STATE.md), [BATCH_6_REPORT.md](BATCH_6_REPORT.md), [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md) and [PROVIDER_READINESS.md](PROVIDER_READINESS.md) first. Browser HttpOnly/CSRF sessions, targeted Python CVE fixes, readiness/safe logs/metrics/alerts, guarded backup restore and hardened Compose configuration are implemented. Native architecture and batches 1-5 safeguards remain.

298 backend/no skips (128 PG, three real Redis with overlap), 22 frontend unit, nine fixture Chromium flows; Windows/Linux type/lint/build and npm/Python audits pass. Real ARQ crash/AOF restart and migrated synthetic restore pass. Compose config parses; Docker execution/Alpine/remote CI and provider sandboxes remain unverified. Node 24.22.2 remains pinned until the announced November 11 HIGH patch exists. No deployment, merchant migration, schema deletion or provider enablement occurred. Older dated sections below are historical.

## Latest: Batch 5 implemented; release still blocked (2026-11-10)

Read [CURRENT_STATE.md](CURRENT_STATE.md), [BATCH_5_REPORT.md](BATCH_5_REPORT.md) and [BATCH_5_DEPENDENCIES.md](BATCH_5_DEPENDENCIES.md) first. Supported Next/React/tooling and Node pins replace the old dependency blocker; full npm audit is zero. Requested A12 merchant views use recorded APIs and receipt/turn evidence with honest states, actual exports, saved-only setup and unverified/disabled provider status. No fabricated merchant records/charts or failed-save success paths remain in that scope.

284 backend tests (124 PostgreSQL), 20 frontend regressions, 8 fixture Chromium flows and type/lint/production build pass locally. Two Redis tests skip; broad Ruff retains 112 findings. Head 0006 / 18 tables, native architecture and all batches 1–4 transaction/auth/tenant/media/policy/durability/fulfillment safeguards remain. No application migration, provider enablement or deployment occurred.

Release is blocked by Node's forthcoming November 11 HIGH update and the preserved provider/operations/legacy/recovery gaps. Next: apply that security patch when available, then provider-contract/sandbox and production-operation rehearsal. Older sections below preserve dated history.

## Latest: Batch 4 A–D implementation complete; launch blocked (2026-11-10)

Read [CURRENT_STATE.md](CURRENT_STATE.md) and [BATCH_4_REPORT.md](BATCH_4_REPORT.md) first. C/A13 now has provider-disabled audited manual fulfillment and owner-only COD receipt; D's dependency/type/lint/SWC/build failures are resolved. A07, A10, batches 1–3, private images, one shop per owner and disabled messaging remain preserved. Head 0006 / 18 model tables; legacy values stay unverified.

266 backend tests (111 PostgreSQL), 13 frontend regressions and 3 fixture-only Chromium flows passed. Native Windows production/standalone build, TypeScript and lint pass without suppression. Real Redis/Docker/Linux/remote CI remain unavailable or unexecuted locally. npm audit fails with 14 advisories (one critical); CI surfaces that failure. Broad Ruff has 128 existing findings. Next: supported dependency migration/audit remediation, A12 truthful remaining UI, provider verification and launch operations. No deployment or staging/production migration was performed. These sections supersede older pending C/D and frontend-failure statements below.


## Latest implementation: Batch 4 Sub-batch B (2026-11-09)

Read [CURRENT_STATE.md](CURRENT_STATE.md) and [BATCH_4_REPORT.md](BATCH_4_REPORT.md) first. A07 remains verified; A10 now has durable PostgreSQL ingestion/turns/outbox/attempts, conservative recovery, tenant/session/policy enforcement and truthful inbox states. **The user approved provider-disabled implementation; the historical approval question below is resolved. Live messaging remains disabled and unverified.** Unknown submissions require owner review; old raw jobs/uncertain generation never replay sales tools.

Latest head **20261109_0005**, **15 ORM tables**. Prior security/commerce/private-image controls remain. Current sections supersede historical claims below. Resume **Sub-batch C (A13 courier/COD), then D (frontend dependency/type/lint/SWC/build recovery)**. Provider-contract verification, pre-ledger cutover reconciliation, backup/migration rehearsal and production operations remain release work; no staging/production migration or provider use occurred.

## Historical handoff: Batch 4 Sub-batch A (2026-11-09)

**Historical A07 approval pause (resolved):** the provider contract could not be verified, so implementation paused as required. The user subsequently approved provider-disabled/mock-tested A10 with manual review of ambiguous submissions. Current B implementation and remaining provider limits are documented above and in BATCH_4_REPORT.md.

Read [CURRENT_STATE.md](CURRENT_STATE.md) and [BATCH_4_REPORT.md](BATCH_4_REPORT.md) first. A07 schema reconciliation and full real Alembic provisioning/upgrade tests are implemented; all batches 1-3 security controls remain. Latest head: 20261109_0004. Unknown legacy identity/money/data requires explicit review, never inferred merging or deletion.

**Resume with Sub-batch B (A10 durable messaging), then C (A13 courier/COD), then D (frontend build recovery).** These are not completed by the Sub-batch A handoff. Existing frontend failures and provider/delivery/operations gaps remain release blockers. New dated sections supersede the older baseline statements below.

## Latest implementation: Phase 1 batch 3 (2026-11-09)

Start with [CURRENT_STATE.md](CURRENT_STATE.md), then [BATCH_3_REPORT.md](BATCH_3_REPORT.md) for the exact file manifest, evidence, migration requirements, remaining risks and next batch. New top sections in each document supersede conflicting dated batch 1/2/baseline statements below; old evidence is retained as history.

A05 current database authorization/revocation/login protection, A08 shop/channel isolation, A09 enforced draft/FAQ/validated-tool policy and private-image frontend delivery are now implemented. Existing payment/upload/checkout/restoration controls are preserved. One shop per owner remains confirmed. Production remains blocked by A07 schema reconciliation, A10 delivery/queue durability, real provider/carrier contracts and unrelated frontend validation failures.

## Latest implementation: Phase 1 batch 2 (2026-11-09)

Read CURRENT_STATE first for the handoff. Persona GET/PUT/ingest is active-owner-only; staff can only access their assigned shop's order/image operations. New uploads are validated/re-encoded into private tenant storage; public /static serving is removed, including legacy upload URLs. Remote media is default-denied; approved HTTPS hosts use public-IP validation, pinned DNS/TLS, byte limits and no proxy/redirects/local files.

Checkout now uses services/orders.py with strict exact SKU/variant/contact validation, AUTOPILOT/takeover checks, atomic stock/order/CRM changes, server event IDs and shop-scoped unique action keys. Cancellation restores only an exact new reservation once; legacy, paid, shipped or altered reservations fail closed. Migration 20261109_0002 must be reviewed/applied to known staging before deployment. No production database was touched. Existing payment safety remains intact.

Last updated: **2026-11-09 (Asia/Bangkok)** after Phase 1 batch 2. Commit baseline: `ab7facd5135c25703e65a23340104a99bf6fbcd3` (2026-11-06), plus working-tree implementation/documentation changes. The original documentation-only audit is preserved with dated remediation status.

Read this file and [CURRENT_STATE.md](CURRENT_STATE.md) before substantial development. Then select the documents relevant to the change:

| Document | Read when |
|---|---|
| [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | Learning purpose, users, stack, and main workflows |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Changing service boundaries, queues, deployment, or integrations |
| [AI_AGENT_WORKFLOW.md](AI_AGENT_WORKFLOW.md) | Changing prompts, retrieval, tools, memory, voice, or model calls |
| [DATABASE_AND_API.md](DATABASE_AND_API.md) | Changing schemas, auth, tenant scoping, API contracts, or migrations |
| [FEATURES_AND_STATUS.md](FEATURES_AND_STATUS.md) | Determining what exists versus partial/planned work; frontend route inventory |
| [TECHNICAL_AUDIT.md](TECHNICAL_AUDIT.md) | Prioritizing fixes, checking evidence and validation limits |
| [DEVELOPMENT_GUIDELINES.md](DEVELOPMENT_GUIDELINES.md) | Implementing and validating changes safely |
| [CURRENT_STATE.md](CURRENT_STATE.md) | Resuming work, identifying blockers and next steps |
| [CODEBASE_MAP.md](CODEBASE_MAP.md) | Finding files, functions, entry points, and common change locations |

Essential facts:

- TokoAI is a Cambodian social-commerce sales agent with a merchant dashboard, not a generic chatbot. Google GenAI and explicit Python/SQL orchestration implement the agent; no LangChain/LangGraph.
- API: `app.main:app`; worker: `app.worker.worker.WorkerSettings`; UI: Next.js App Router in `frontend/src/app`.
- TikTok webhook verifies HMAC and queues bytes. The worker debounces for 2.5 seconds, persists chat/CRM, checks takeover/quota, retrieves inventory, runs tools, and attempts a text DM.
- Products/FAQs/conversations are owner scoped; orders/users/customers/personas/payments are shop scoped. This mixed model has isolation bugs. `Customer` UUID and `User` integer are different identities.
- The current code has **11 ORM tables**. The initial migration creates **9 outdated tables**; the second revision adds checkout action/reservation columns only and does not fix the remaining schema drift. Do not run the destructive recreation script to solve migration drift.
- Bank callbacks are disabled (503); Gemini receipt handling cannot settle payments. A new active-owner manual settlement API/service validates exact attribution/amount and handles replay/concurrency. It is owner attestation, not bank verification. Signing now requires an explicitly configured key of at least 32 bytes; no fallback exists. See A01/A02 remediation and A05 partial status.
- A03/A04/A06 now have tested safeguards for persona ownership, private uploads/media and transactional checkout. Migration alignment, general account/trust controls and other findings still block release. The payment API has no dashboard control and only supports full USD payments; legacy VERIFIED rows cannot authorize non-COD shipment.
- **144 backend tests pass**, including 24 disposable PostgreSQL/pgvector cases. Frontend type/lint/build checks still fail. No live provider, production database, bank/courier acceptance, performance SLA, or browser acceptance test was performed.
- User confirmed **one shop per owner** on 2026-11-09. Constraints/data reconciliation are not implemented yet; do not delete/merge existing shops implicitly.
- Frontend operational pages mix API data and unlabeled demo fallbacks. A visible number or successful toast is not evidence of a completed transaction.
- Generation mostly calls `gemini-2.5-flash`; active product embeddings use `gemini-embedding-001`, explicitly 768 dimensions. Older model names remain in persona/legacy paths and docs.
- Existing README and `.agents/rules/` contain stale claims. Verified source behavior governs current facts; root `AGENTS.md` and `DESIGN.md` govern intended contribution constraints. Theme discrepancies are documented, not permission to redesign.

Maintenance: update affected documents and `CURRENT_STATE.md` after significant changes. Keep findings open until code and appropriate checks show resolution. Never store secret values, real customer records, or unsupported claims here.
