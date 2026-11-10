# Development guidelines

## Batch 6 safe validation and continuation - 2026-11-10

Read [BATCH_6_REPORT.md](BATCH_6_REPORT.md), [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md) and [PROVIDER_READINESS.md](PROVIDER_READINESS.md). Preserve all older transaction/policy/tenant/session/outbox/manual fulfillment safeguards and head 0006. Browser auth now uses HttpOnly cookies/CSRF and opaque view context; do not restore routine localStorage JWT or URL tokens. Bearer clients remain supported. Production/staging require explicit HTTPS FRONTEND_URL and Secure cookies. Test helper secrets/bootstrap are never production provisioning.

Use official Node **24.22.2**/npm 11.19.1 for this review date; the November 11 HIGH patch is not yet published. Verify release/checksums and update all runtime pins only when available. Run npm typecheck/lint/test/build/audit independently, without warning/advisory/build suppression. Windows/Linux native checks now pass; Linux does not establish Alpine Docker readiness. The source-verified Redis 7.4.12 binary ran isolated under WSL, not the unavailable Docker daemon.

Backend full tests: .venv/Scripts/python.exe -m pytest tests/ -v. Supply fake model key/strong test JWT key, unreachable application DATABASE_URL/REDIS_URL, explicit TOKOAI_TEST_POSTGRES_URL only for loopback tokoai_payment_test, TOKOAI_KEEP_TEST_SCHEMAS=1 and TOKOAI_TEST_REDIS_URL only for loopback database 15. Tests never FLUSH Redis or drop retained schemas/restore DBs. Backup tests need matching pg_dump/pg_restore via TOKOAI_PG_BIN; Windows used PostgreSQL 17.7, CI pins PostgreSQL/client 16 on Ubuntu 24.04. Real ARQ crash probe is test-only and never calls Gemini/providers. All generated test evidence is ignored/retained.

CI adds guarded disposable Compose rehearsal and a strict isolated installed-backend pip-audit gate; remote runs are not claimed. Local Python packages were updated only for verified security fixes: Pillow 13.0.0/PyJWT 2.15.1/pyasn1 0.6.5/certifi 2026.10.23/pip 26.3. Other requirements remain incompletely pinned. Full local results: 298 backend/no skips, 22 frontend unit, nine browser; npm/Python audits zero; 104 syntax files/pip/head/scoped Ruff pass. Broad Ruff still fails on 110 existing findings; no broad auto-fix or lint weakening.

## Batch 5 validation baseline (2026-11-10)

Use Node frontend/.nvmrc **24.22.2**, npm **11.19.1** and npm ci --include=dev --include=optional --no-audit --no-fund. Local validation used the official portable runtime under .venv/node-v24.22.2-win-x64, verified against the release SHA256; the system Node was not changed. In a PowerShell frontend shell, prefix PATH with that directory if using this retained local runtime. CI/Docker pin the same Node line/patch; do not validate deployment using the old 24.12 system executable.

Run npm run typecheck, npm run lint, npm test, npm run build and npm run audit:security. Next 16 no longer lints during build: each CI step is separate so an earlier failure cannot be masked by a later success on Windows. Full low-severity audit includes dev/optional dependencies. No force fix, legacy peer flags, advisory exclusions, rule/build suppression or generated dependency patches. Three old bundled lint plugins still declare ESLint <=9 peers; official Next adapters and runtime rule probes pass on ESLint 10. Track the upstream metadata warnings.

The eight real Chromium flows use the production standalone frontend on loopback:3100 with fixture-only APIs. Set TOKOAI_BROWSER_URL and TOKOAI_BROWSER_BINARY then npm run test:browser. The harness blocks foreign traffic, checks header auth/no URL tokens, and covers fulfillment/replies/images plus empty/failed/denied/expired and failed-save merchant views. Screenshots are ignored under .venv/batch5-browser. No actual customer/provider API is used.

