# Development guidelines

## Batch 10 preparation checks — 2026-11-22

Read [release tooling](../../scripts/release/README.md) and [verification](../development/batch10-verification.json). Production/staging startup shares `validate_runtime`; `app.ops.validate_config` is read-only/redacted and ignores .env. Test it with fake explicit environment only. API/worker/migrations share TLS transport configuration; Redis hostname checking and URI decoding must remain consistent. No live SDK/provider call establishes a local gate.

Use a fresh labeled private fixture with projected30GiB reserve after growth. The populated five-merchant pilot cannot serve as the migration tests' clean public catalog: its Alembic head/guard can shadow private test schemas. Use the separate new migration PostgreSQL helper/environment on the owned namespace, with no data host port; retain all schemas/volumes. The old identity test freezes only its newly created empty channel tables. Never ignore model drift or drop a pilot guard to make migration tests pass.

Selected Linux final coverage506 is a latest-outcome union of504 main/17 migration rerun/40 final delta, not561. Windows97 overlaps. Initial failures remain evidence. Backend suites that actually invoke Git were excluded under owner-managed Git; no assertion/scan gate was disabled. Current-source delta covers the last CLI redaction change. Browser tests track the actual originating request loader and wait for the requested document's DOMContentLoaded; unconfirmed invalid handles remain failures. Separate fixture API flows from real API flows and retain earlier runs/screenshots.

CI adds preparation-integrity and a distinct mandatory NO-GO gate with full-SHA/least-privilege/no-cache/no-upload rules unchanged. The application-only Compose proposal and Batch10 paired-CI patch stay unapplied; source-layer packaging over a cached base is not canonical adoption/current scanning/hosted CI. Update the local source manifest after reviewed changes, not protected Batch6–9 acceptance files. Follow the documented owned normal teardown, including the separate migration server/client helper. No automatic next batch.

## Batch 9 isolated pilot validation — 2026-11-20

Read [pilot instructions](../../scripts/pilot/README.md), [report](../development/batch9-report.md) and [runbook](../development/batch9-operations-runbook.md). Use only newly private paths, fresh labeled resources, existing approved cached images/dependencies and at least30GiB projected C: reserve after growth. No original .env/data/queues/volumes, live SDK/provider calls, installs/pulls, global cleanup or Git operations are part of this scope. Keep failed attempts, media/test schemas and normal-stop evidence.

Fixed corpus `scripts/pilot/fixtures/v1.json` has90 authored new cases/seed20261120; do not reuse Batch8 cases as independent pilot evaluation or count internal retrieval candidates as disclosed cards. `tests/test_pilot.py` and `tests/test_pilot_postgres.py` cover fixture independence, numeric/variant safety, revoke-under-lock races and validation redaction. Frontend `product-draft.test.cjs` covers explicit reviewed values/expected_stock; `pilot-browser.cjs` supports real API flows with external network blocked, plus focused mobile pointer verification. Historical browser fixtures remain a separate group. Use existing type/lint/test/build commands, not a build-only assertion.

Latest selected Linux coverage384 unique cases is a union of381 main/20 final-delta cases, not401; all final outcomes PASS/no skips. Windows136 overlaps. Frontend33,13 real API browser flows,13 intercepted fixture flows and types/lint/build PASS. Last API repair has a current-source20-case delta plus real HTTP422/redaction probe; selected suites do not certify hosted CI/production image/model behavior. Runtime head0007/22 models plus test-only guard is not a new application schema migration.

The source-copy adoption helper now references **batch9-ci-alpine-adoption.patch**; Batch6–8 proposals remain byte-preserved. Its allowlist includes pilot Python and versioned JSON. Pure Python target/hunk/AST verification passes without Git; proposal is unapplied. A loopback HTTP relay reaches actual Uvicorn because Docker Desktop does not publish ports on the internal network; no API success/auth/business response is faked, and transport cookie state is cleared per request. Final owned runtimes are stopped; do not restart retained fixtures or start Batch10 automatically.

## Batch 8 AI regression work — 2026-11-20

Use [scripts/ai_quality/README.md](../../scripts/ai_quality/README.md) for an isolated baseline/final evaluation. Version1 fixtures are immutable synthetic regression expectations, not held-out language evidence. Never run evaluation against merchant/retained original data or send live Gemini requests without explicit approval. A fresh private no-`.env` working directory, fake credentials, explicit synthetic PG URL, unreachable application DSN and `scripts/ci/sitecustomize.py` egress guard are required. Retain schemas/logs; never prune or delete evidence as teardown.

