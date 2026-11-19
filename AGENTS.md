# TokoAI project instructions

TokoAI is an AI sales agent and merchant SaaS for Cambodian social commerce. Its primary implemented channel path is TikTok messaging; do not assume other channel integrations or production readiness from marketing copy.

Confirmed product policy (2026-11-09): **one shop per owner**. Enforce this through reviewed migrations after checking existing data; do not silently delete or merge any existing shops.

## Read before substantial work

1. Read `docs/project-context/CONTEXT_INDEX.md` and `docs/project-context/CURRENT_STATE.md`.
2. Read the relevant detailed context documents before changing a subsystem. Use `CODEBASE_MAP.md` to locate entry points and `TECHNICAL_AUDIT.md` to identify known risks.
3. Read `.agents/rules/01-architecture.md` for historical architectural context. Consult the other `.agents/rules/` documents when relevant, but verify their claims: several describe outdated behavior or mark incomplete features complete.
4. Trace callers, data contracts, tenant ownership, and affected workflows before editing. Prefer the existing implementation over adding a duplicate pipeline.

Verified implementation is the source of truth for current behavior. These instructions and `DESIGN.md` govern intended development constraints. Clearly distinguish implemented, partial, planned, and unverified behavior. Do not silently fix unrelated findings or replace existing behavior without authorization.

## Backend constraints

- Use Python 3.12, FastAPI, SQLAlchemy 2.0 async sessions, PostgreSQL/pgvector, Redis/ARQ, and the native Google GenAI SDK. Preserve the decision to avoid LangChain/LangGraph; see `docs/why_no_langchain_and_langgraph.md`.
- All request/worker database, HTTP, Redis, and model I/O must be asynchronous. Existing synchronous SDK calls are audit findings, not examples to copy. Never add `requests` or blocking sleeps to handlers or workers.
- Scope every Product, Order, Conversation, and Customer query explicitly to an authorized `shop_id` or `seller_id`, including lookups by primary key and scheduled jobs. Model paths currently mix shop and owner scoping; resolve ownership deliberately. Staff identity is not the shop owner's identity.
- Use `select(Model).where(...)` and `await db.execute()`, never legacy `db.query()`.
- Preserve the thin TikTok webhook: verify HMAC-SHA256 using `TIKTOK_APP_SECRET`, commit the bounded indexed durable event, acknowledge promptly, then notify Redis/ARQ. Targets are signature verification under 10 ms, acknowledgment under 50 ms, and inbound SLA under 100 ms; these are targets, not measured guarantees. Never bypass signature checks or perform LLM/heavy database work in that request. The normalized wire contract still needs official provider verification.
- Preserve PostgreSQL tenant/channel/buyer/event deduplication and immutable turns as completion authority. Keep advisory `msg:<durable event UUID>` Redis SET NX EX with a 24-hour expiry; marker/job loss must never erase input or authorize a repeated business action. Reservation/expiry must remain atomic and failure-aware.
- Honor `Conversation.is_human_takeover` before Gemini generation or automated business actions. Paused conversations must not spend AI tokens, including transcription. Existing gaps are documented in the audit.
- Preserve valid KHQR TLV structure and CRC-16-CCITT False checksums; run `tests/test_khqr.py` for payment generator changes. A passing checksum test alone does not establish bank acceptance.
- Keep natural spoken Khmer and Romanized Khmer comprehension in `app/agent/prompts.py`. Preserve the bans on `ជាដំបូង`, `សរុបមក`, and `ទោះជាយ៉ាងណាក៏ដោយ`.
- Validate tool arguments, inventory, amounts, and tenant permissions in deterministic business logic; prompts are not authorization or payment verification.
- Use reviewed versioned migrations. Do not run schema recreation, seed scripts, live webhooks, or external API calls as routine validation. Never expose credentials or customer data in logs or documentation.

## Frontend constraints

- Use the `frontend-design` skill for UI composition and hierarchy. Read `DESIGN.md` before UI work; its defined tokens/rules take precedence. Do not invent fonts, colors, spacing, or radii.
- Preserve Inter and Kantumruy Pro. Apply `font-khmer` or relaxed line height to Khmer text to avoid clipped diacritics.
- Prefer defined theme classes/tokens and shared components. Historical instructions describe a dark theme; current code uses a cobalt shell/light content and `DESIGN.md` describes an earlier warm theme. Do not initiate a theme redesign to resolve this discrepancy without a request.
- Verify frontend/backend request and response contracts. Empty or failed operational queries must not masquerade as real demo sales, customers, payments, or dispatches.

## Validation and persistent context