Backend: Python 3.12 .venv, pytest tests/ (never repository-root live scripts), pip check, AST syntax, Alembic heads and scoped/broad Ruff. For integration set TOKOAI_TEST_POSTGRES_URL only to the dedicated loopback tokoai_payment_test database and TOKOAI_KEEP_TEST_SCHEMAS=1. All UUID test schemas remain; no application/staging/production migration/drop is authorized. Local Redis/Docker remain unavailable as checked in the report; two real Redis cases skip rather than pass. Remote/Linux CI is configured, not claimed executed.

Evidence: 284 backend passes (124 PostgreSQL), 20 frontend regressions, 8 fixture Chromium flows, TS/lint/build and zero npm vulnerabilities. Broad Ruff still reports 112 findings; changed backend scope passes. The forthcoming Node HIGH patch announced for November 11 is not covered by npm audit and remains a release blocker. See [BATCH_5_REPORT.md](BATCH_5_REPORT.md).

## Batch 4 C/D continuation rules (2026-11-10)

- Use services/fulfillment.py for manual shipping/collection and services/orders.py for exact reservation/cancellation. Preserve owner -> actor -> shop -> order locking, current token/membership checks, per-order parcel uniqueness and UUID command fingerprints. A preparation record is not dispatch; delivery is not COD funds received. Owner attestations are not bank/carrier verification.
- Never enable carrier network calls from credentials or guess tracking/hubs/contact/labels. Unknown outcomes and legacy shipping require explicit reconciliation. Do not automatically restock dispatched/uncertain/paid goods or implement returns/refunds through generic status PATCH.
- Head 0006 adds three history tables and order_state; old values stay unchanged/unknown. Test real Alembic base/head and 0005/head with TOKOAI_KEEP_TEST_SCHEMAS=1 in the dedicated localhost tokoai_payment_test database. No application/staging/production migration or schema drop is authorized.
- Frontend: use Node frontend/.nvmrc (24.12.0), npm 11.6.2 baseline and npm ci --include=dev --include=optional. Run npm run typecheck, npm run lint, npm test and npm run build. No type/lint build suppression or hand-patched generated dependency files. Docker uses the same lockfile; CI has Windows/Linux checks plus npm audit --audit-level=high, currently failing on real advisories.
- Optional real browser check: start the built frontend at http://127.0.0.1:3100, set TOKOAI_BROWSER_URL and TOKOAI_BROWSER_BINARY to an installed Chromium executable, then npm run test:browser. It uses an isolated hidden profile and intercepts all API calls with fixtures; foreign network requests are blocked. It never contacts a real backend/provider. Standalone serving requires copying public and .next/static beside the generated server, as Dockerfile.frontend does.
- No local Redis/Docker daemon is available. The two real Redis checks stay opt-in/CI-enabled, never fabricated. Source syntax/pip/head checks and scoped Ruff pass; broad Ruff retains 128 existing findings. npm audit has 14 advisories including one critical; supported Next/React/tooling migration is the next launch blocker to fix.

See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for exact files/results/limits. Old generated dependencies were preserved under ignored .venv/frontend-dependencies-before-batch4; no real merchant data was changed.


## Batch 4 Sub-batch B continuation rules (2026-11-09)

- The user approved a provider-disabled, mock-tested outbox. Keep DisabledAdapter unconditional and direct send_message prohibited. Do not infer a provider contract from HTTP 200, mock results or a local normalized schema. Future live integration needs verified official wire/signature/ack/idempotency/rate/delivery semantics and explicit review.
- Preserve PostgreSQL event/turn/outbox/attempt authority. Redis keys/ARQ jobs are advisory only; never acknowledge input before its commit or use Redis expiry as proof of completion. Stable turn IDs own business action IDs. Keep leases/run fences inside policy checks and generation checkpoints before expensive work; never replay tools after uncertain generation.
- Keep account -> shop -> conversation lock order through outbound submission, then lock the outbox claim. Current session/staff permission and FAQ/policy checks must run at submission, not only enqueue. Retry only proven no-submit rejections, maximum five attempts with bounded backoff/jitter. Timeout/lost response/expired sending requires review, not a blind retry. Owner review cannot mark delivered or resend.
- Head is 0005 (15 model tables). Validate actual base/head, 0001/0003/0004 upgrades and metadata drift; preserve legacy messages and retained A07 source fields. Use TOKOAI_KEEP_TEST_SCHEMAS=1 and only the dedicated localhost tokoai_payment_test database. Downgrade refuses to discard durable history. Drain old writers and review pre-ledger actions with automation paused before any approved cutover.
- Run tests/test_durable_messaging.py plus prior security/commerce/migration tests; mocks never call live model/bank/message/courier services. Optional tests/test_login_limit_redis.py covers both shared login limits and atomic bounded debounce using only UUID-derived keys in explicitly configured localhost Redis database 15, never FLUSHDB. Redis is locally unavailable; CI has its service, but remote CI success is not claimed.
- Frontend regression command: node --test tests/product-image.test.cjs tests/manual-reply.test.cjs. Both are also wired into CI. Inbox command IDs are per authenticated UI session; never put tokens in URLs or present saved/accepted as delivered. Type/lint/build validation remains mandatory and currently fails on the separately recorded Sub-batch D blockers. Existing Next configuration already suppresses build type/lint checks; D must restore real gates rather than weaken them further.