Affected tests: `test_ai_quality.py`, `test_ai_quality_postgres.py`, `test_ai_model_services.py`, `test_rag.py`, `test_checkout_agent.py`, plus existing automation/orders/payments/tenant/channel/durable/crash/private-media suites. Real vector tests use synthetic vectors; SDK transports remain mocked. At least30GiB projected C: reserve is required before allocation, including Docker/WSL growth. Final Batch8 evidence is `.venv/tokoai-ci-b9jjj0cf`; normal owned-resource shutdown is recorded separately from retained data.

Frontend `npm run test` now includes image-draft price/stock validation; types/lint/build and13 browser flows pass with all APIs/remote requests intercepted. Browser checks cover current saved preferences, failed saves, honest no-live-model preview, unpriced image drafts and mobile overflow. Preserve all preceding security flows. Do not equate these with provider or live language readiness.

The active source-copy adoption helper references `batch8-ci-alpine-adoption.patch`, preserving the old Batch7 patch. It carries the new Python evaluation files and versioned JSON fixtures into proposed CI. Proposal syntax/source hunks were checked without Git; tests that invoke Git apply were not run under this batch's explicit no-Git rule. The actual mounted-source Alpine tests pass, but hosted CI and building/adopting these production proposals remain separate gates. Do not automatically apply any proposal, install tools, synchronize the retained `.venv`, or migrate application DBs.

## Redis replay and storage gates — 2026-11-13

[Redis remediation report](../development/batch6-redis-remediation.md) and [sanitized identities](../development/batch6-redis-resources.json) supersede the earlier Redis replay blocker. `synthetic.py` now reserves10GiB incremental usage plus30GiB free headroom and requires the fixed raw/ARQ replay gate before initializing new data. `redis_replay.py --case fixed --backend-image sha256:<owned-image>` uses cached official8.4.8 and a reviewed nonroot test client, new no-network volume, private generated keys and retained evidence;2GiB plus30GiB reserve required. Never run baseline/fixed against retained data. Shared redis_policy.py emits hashed explicit commands/default reset off; no +@all application shortcut or module autoload. Runtime-policy guards enforce direct nonroot/read-only Redis in CI overlay. Production config is an unapplied patch, not a source adoption.

For cached candidate integration use reviewed scripts/ci/integration.py scope and private state only. Full remains default; --test-selection redis records a93-test subset and cannot be changed on resume. Current app/migration bytes must match cached candidate context; glibc client tooling stays separate from Alpine runtime. Final157 host checks/93 app/2 clients pass, plus synthetic full restore. Do not count overlapping groups as unique cases or claim hosted CI/frontend reruns. All legacy resources/data and prior evidence remain protected.

## Fresh migrated integration scope and replay gate - 2026-11-13

The subsequent authorization permits migrations **only on newly created owned synthetic test databases**. [Integration/adoption](../development/batch6-integration-adoption.md) records509 exact-Alpine application tests/two glibc client tests and87 overlapping host checks (519 unique cases). Fresh migrations/full-schema restore/healthy worker/HTTP readiness pass. Earlier no-migration scope remains historical. No original/retained merchant database access, build/pull/install or production adoption.

Use `integration.py` only with reviewed candidate-state/immutable client image and explicit test guards. It enforces5GiB incremental budget plus30GiB reserve, source/ownership/private-state validation, no host ports, atomic state and bounded safe tmpfs evidence streaming. Do not bypass test prerequisites with partial stages; recorded Redis failure remains exit1 after independent checks. Source allowlists/test image now include only required public Node/Docker metadata and alert config.

**B6-REDIS-REPLAY remains failed**: native MULTI and pending ARQ writes disappear after restart with restricted default ACL. Do not broaden ACL or skip recovery to get green CI. Runtime probe now requires transactional persistence. Current production Python/CI adoption, hosted execution, legacy containment/encrypted recovery and actual operational provisioning remain approval/release gates. No roadmap Batch7.

## Batch6 finalization validation boundaries - 2026-11-13

See [final report](../development/batch6-finalization.md). Isolated verified Node24.22.3/npm11.19.1 now passes existing frontend.mjs type/lint/28 units/build and nine fixture Chromium flows with unchanged installed dependencies. Python locks/SRI/audits remain authoritative.202 host policy/backup/operations tests and181 exact Alpine-image application tests pass; groups overlap and are not a full migrated-PG suite.