- Run appropriate checks after changes. Current safe commands: `.venv/Scripts/python.exe -m pytest tests/ -v`, `npm.cmd run lint`, `node_modules/.bin/tsc.cmd --noEmit --incremental false` (from `frontend`), and `npm.cmd run build` (from `frontend`). See `DEVELOPMENT_GUIDELINES.md` for isolation and existing failures.
- Do not equate seven passing mocked tests or a build that skips type/lint checks with end-to-end readiness. Report failed, skipped, and unverified checks explicitly.
- Update affected `docs/project-context/` files when implementation changes invalidate them. After significant work update `CURRENT_STATE.md` with date, commit baseline, changes, checks, blockers, next steps, and unresolved questions.
- Record important architecture decisions and evidence in the relevant context document; keep this file short and actionable. Persistent memory belongs in repository files, not an earlier chat.


## Phase 1 batch 3 continuation rules (2026-11-09)

Read docs/project-context/CURRENT_STATE.md and BATCH_3_REPORT.md before changing current behavior. A05/A08/A09 now use authoritative DB accounts/membership, channel-qualified tenant identities and versioned automation policies. Keep get_auth_db separate from transactional route sessions. Account/shop suspension and AI pause are separate controls; never authorize from JWT role/admin/shop claims. Preserve services/automation.py checks and owner/shop/conversation lock order through tool mutation and outbound submission. Use ProductImage for authenticated private product previews, never URL JWTs or a public upload directory. Legacy unknown identities/social callbacks/follow-ups stay quarantined or disabled. One shop per owner remains confirmed. Full migration/schema alignment and delivery/provider/operational gaps remain release blockers; this batch is not production deployment approval.


## Batch 4 Sub-batch A continuation (2026-11-09)

Read docs/project-context/BATCH_4_REPORT.md and CURRENT_STATE.md before continuing. Alembic head 20261109_0004 now reconciles supported schemas; validate actual base/head and incremental upgrades, not only create_all. Order.user_id stays integer; nullable User.customer_id explicitly links UUID CRM only through exact shop/channel/platform identity. Preserve composite tenant FKs, source history columns, one-shop-per-owner and all prior transaction/policy/session guards. Never guess legacy channel, merge identities, round legacy money or stamp unknown databases. No staging/production migration or schema drop was authorized. Use TOKOAI_KEEP_TEST_SCHEMAS=1 during this batch. Resume Sub-batch B (A10 durable messaging), then C (courier/COD) and D (frontend recovery); those remain pending.

## Batch 4 Sub-batch B continuation (2026-11-09, supersedes A resume point)

The user approved a provider-disabled, mock-tested outbox; ambiguous submissions require owner review until the official contract is verified. Keep DisabledAdapter unconditional and direct sends forbidden. PostgreSQL events/immutable turns/outbox/attempts own durability; Redis SET NX EX/ARQ only notify. Preserve stable turn action IDs, quota/checkpoint/run/lease guards, max-five proven-rejection retries, conservative crash review and current account/shop/conversation/staff/session checks through sending. Never replay uncertain generation/business effects or old raw jobs. Saved/accepted never means delivered. Head 0005 adds four tables (15 total), leaving old messages unverified; do not discard history. Review pre-ledger effects with automation paused before any approved cutover. Read the current report for exact tests/limits. Resume C/A13 courier/COD, then D frontend recovery. All batches 1-3 and A07 safeguards remain; no deployment or production migration is authorized.

## Batch 4 C/D continuation (2026-11-09, supersedes earlier resume points)

C/A13 manual fulfillment and D build recovery are implemented. Head 0006 adds shipments, fulfillment_actions, cod_collections and independent Order.order_state (18 model tables); old status/tracking/financial values remain untouched and unverified. All carrier network calls remain disabled. Use services/fulfillment.py for idempotent current-role/session-checked manual preparation/handover/delivery/failure and owner-only full USD COD receipt attestations. Dispatch/delivery never settles COD. Current payment evidence, exact reservations and cancellation-before-handover guards remain mandatory. Unknown parcel outcomes and legacy shipping require reconciliation, never automatic retries/restocking. Keep owner -> actor -> shop -> order lock order; preserve all A/B and earlier security changes.

Frontend uses npm ci with the committed lockfile, Node .nvmrc, npm run typecheck, npm run lint, npm test and npm run build. Next build type/lint suppression was removed. Windows standalone build and three fixture-only Chromium flows pass; private images and inbox command IDs are preserved. CI adds Windows/Linux checks and an honest failing high-severity dependency-audit gate. Next 14.2.35 remains unsupported: npm audit reports 14 advisories (one critical), so launch is blocked pending a supported Next/React/tooling upgrade and audit remediation. Backend-wide Ruff has 128 existing findings after the final scoped cleanup; Redis/Docker are locally unavailable. Read the current report for exact files/checks. Next batch prioritizes supported dependencies, remaining A12 demo/false UI states, provider contracts and production operations. No deployment or application/staging/production migration occurred.

## Batch 5 continuation (2026-11-10, supersedes dependency/UI resume points)