See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for checks, exact files and the next C/D work. No dependency installation was made in B.

The virtualenv has no Ruff module, but a global Ruff 0.9.2 executable is available. Its changed runtime/new-test scope passes; ruff check app tests alembic reports 139 findings in existing modules and fixture/test patterns. Do not run broad automatic fixes across unrelated dirty work. The report records this separately from passing behavior tests.

## Batch 4 Sub-batch A - historical migration rules (2026-11-09)

**Historical A07 approval pause (resolved):** the provider contract could not be verified, so implementation paused as required. The user subsequently approved provider-disabled/mock-tested A10 with manual review of ambiguous submissions. Current B implementation and remaining provider limits are documented above and in BATCH_4_REPORT.md.

- Use the tested Alembic chain through 20261109_0004; do not replace it with create_all, recreate_db.py or revision stamping on unknown data. 0003 has an additive prerequisite repair for users.shop_id without changing revision IDs/graph. 0004 reconciles supported historical shapes and stops for unknown data/types.
- Historical migrations use a frozen schema snapshot, never evolving Base.metadata. Retain source money/JSON/timezone/merchant/CRM columns. No rounded financial conversion, identity merge, channel inference, fake stock/timestamp/merchant or automatic history deletion is authorized.
- Keep Order.user_id integer and Customer.id UUID. User.customer_id is the explicit nullable CRM link, bound by shop/channel/platform. Validate existing links inside checkout/settlement transactions; preserve composite tenant FKs and one-shop-per-owner.
- A migration requires a verified backup, restoration rehearsal on a disposable copy, approved data attribution and a maintenance window with workers/API writers stopped. Current reconciliation takes write locks and has a five-second lock timeout; index creation can take time. Do not apply to staging/production as part of this implementation task. Offline --sql is intentionally unsupported for data-dependent inspection. Rollback needs reviewed backup/forward repair, not dropping added history/security columns.
- Tests must include actual Alembic base/head and incremental commands, type/nullability/index/FK drift checks and meaningful service workflows on migrated tables. Existing create_all tests remain useful service checks but do not replace provisioning tests.
- During this batch set TOKOAI_KEEP_TEST_SCHEMAS=1 before PostgreSQL tests (CI also sets it). New migration fixtures retain their generated schemas; existing commerce fixtures also retain them with this flag. No schemas are dropped. Use only the explicitly named disposable localhost database, never the application DATABASE_URL. No live provider calls are permitted.
- Current evidence and next-sub-batch boundary are in [BATCH_4_REPORT.md](BATCH_4_REPORT.md). Frontend dependency recovery and provider contracts remain pending; do not disable checks to make them appear complete.

## Batch 3 implementation rules ? current (2026-11-09)

