# Batch 6 - Production infrastructure and security readiness

2026-11-10 (Asia/Bangkok). Implemented the work safely verifiable in this environment. **Release remains blocked.** Baseline: ab7facd5135c25703e65a23340104a99bf6fbcd3 plus preserved unadded to the repository batches 1-5. The manifest below compares saved starting SHA256 hashes, not the older HEAD. No commit, production deployment, real merchant migration, live provider call or schema deletion occurred.

## Completed implementation

**Runtime security / A05 follow-up.** Browser login now uses host-only HttpOnly SameSite=Strict cookies, with Secure __Host cookies and HTTPS mandatory in staging/production. Exact trusted Origin, Fetch Metadata and a session-bound custom-header CSRF proof protect unsafe cookie requests. GET session returns current DB profile, original expiry and opaque view/CSRF IDs; JWTs are not returned. Original Bearer API contracts, database account/role/membership/token-version authorization and all-session logout remain. Existing localStorage JWTs exchange once and are removed without extending expiry. Private blob images, session-qualified queries and command IDs retain their fences. Cross-tab logout, initial restore races, expired sessions and delayed old-view 401s cannot expose/reset a newer private view. Failed revocation is explicitly local-only logout, never a false server-revocation claim. No refresh or per-device session table was added.

Official Node review retained **24.22.2** consistently in existing .nvmrc, package engine, all frontend image stages and CI version-file usage. The [official November 11 HIGH pre-alert](https://raw.githubusercontent.com/nodejs/nodejs.org/main/apps/site/pages/en/blog/vulnerability/november-2026-security-releases.md) has **no published replacement patch/CVE details on November 10**. [24.22.2](https://nodejs.org/en/blog/release/v24.22.2) is a verified published release; no version was invented. Its existing pins did not need a content change. Runtime release remains blocked pending the actual security release; npm audit does not audit Node.

**Newly discovered Python vulnerabilities remediated.** An isolated pip-audit 2.10.1 tool audited the existing installed backend (not its own tool dependencies). Original JSON contains **59 entries / 52 distinct reported IDs in five packages**, with repeated aliases; this is not a claim of 59 independent exploits. Targeted published fixes were checked against official maintainer/PyPI records, installed, pinned where applicable and regression-tested:

| Package | Before | After | Baseline entries |
|---|---|---|---|
| Pillow | 12.3.0 | 13.0.0 | 39 |
| PyJWT | 2.14.0 | 2.15.1 | 2 |
| pyasn1 | 0.6.4 | 0.6.5 | 4 |
| certifi | 2026.7.22 | 2026.10.23 | 2 |
| pip | 25.0.1 | 26.3 | 12 |

[Original advisory IDs/descriptions/fixes](BATCH_6_PYTHON_AUDIT_BASELINE.json), [final installed Python audit](BATCH_6_PYTHON_AUDIT.json) and [full npm audit](BATCH_6_NPM_AUDIT.json) preserve exact machine evidence. Both final audits contain **zero known vulnerabilities**. Sources: [Pillow 13 release/security changes](https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html), [PyJWT releases](https://github.com/jpadilla/pyjwt/releases), [pyasn1 0.6.5](https://github.com/pyasn1/pyasn1/releases/tag/v0.6.5), [certifi](https://pypi.org/project/certifi/), [pip 26.3](https://pypi.org/project/pip/26.3/). Requirements pin the four runtime packages; Docker/CI pin pip 26.3. Other backend dependencies remain incompletely locked. No automatic force fix, advisory exclusion, lint weakening or application requests dependency was introduced; the ignored audit tool has its own dependencies.

**Infrastructure / A26 partial closure.** Compose now declares PostgreSQL/pgvector, authenticated Redis **7.4.12** (verified [official release](https://github.com/redis/redis/releases/tag/7.4.12)), FastAPI, ARQ and Next readiness/health dependencies, private DB/Redis networking, persistent private media, Redis AOF/everysec/noeviction/ACL, file-backed secrets, non-root/read-only app containers, tmpfs and rotating logs. Worker shutdown grace exceeds job timeout; async DB/Redis pools close on shutdown. Root/backend images agree on Python 3.12 and safe logging; frontend API URL is an explicit build argument, not ineffective runtime-only configuration. The Gemini helper now uses central settings, including secret files. Startup checks schema but never migrates it. A guarded fresh disposable bootstrap and isolated Compose startup/restart/shutdown/Redis/media persistence CI script are added to the repository.

**Recovery/observability.** Added bounded liveness/readiness checks for actual Alembic head, vector, Redis, writable media access and worker heartbeat. Process liveness never claims provider readiness. Structured JSON logs whitelist safe metadata/exception classes and omit raw messages/arguments/JWTs/queries/private contacts/driver errors; Uvicorn access logs are disabled and ARQ uses the safe formatter from process start. Independent-secret operational metrics scope each business read by shop and export only global backlog/review/failure/auth/payment counts, with typed Prometheus counters/gauges and dependency-failure 503s. Alert rules exist for scrape failure, ambiguous/failed work, backlog, payment exceptions and auth spikes. No monitoring server/receiver or external alerts were activated.

Exclusive pg_dump archives include credential-free SHA256 manifests and refuse overwrite. Restore validates a trusted archive and only creates a **new retained loopback disposable DB**, never overwrites/drops/stamps existing data. Real backup/restore testing uses actual migrations and synthetic exact owner-attested receipts, tenant constraints, paused automation, uncertain turns/outbox and vector indexes. Corruption/overwrite/non-test guards pass. [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md) covers TLS/secrets, roles/media snapshots, retention proposals, key/session recovery, uncertain effects, RPO/RTO/PITR gaps and separately approved real cutover.

**A10/A30 stronger evidence.** Real Redis Lua/account-budget/debounce isolation tests pass. An actual ARQ child process was killed after the PostgreSQL generation checkpoint; expired-lease recovery requires review/takeover and performs no repeated generation. The generator is an explicitly injected test sentinel, never a real model/provider. An isolated Redis AOF instance survived actual shutdown/restart with its unique marker intact. This does not establish distributed exactly-once delivery or external acknowledgment.

**Provider readiness.** [PROVIDER_READINESS.md](PROVIDER_READINESS.md) records exact public sources, API-family differences and missing product/wire/signature/scope/idempotency/finality/credential requirements. General TikTok developer webhook guidance and Shop Customer Service send-message documentation are not assumed to match the existing normalized page/open-ID wire. NBC MD5 transaction-query documentation does not authenticate the old callback. No verified merchant-specific courier/sandbox contract or credential was available. DisabledAdapter and carrier boundaries remain unconditional; receipt OCR never settles; existing manual merchant bank/COD/parcel operations remain.

## Validation and limitations

| Check | Executed result |
|---|---|
| Full backend after security updates and monitoring fix | **298 passed, 0 skipped**, 102 existing dependency/datetime warnings, **135.37 seconds** |
| Real PostgreSQL/pgvector included | **128 cases**, including concurrent checkout/cancellation/settlement/fulfillment, auth/tenant/policy/outbox, cookie revocation, metrics, migration and backup restore; ARQ case overlaps Redis |
| Real Redis included | **3 passed**: atomic shared login budget, bounded tenant debounce, real ARQ process crash/review; no FLUSH |
| Redis restart persistence | Passed actual stop/start/AOF marker recovery in isolated WSL Redis 7.4.12, port 55679, DB 15; source SHA256 verified; WSL default overcommit warning remains operator work |
| Backup/restore | Passed actual PG 17.7 pg_dump/pg_restore into new retained test DB; hash/overwrite/non-test guards; synthetic data only, not full-size merchant/media/PITR recovery |
| Migrations | Actual fresh/incremental/negative reconciliation paths pass; **20261109_0006 / 18 model tables** unchanged |
| Python syntax/dependencies | **104 files parsed**, pip check passes; scoped Ruff passes |
| Broad Ruff | **Fails on 110 pre-existing findings** (baseline 112; two touched unused imports removed). Examples auth.py module import E402, settings.py E402/unused import and fixture redefinitions. No broad auto-fix/suppression |
| Installed Python vulnerability audit | **0 known vulnerabilities**, original 59 entries retained; no OS/image audit implied |
| Windows frontend | Verified portable **Node 24.22.2 / npm 11.19.1**; TypeScript, zero-warning lint, **22 unit tests**, production Turbopack/20 static pages and standalone serving pass |
| Linux frontend | WSL Ubuntu 26.04, checksum-verified official Linux Node 24.22.2; clean npm ci, TypeScript, zero-warning lint, **22 tests**, production build and full npm audit pass; not Alpine/container evidence |
| Browser | **9 passed**, real Chromium/fixture-only APIs, **15.24 seconds**; private blob/missing image, no readable JWT/localStorage, current staff/expiry, logout CSRF/reload, unchanged manual COD/reply safeguards and truthful merchant states |
| Full npm audit | **0 info / low / moderate / high / critical**, dev/optional included; upstream legacy ESLint peer metadata warnings remain visible |
| Compose/static operations | `docker compose ... config --quiet` and POSIX `sh -n scripts/compose_rehearsal.sh` pass; YAML parses |
| Docker/Linux containers | **Blocked/unexecuted**: daemon pipe docker_engine not found. Images were not built/pulled/run; full Compose startup, container ACL/UID/media mounts, graceful recovery and Alpine builds are unverified |
| CI / metrics alerts | New jobs/rules added to the repository, **no remote run or Prometheus/pager drill claimed**. No monitoring server/receiver configured; rule syntax is YAML-checked, not promtool-validated |
| Providers / TLS / load / off-site recovery | **Unverified/unexecuted**; no sandbox credentials/live calls, production ingress, measured SLA/RPO/RTO, off-site restore/PITR or merchant cutover |

Final typed-metrics formatting and preserved private media/cookie behavior were additionally checked after the full suite: **15 targeted API/PostgreSQL tests passed**, 10.32 seconds. Earlier attempts that failed were not counted as passes: Redis parallel-target build link failure was corrected with the normal single make target; WSL temporary staging/CRLF audit-script issues were corrected in retained Linux staging; a sandbox-blocked npm audit was rerun with network access and saved as zero. The system Node installation was not changed. Full local artifacts/logs remain under ignored .venv/batch6-*, not added to the repository customer data.

**Preservation evidence:** saved starting hashes match all models, all migrations, and services/payments.py, orders.py, fulfillment.py, automation.py, outbox.py, inbound.py, media.py, merchant_reporting.py and delivery.py byte-for-byte. Cookie transport extends core/auth.py without replacing current DB authorization. Frontend private-image/order/reply helper files, design tokens/fonts/theme are preserved. One shop per owner, exact inventory/stock restoration, bank/COD evidence, tenant FKs, lock order, policy epochs/takeover/session checks and disabled sender/carrier safeguards remain. No real merchant data, legacy identity/history, stock or financial record was rewritten.

The isolated standalone frontend, Redis instance and dedicated PostgreSQL cluster were stopped after validation. All generated test schemas, restore databases, archives, persistence files and browser artifacts are retained. No application service was stopped.

## Release blockers and next batch

1. Apply the officially published Node HIGH security update when available; verify release/checksums, update all pins and rerun gates. No patch version exists to apply on this review date.
2. Run the added to the repository disposable Compose rehearsal on an available Docker host, inspect real non-root/read-only/secrets/media/Redis mounts, verify fresh health, graceful shutdown/restart/kill recovery and Alpine images, run CI and image/OS scanning. No daemon was started because unrelated containers could auto-start.
3. Provision approved same-site TLS/ingress, secret rotation/access controls, encrypted off-site DB/media/role backups, restore/alert drills and measured retention/RPO/RTO/load capacity. No jobs delete ledgers or uncertain work. Single-worker heartbeat/process-local counters need fleet aggregation before scaling.
4. Select the actual TikTok product/version and obtain authoritative contracts plus approved sandbox credentials. Verify inbound wire/signature, timeout/idempotency/reconciliation/delivery and bank/courier merchant/finality contracts before a separately reviewed adapter/cutover. Keep unsupported providers disabled.
5. Finish backend reproducible locking and dependency/OS CI evidence; MFA/account recovery/per-device session management and stronger XSS/CSP defenses; reviewed legacy cost/identity/financial reconciliation and returns/refunds workflows. A stolen legacy Bearer token remains valid until expiry/revocation; cookie transport does not erase that risk.

**Recommended Batch 7:** published Node patch plus disposable container/image/CI/monitoring/off-site recovery and load rehearsal first; verified provider sandbox work only after its contract/credentials are supplied. No schema migration is required for Batch 6. Deployment requires rebuilding frontend/backend, providing the new secret/URL/cookie settings, preserving existing database/private media volumes and applying only separately approved reviewed migrations. Do not deploy or migrate real data based on this report alone.

## Exact Batch 6 file manifest

The list below is generated from saved initial hashes; it excludes all prior-batch-only changes and ignored runtime/test artifacts. No file was deleted in Batch 6.

**60 files added or modified.**

- `.dockerignore`
- `.env.example`
- `.github/workflows/ci.yml`
- `.gitignore`
- `AGENTS.md`
- `Dockerfile`
- `Dockerfile.backend`
- `Dockerfile.frontend`
- `README.md`
- `app/api/v1/auth.py`
- `app/api/v1/operations.py` (new)
- `app/config.py`
- `app/core/auth.py`
- `app/core/browser_session.py` (new)
- `app/core/logging.json` (new)
- `app/core/observability.py` (new)
- `app/core/redis.py`
- `app/main.py`
- `app/ops/backup.py` (new)
- `app/ops/bootstrap_test.py` (new)
- `app/ops/probe.py` (new)
- `app/services/gemini.py`
- `app/services/persona_learner.py`
- `app/worker/worker.py`
- `docker-compose.yml`
- `docs/api_testing_tutorial.md`
- `docs/project-context/AI_AGENT_WORKFLOW.md`
- `docs/project-context/ARCHITECTURE.md`
- `docs/project-context/BATCH_6_NPM_AUDIT.json` (new)
- `docs/project-context/BATCH_6_PYTHON_AUDIT.json` (new)
- `docs/project-context/BATCH_6_PYTHON_AUDIT_BASELINE.json` (new)
- `docs/project-context/BATCH_6_REPORT.md` (new)
- `docs/project-context/CODEBASE_MAP.md`
- `docs/project-context/CONTEXT_INDEX.md`
- `docs/project-context/CURRENT_STATE.md`
- `docs/project-context/DATABASE_AND_API.md`
- `docs/project-context/DEVELOPMENT_GUIDELINES.md`
- `docs/project-context/FEATURES_AND_STATUS.md`
- `docs/project-context/OPERATIONS_RUNBOOK.md` (new)
- `docs/project-context/PROJECT_OVERVIEW.md`
- `docs/project-context/PROVIDER_READINESS.md` (new)
- `docs/project-context/TECHNICAL_AUDIT.md`
- `frontend/src/app/login/page.tsx`
- `frontend/src/app/register/page.tsx`
- `frontend/src/context/AuthContext.tsx`
- `frontend/src/lib/api.ts`
- `frontend/tests/browser-smoke.cjs`
- `frontend/tests/product-image.test.cjs`
- `ops/alerts.yml` (new)
- `ops/redis.conf` (new)
- `requirements.txt`
- `scripts/compose_rehearsal.sh` (new)
- `scripts/prepare_infra_test.py` (new)
- `tests/helpers/crash_worker.py` (new)
- `tests/test_backup_rehearsal.py` (new)
- `tests/test_browser_sessions.py` (new)
- `tests/test_browser_sessions_postgres.py` (new)
- `tests/test_operations.py` (new)
- `tests/test_operations_postgres.py` (new)
- `tests/test_worker_crash_redis.py` (new)