Candidate build/scan tools require unique owned states/tags, reviewed peak budgets and>=30GiB projected reserve; retain all previous images/resources/evidence. Musl native dependency checks use bounded actual Python RTLD_NOW loading for required shared objects; glibc uses strict ldd. Optional Tk is explicitly unavailable in supported slim/Alpine server recipes, never an exemption for app libraries. No NumPy assumption in pgvector's SQLAlchemy/list path.

Use fresh private pytest basetemp to avoid workstation Temp ACL collisions; never change unrelated Temp permissions. `infra_only.py` creates only new synthetic no-port resources and runs mocks/empty-schema fail-closed checks without migrations. Current scope prohibits migrations and full normal initialization harness; healthy full worker, transaction/concurrency and18-table restore need separate fresh-synthetic authorization. Never use originals, retained Step2H queues or default environment files. No candidate promotion or hosted-CI success is implied.

## Overnight source-only validation boundary (2026-11-13)

Read [overnight-progress.md](../development/overnight-progress.md). Current required Node is24.22.3/npm11.19.1; CI reads .nvmrc and all frontend Docker stages/shared pin agree. Do not bypass frontend.mjs's exact runtime check to claim acceptance on retained24.22.2. Type/lint/28 units ran only as explicitly labeled older-runtime diagnostics. Downloading/rebuilding the patched runtime is a separate pending verification step; no package payload/Python lock changed.

Low-resource policy tests can run with Python3.12: `python -B -m pytest --noconftest -p no:cacheprovider tests/test_ci_security.py tests/test_container_readiness.py tests/test_runtime_policy.py tests/test_image_scan_safety.py tests/test_native_probe.py -q`. They mock Docker/network/scanner/linker operations and never certify real images. Broader auth/payment/simulator/KHQR regressions used a fresh working directory, cleared inherited configuration, new ephemeral fixture signing values, non-resolvable database/Redis URLs and an egress guard; no root .env or retained data was used. Synthetic KHQR needs an explicit nonempty fixture merchant ID. Preserve private JUnit/log evidence; never publish it automatically.

Actual Linux native probe: `python scripts/ci/native_probe.py` inside a separately authorized new candidate/test image, before adopting a Python base. It is not wired into production startup or claimed executed on Windows. Full-runtime prepare/build/all need30GiB; non-stop runtime phases12GiB; synthetic backend-only harness remains10GiB. Stop remains available without storage allocation gating. Fresh PG/Redis integration, rebuild/Trivy/browser/hosted CI require the documented independent resource and authorization gates; original running PG/Redis are never integration fixtures.

## Batch 7B validation entry points (2026-11-11)

Read [BATCH_7B_REPORT.md](BATCH_7B_REPORT.md). The full stack shares `scripts/ci/runtime.py` between local Docker Desktop and GitHub Compose CI. Explicit APP_ENV=test/TOKOAI_SYNTHETIC_ONLY=1, uniquely generated resources/private contexts, empty bootstrap and zero host ports are mandatory. Test flags are rejected by API/worker outside test mode. Add `--scan` to require checksum-pinned Trivy HIGH/CRITICAL/secret rejection; it currently fails and must not be weakened. Use targeted phases/state only for its own new project; resume does not rerun migration. Keep original/Step2H/7A resources/evidence untouched.

Full backend via synthetic.py now passes378/no skips, including actual PG/Redis/ARQ fixtures. Final native and Alpine frontend type/lint/28 units/build pass; nine fixture Chromium flows pass. Use pinned .venv/node-v24.22.2-win-x64, not the workstation global24.12.0. Run browser after build completes; failed browser starts retain private stderr. Dependency lock strategy is unchanged; uv0.13.4 tools must be on PATH for locks/audit commands. Hosted CI, backend image clean status and pending Node security patch remain blockers. No auto Git/deployment/7C.

## Batch 7A reproducible synthetic verification - 2026-11-11

Read [BATCH_7A_REPORT.md](BATCH_7A_REPORT.md). Use Python 3.12 and patched isolated uv 0.13.4. pyproject.toml/uv.lock are authoritative; requirements.txt, requirements-tools.txt and requirements-bootstrap.txt are generated hashed exports. Do not edit exports, upgrade all dependencies blindly, or run uv sync against the retained workstation .venv. Install into a new venv with pip --require-hashes --only-binary=:all:; keep tooling isolated. Review targeted uv lock updates, export via scripts/ci/locks.py --write, check via scripts/ci/locks.py and audit via scripts/ci/audit.py. Registry/SRI integrity is checked for npm too. SQLAlchemy stays >=2.0.54,<2.1.