- Authorization must use current_account/get_current_owner/get_current_shop_owner and core/tenancy.py as appropriate, never JWT role/admin/shop claims. get_auth_db is intentionally separate from route get_db so auth reads do not autobegin payment/checkout transactions. Test overrides must provide both dependencies.
- is_active means account/shop suspension; ai_enabled means merchant buyer-automation pause. Settings is_active is only a compatibility alias. Changes to settings, suspension or takeover must lock the same owner/shop/conversation rows and increment the corresponding automation/policy epoch. Independent shop suspension uses the admin status API; no merchant trust mode can reactivate it.
- Require shop + channel + buyer for Conversation/Customer/User associations. Do not infer legacy channels or merge duplicate histories. Owners have one shop, enforced by a unique owner constraint. Tests may reuse buyer IDs across shops/channels and must prove no contact/LTV/history leaks.
- Preserve PolicyTicket checks before STT/sales generation, before tools and inside transactional mutations, and under locks through outbound submission. CAUTIOUS/BALANCED have no mutation tools; BALANCED autosends only a current exact unique stored FAQ. No model ever verifies funds, bypasses stock/tenant checks, or books logistics automatically. Draft text approval does not authorize business mutations.
- Use ProductImage for protected product media; never append a JWT to a URL or mount UPLOAD_ROOT publicly. Restrict authenticated API requests to the configured origin; cancel/revoke blobs when identity/source changes. Legacy static images remain quarantined. Keep DESIGN.md tokens/layout and Inter/Kantumruy unchanged.
- No fixed development administrator password, token or merchant credential may ship as a default. Bootstrap scripts require explicit environment credentials and never print passwords; local_fix_db no longer writes at import. Never run recreation/seeding against an unknown database. Reset known legacy development credentials through a reviewed operator procedure.
- Read [BATCH_3_REPORT.md](BATCH_3_REPORT.md) for complete validation/deployment commands and limits. Revision 0003 is not a substitute for A07 schema reconciliation. PostgreSQL tests use only the explicitly named disposable localhost database and UUID schemas; optional real Redis test uses database 15 and only its own UUID-derived keys, never FLUSHDB.

## Batch 2 implementation rules

- Use core/tenancy.py for fresh sensitive-operation membership. Persona GET/PUT/ingest and photo uploads require active OWNER; assigned staff can operate only the selected authorized shop's images/orders. Never rely on cached JWT role claims for these decisions.
- Checkout and cancellation must use services/orders.py. Do not reintroduce fuzzy SKU fallbacks or inline inventory writes in rag.py. Action IDs come from the worker event batch, not the model; cancelled actions cannot reopen. Record product/variant reservation identity and preserve the unique shop/action key.
- New reservations restore stock once under the same account/shop/order/product locking convention used by payment/fulfillment. Legacy or paid/shipped/altered reservations require reconciliation/refund policy; do not guess stock or silently release paid goods.
- Existing current-ORM database test fixtures do not replace migration validation. 20261109_0002 is a narrow additive revision; test data-preserving upgrade in a known staging schema before deployment. Downgrade intentionally refuses to discard action history. Full A07 reconciliation is still required.
- Upload storage defaults to var/media, outside app source/public static. UPLOAD_ROOT is operator-controlled. Never use client names as storage paths, expose receipts through public static serving, or bypass pixels-only validation. Uploaded product URLs now require authenticated fetches; no unrelated UI edits were made.
- MEDIA_ALLOWED_HOSTS is a JSON list, empty by default. Configure only independently approved CDN hostnames. Fetcher forbids non-HTTPS/443, credentials, local paths, private/reserved addresses, redirects, compressed payloads and environment proxies; DNS is checked and pinned with original TLS identity. Do not loosen these checks to make a demo work.
- Final checks: 144 tests pass (24 real PostgreSQL cases), 76 Python files parse, pip check passes and alembic heads reports 20261109_0002. Ruff unavailable; frontend checks still fail separately on baseline source/dependency issues. No packages installed, production data touched or provider calls made.

Updated 2026-11-09 after Phase 1 batch 2 against `ab7facd` plus working-tree changes. Root `AGENTS.md` is the contribution policy. The user confirmed one shop per owner; implement constraints non-destructively after checking existing data.

## Starting a change

1. Read CONTEXT_INDEX and CURRENT_STATE, then the relevant workflow/schema/audit documents. Trace current callers, ownership rules and frontend/backend contracts.
2. Check `git status --short` and preserve unrelated work. Historical documentation is useful context, not proof that a feature works.
3. Prefer repairing the active pipeline. Do not copy logic from `test_ai_live.py`, `evaluate_chatbot.py`, or old helper scripts into a second production implementation.
4. Decide what invariant is changing and how to verify behavior at an actual service/handler boundary. Keep scope aligned with the user's request.