Read CURRENT_STATE.md, BATCH_5_REPORT.md and BATCH_5_DEPENDENCIES.md. Next 16.4.6 / React 19.3.1 / ESLint 10.14.0 / Node .nvmrc 24.22.2 / npm 11.19.1 pass the full npm audit (zero). Keep official flat lint configs, rule probes, scoped matcher overrides and separate CI type/lint/test/build/full-audit gates; Next 16 does not lint during build. Preserve authenticated blobs, response/session guards and order/reply command IDs. Do not add force/legacy-peer flags or suppress the bundled plugins' peer warnings; their official compatibility adapters are tested.

Merchant reports use services/merchant_reporting.py and the existing exact bank/COD evidence predicate. AI-assisted requires a matching shop/channel/buyer generation turn; unknown provenance is unattributed. Never infer payments from status, COGS from 55%, connectivity from identifiers, or successful onboarding from failed saves. Legacy counters/cost defaults remain unverified for reconciliation. Keep shared abortable merchant queries and actual CSV downloads; demos stay outside operational merchant views. Head 0006 / 18 tables and all earlier safeguards remain unchanged.

284 backend passes (124 PostgreSQL), 20 frontend regressions and 8 fixture Chromium flows pass; 2 Redis skips and 112 broad Ruff findings remain. Node announced a further HIGH security release for November 11; its patch is unavailable at this review, so patch/revalidate before release. Providers, Redis/container/Linux/remote validation and production operations remain blockers. No deployment, live provider enablement or application database migration is authorized.


## Batch 6 continuation (2026-11-10)

Read docs/project-context/BATCH_6_REPORT.md, OPERATIONS_RUNBOOK.md and PROVIDER_READINESS.md. Browser JWTs now use host-only HttpOnly Strict cookies; production requires HTTPS/Secure __Host cookies, exact-Origin/session-bound CSRF and current DB authorization. Context token is an opaque view ID, never a credential. Keep Bearer clients, original expiry/revocation, cross-tab/stale-response/private-image guards and local-only logout truth. Never restore routine localStorage/URL JWTs. Head 0006/18 tables and all earlier business/policy/outbox/manual-provider guards are unchanged. Node stays official 24.22.2 pending the unpublished November 11 HIGH patch; update all pins only after release verification. Targeted Python fixes audit zero; other requirements remain incompletely locked. Real PG/Redis/ARQ crash/AOF and migrated synthetic restore tests pass; Windows/Linux frontend gates and nine fixture Chromium flows pass. Docker daemon/Alpine/remote CI and provider sandboxes remain unverified. Compose config/guarded test bootstrap/rehearsal, safe logs/readiness/metrics/alert rules and exclusive logical backup/disposable restore tooling exist, but actual TLS/monitoring/receivers/off-site retention/PITR are not provisioned. Use independent OPS_METRICS_TOKEN, no customer labels/raw job arguments. Never automatically purge ledgers, enable providers, migrate merchant DBs or cut over restored uncertain effects. Keep test schemas/restore DBs retained. Next: published Node patch and disposable container/alert/restore/load rehearsal; provider-specific sandbox work needs verified contracts/credentials.

## Batch 7A continuation (2026-11-11)

Read BATCH_7A_REPORT.md/CURRENT_STATE.md. Python3.12 pyproject/uv.lock and generated hashed exports are authoritative; SQLAlchemy stays >=2.0.54,<2.1, uv must be patched0.13.4. Never blindly uv sync the retained workstation .venv or edit exports; use isolated tools/locks.py/audit.py. Keep npm lock/SRI/exact Node/npm, ignore-scripts installs, Node24/full-SHA/contents-read/no-cache/no-upload Actions and explicit type/lint/test/build/audit gates. scripts/ci/synthetic.py creates only fresh labeled private resources, empty guarded head0006 fixtures, no data host ports/old env/credentials/volumes/queues and no live providers. Preserve original/Step2H evidence; all five originals remain off/restart=no. Local354 backend/28 frontend/nine fixture browser passes do not establish hosted/full Compose/Alpine/OS/provider/production readiness. Keep normal owned-resource shutdown and retained test evidence; no global cleanup. 7A approval does not authorize Git writes/deployment/legacy recovery or starting7B.


## Batch 7B continuation (2026-11-11)

Read BATCH_7B_REPORT.md and its review/image inventories. Shared synthetic runtime.py/probe, explicit test-control startup guards, empty bootstrap and no-host-port policies are implemented. CI checksum-pinned Trivy is required and currently fails: backend/worker104 HIGH each, frontend one MEDIUM. Never suppress unfixed/SBOM findings to turn it green. Node24.22.2 is still official latest24 at final check; announced HIGH patch pending.378 backend/no skips,28 frontend/nine browser and Windows/Alpine builds pass; hosted CI unverified. Thirty pre-existing containers/original volumes/network unchanged; originals off/restart=no. Keep legacy/Step2H/7A evidence and credential/backup gates. No commit/push/deployment/rotation/7C without authorization.