Local backend entry: `.venv/Scripts/python.exe scripts/ci/synthetic.py --context desktop-linux`. It creates NEW private resources/evidence, verifies empty head-0006 bootstrap, separates app/regression DBs, runs all tests with provider egress denied, stops only its own containers normally and retains generated schemas/volumes. Never point tests at root.env, native PostgreSQL, old volumes/queues or Step 2H databases. Current legacy containers and Step 2H evidence stay preserved. No data host ports or live provider secrets are allowed. The new source allowlist/root Docker exclusions protect build inputs.

Frontend: use exact .nvmrc Node 24.22.2/npm11.19.1; npm ci --ignore-scripts --include=dev --include=optional --no-audit --no-fund. From repo root, the pinned node runs `scripts/ci/frontend.mjs` (type/lint/unit/build, clean environment/loopback guard), then `scripts/ci/frontend.mjs --browser` with TOKOAI_BROWSER_BINARY set and build complete. Browser calls only fixture APIs; unique evidence paths preserve old artifacts. Run full npm audit separately with network available. Never overlap a build with standalone/browser serving. The current suite has 28 unit and nine browser tests.

354 local container backend tests/no skips and all listed frontend/policy/integrity gates pass; actual hosted CI, full Compose/Alpine/OS scans remain unverified. CI rehearsal now requires APP_ENV=test and TOKOAI_SYNTHETIC_ONLY=1; do not run it on an existing project. Follow the report's retention/storage controls and do not prune original/Step2H resources. 7A authorization is complete; no 7B, deployment or Git writes are authorized automatically.

## Recovery Step 2H synthetic validation baseline - 2026-11-11

Read [SECURITY_RECOVERY_STEP_2H.md](SECURITY_RECOVERY_STEP_2H.md). New project `tokoai-syn-2h-ffc8fb8016a3` is a private synthetic-only PG16/pgvector/Redis test track, independent of root.env/native PG/old volumes or credentials. Guarded head-0006 migrated fixtures live in `tokoai_synthetic_fixture_test`; strict-localhost tests use separate `tokoai_payment_test` with empty public and retained generated schemas. Redis fixtures use only DB15/UUID keys. Runner network namespace is the new PG container; localhost is never the Windows host. All providers are disabled/mock-backed with an external Python egress guard. Keep APP_ENV=test, independent generated credentials, TOKOAI_KEEP_TEST_SCHEMAS=1, no host ports and restart=no.

Final 296 Linux/container backend tests pass/no skips; pip check and 103 syntax parses pass. Backup/repository-Git simulator tests and frontend/full Compose/remote/provider checks were excluded explicitly, not claimed passed. Do not rerun recorded one-shot initializers/tests-only gate against populated databases. New code validation requires a reviewed rebuilt runner/fresh generated regression target while preserving evidence and strict fixture guards. The disposable image constrained 79 dependencies to already tested versions (SQLAlchemy 2.0.54); repo requirements still need a reviewed lock. No original legacy resource, account/key/schema or product source changed; five originals remain off/restart=no. Batch 7 needs separate authorization; the legacy recovery gates remain.

## Git security remediation stop point - 2026-11-10

Follow [GIT_SECURITY_REMEDIATION.md](GIT_SECURITY_REMEDIATION.md). Do not resume Batch 7 or commit/push/merge/deploy/rewrite history/rotate real accounts without explicit approval. Historical bootstrap/signing/webhook defaults require manual use inventory and rotation where activity cannot be ruled out.

simulate_tiktok_chat.py no longer reads application settings/.env or an application signing key. Import is inert. Execution requires APP_ENV=test, TOKOAI_SIMULATOR_ENABLED=1, TOKOAI_SIMULATOR_SECRET and explicit numeric-loopback URL/fixture identities; a local address alone does not establish a disposable backend. Routine tests must use MockTransport/ASGI fixtures, never a live webhook/model/provider or application DB. Do not run recreate_db/local_fix_db/seeds for password resets. The remediation runbook documents exact-account password reset, token/automation-version invalidation and coordinated JWT/provider key changes without storing values in source, logs or CLI arguments.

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