## Backend patterns

- Python 3.12; async FastAPI, SQLAlchemy 2.0 `select`/AsyncSession, asyncpg, redis.asyncio/ARQ, async HTTPX and native GenAI async methods. Existing sync SDK calls/file operations in async handlers are audit debt, not convention.
- Keep HTTP ingress thin. Verify TikTok HMAC over exact bytes, enqueue, acknowledge; preserve the under-100ms ingress target without asserting it has been measured. No model generation/heavy DB work in the webhook handler.
- Derive an authorized shop/owner context from the account and membership, not request IDs or an unverified claim alone. Every Product/Order/Conversation/Customer query, including by PK and cron, needs explicit tenant scope. Staff account ID is different from owner ID.
- Use Pydantic schemas for JSON/form inputs and generated tool data: positive bounded quantity, finite nonnegative amounts, exact currency/payment/provider/status enums, contact validation, and defined variant shapes. An LLM function declaration is not server-side validation.
- Centralize order, stock reservation, payment settlement and state transitions when fixing these areas. Use transaction/row locks and immutable action/idempotency keys; separate external delivery from committed business effects with explicit retry state. Do not create more duplicated settlement logic.
- Preserve owner-filtered product retrieval. Bound and validate embedding dimensions, track failures explicitly, refresh on catalog edits and make relevance limitations visible. Do not silently use fake success vectors or fallback prices.
- Enforce takeover/active/trust/quota policy before STT/generation/tools and recheck before send or sensitive commit. Do not equate a system prompt with authorization, verified payment, or a real manager alert.
- Keep Khmer prompts short, natural, and free of banned formal transitions. Use deterministic tool results as facts for responses. Never let receipt OCR/model output establish paid status without authoritative reconciliation.
- Errors should identify retryable failure and preserve transaction correctness. Avoid blanket catch-and-success flows. Use structured logs without raw credentials, bank payloads, full conversations, addresses, or reply text by default.

## Schema and migrations

`app/models/__init__.py` is the registration entry point. There are 11 current tables; the single migration is older. Model fields and historical SQL scripts are not interchangeable.

- Write reviewed versioned, data-preserving Alembic revisions; test fresh provisioning and upgrading existing fixtures on disposable PostgreSQL/pgvector. Do not assume `create_all` applies changes.
- Distinguish Customer UUID from User integer; Order.user_id points to User. Explicitly decide owner/shared catalog and shop/channel-qualified conversations before adding identity assumptions.
- Define unique tenant identity and SKU/variant constraints intentionally. Global buyer/SKU/reference constraints in existing code and migration differ and need reconciliation, not silent changes.
- Do not run `recreate_db.py`, seeds, `local_fix_db.py`, or live scripts against unknown databases. Recreation drops the public schema; local_fix_db writes at import.

## Frontend patterns

- Next.js App Router, TypeScript, Tailwind v3, shared API client and Auth/Toast contexts. Prefer the established `components/ui/design-system.tsx` primitives until an intentional component-system migration is requested; separate Base UI primitives currently have dependency/utility compatibility concerns.
- Apply frontend-design guidance and read `DESIGN.md` before UI changes. Current visual facts and design instructions differ: preserve the requested scope and resolve authority explicitly, not by silently changing the theme. Inter/Kantumruy Pro and Khmer diacritic spacing are intentional.
- Keep API shapes and status semantics aligned. Use AuthContext for login state changes, backend permissions for authorization, and truthful pending/error/empty states. Distinguish demo mode; never replace empty real financial/customer data with fake operational records.
- Make dialogs and controls keyboard/screen-reader accessible, with names, focus management, and reduced-motion alternatives. Check mobile access to every task, not just five bottom-nav routes.
- Do not report exported, sent, verified, connected or dispatched until a real corresponding action succeeds. A toast/local state toggle is insufficient.
- Treat public API URL as a build/runtime deployment decision. Current browser bundle defaults to localhost unless compiled with NEXT_PUBLIC_API_URL; copying frontend-origin callback URLs does not create a backend proxy.

## Safe validation

Use installed tools first. Ask before dependency installs/config changes when not already authorized. Do not repair dependencies as a side effect of a documentation-only audit. Shell commands below use Windows PowerShell and repository-relative paths; each process must receive its own isolated environment.

Backend suite currently makes no intentional external calls because relevant tests mock them. To prevent real settings from being used accidentally, run in a fresh process with dummy values:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:GEMINI_API_KEY = 'audit-placeholder'
$env:JWT_SECRET_KEY = 'test-only-random-signing-value-0123456789'
$env:DATABASE_URL = 'postgresql+asyncpg://audit:audit@127.0.0.1:1/audit'
$env:REDIS_URL = 'redis://127.0.0.1:1/0'
.\.venv\Scripts\python.exe -m pytest tests/ -v -p no:cacheprovider
.\.venv\Scripts\python.exe -m pip check
```

These are ephemeral test placeholders, not production configuration. Tests added later must be reviewed for external side effects before assuming the same isolation. Do not use root `pytest` discovery as a substitute: standalone live scripts named like tests exist outside `tests/`.

From `frontend/`:

```powershell
.\node_modules\.bin\tsc.cmd --noEmit --incremental false
$env:NEXT_TELEMETRY_DISABLED = '1'
npm.cmd run lint
npm.cmd run build
```

See CURRENT_STATE for current test counts. Payment regression/concurrency tests now complement the seven historical tests. Type check still fails (including missing Orders Input), lint is blocked by missing installed plugin, and build by an invalid installed Windows SWC binary. `next.config.mjs` still suppresses build type/lint failures; run them independently. Ruff is not installed. No dependencies were installed in this batch.

Opt-in integration tests use `TOKOAI_TEST_POSTGRES_URL`, never DATABASE_URL. The URL must use asyncpg, localhost/127.0.0.1 and database name `tokoai_payment_test`. Prepare a **new disposable cluster/database**, then run the suite with this variable. Tests ensure the vector extension, create current ORM tables under random payment_test_UUID schemas, and drop only those schemas afterward. Do not point this at a production or shared database. These tests verify current ORM/service locking and unique-reference rollback, not Alembic upgrade correctness. CI provisions pgvector/Postgres 16; local checks used installed PostgreSQL 17.7 with pgvector.

Authentication setup now requires a random JWT_SECRET_KEY of at least 32 bytes in `.env` or process environment. No development signing fallback exists; token issuance/verification returns 503 until configured. Never commit the real key. Other active-account/session safeguards and seeded admin cleanup remain open. The manual payment endpoint rechecks current account/ownership independently and is not a Gemini tool.

Meaningful follow-up verification should execute actual financial/stock/auth services with mocked provider boundaries, plus disposable real Postgres/Redis for transactions, unique constraints, tenant joins, locks, dedup and batching races. Add deterministic regression tests for verified defects. Existing copied stock simulations do not cover the actual order branch. Use browser route/keyboard/mobile checks after the frontend toolchain is repaired.

Do not start Docker/migrate/seed/deploy/send webhooks or messages as routine checks without confirming the target is disposable and the action authorized. No live GenAI requests are necessary for testing authorization, amount arithmetic or idempotency.

## Persistent context maintenance

After significant work, update CURRENT_STATE with date/timezone, commit baseline, actual changes, passed/failed/skipped checks, remaining audit IDs and next steps. Update module maps, API/schema contracts and workflows when they change. Record an audit finding as resolved only with code evidence plus suitable validation; preserve historical outcomes as dated records. Capture important architecture decisions with their reason and practical consequences in ARCHITECTURE, and unresolved questions in CURRENT_STATE. Never save secrets or customer data in context files.

Batch 2 storage note: .dockerignore excludes both var/media and legacy app/static/uploads so private images are not embedded in build contexts. Custom UPLOAD_ROOT locations must also stay outside build contexts or be explicitly excluded. The fetcher explicitly rejects multicast/NAT64 ranges as well as non-public addresses; tests cover these despite is_global classifications.
