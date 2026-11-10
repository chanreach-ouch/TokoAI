# Batch 5 — Dependency Security and Merchant Dashboard Reliability

2026-11-10, Asia/Bangkok. Implementation and local verification completed; release remains blocked as listed below. Baseline: ab7facd5135c25703e65a23340104a99bf6fbcd3 plus the preserved uncommitted batches 1–4. The exact manifest compares saved starting file hashes, not the older HEAD. No commit, deployment, live provider enablement or application/staging/production migration occurred.

## Completed fixes

**Dependency security:** Next/eslint-config-next 16.4.6, React/DOM 19.3.1, React types 19.3.0, ESLint 10.14.0 and typescript-eslint 8.72.2 replace unsupported Next 14/ESLint 8. Node .nvmrc and all Docker stages pin 24.22.2; packageManager is npm 11.19.1. The complete original audit has 14 affected package groups (1 critical, 6 high, 7 moderate) with **37 direct advisory URLs**; all reported npm entries are resolved. [Baseline JSON](BATCH_5_AUDIT_BASELINE.json), [final JSON](BATCH_5_AUDIT_FINAL.json) and [all dependency paths/fixes](BATCH_5_DEPENDENCIES.md) preserve exact evidence. Final full-tree audit: **zero vulnerabilities at every severity**.

Official Next 16/React 19 migration guidance was followed. ESLint flat configs and explicit lint CLI replace removed next lint; automatic JSX and generated Next type includes are updated. React effect/ref usage, request subscriptions, modal selection resets, authenticated-image rendering and API login redirection were made compatible without removing security/session/command guards. Two invalid Tailwind-4 spacing expressions in the existing Tailwind-3 card source were translated to the equivalent defined spacing tokens. Turbopack builds pass; no routing architecture replacement, React Compiler, Cache Components or theme redesign was introduced.

Only vulnerable minimatch consumers (typescript-estree, config-array, eslint) use scoped 11.0.5 overrides; their function/class and glob APIs are exercised. Next's official compatibility adapters retain legacy React/import rules on ESLint 10. npm still warns about older peer declarations from eslint-plugin-react 7.37.5, eslint-plugin-import 2.32.0 and eslint-plugin-jsx-a11y 6.10.2. Runtime probes execute TypeScript, React, accessibility and Next rules successfully. Strict-peer installation is not claimed. No force fix, legacy-peer flags, advisory exclusions, new rule disabling, generated dependency patch or build-check suppression was used.

CI separates install, typecheck, lint, regressions, build and full low-severity audit on Windows/Linux, preventing a later successful PowerShell command from masking an earlier failure. Docker uses the same lockfile and explicit gates. The Windows native install uses the official Node archive with verified SHA256; the global/system runtime was not changed.

**A12 merchant reliability — requested scope implemented/tested:**

- Dashboard, analytics, CRM and payments use recorded API responses. Fabricated revenue/products/customers/receipt records, synthetic charts, growth/AI-resolution percentages and failure-to-demo fallbacks are removed. Shared session-qualified abortable queries distinguish loading, successful empty, failed and denied reads; old-session or old-route responses are hidden. Staff/owner access still comes from current backend authorization.
- Read-only services/merchant_reporting.py reuses the prior exact bank/COD settlement predicate. Financial totals and the receipt ledger require actual owner-attestation evidence; old PAID/SHIPPED/OCR VERIFIED values do not qualify. Bank-verified receipts remain zero because verification is disabled. Delivery does not collect COD. Actual receipt references and receipt timestamps are displayed; daily totals use Cambodia time, not order creation dates. These are current reporting reads, not certified accounting snapshots.
- AI-assisted attribution requires the exact trusted turn action key and matching shop/channel/buyer generated AUTOPILOT turn. Unknown provenance is unattributed, never relabeled human sales or autonomous delivery. Quota fields are message counts, not Gemini token telemetry. Conversion is unknown without a recorded funnel.
- CRM funds/counts use explicit tenant-qualified User/customer associations and exact receipts, not inflated legacy counters. Missing contacts/address are unknown, not Phnom Penh or an invented carrier. Original legacy CRM fields remain untouched; inbox historical CRM totals are explicitly marked unverified.
- BI/consultant tools share receipt-based reporting. Missing historical COGS/profit/drop-off evidence is NULL; no 55% cost/profit or fixed abandonment reason is invented. Forecasts use exact product snapshots, not ambiguous SKU matching; no-history forecasts are unknown. New products without entered cost no longer receive a guessed 55% cost. Existing catalog costs/defaults remain for reviewed reconciliation and unit margins are labeled estimates. Model/report failures return unavailable (503), not successful analysis.
- Integrations separate persisted configuration from unverified/disabled provider capability. Saving identifiers never claims a handshake, bank verification or carrier connectivity. Saves check current owner/session under owner/shop locks, page conflicts and automation epochs. The named shop must exist before integration updates; no temp shop is invented. Shop creation cannot claim another/unowned legacy shop. No live integration was enabled.
- Both onboarding routes share actual shop/product persistence and authenticated image drafts. Defaults no longer create fictional products/identifiers. Failed saves never advance; unknown outcomes require reviewing saved records before another action. In-flight guards prevent duplicate UI submissions. There is no fabricated sale animation. Settings initialize from successful reads and show persisted-save feedback; AI pause uses ai_enabled, independently of account/shop suspension. Trust-mode copy matches backend actions. Unsupported billing/currency/global-search/notification controls are disabled or explicitly unavailable. Staff creation does not claim an invitation email was sent.
- CSV buttons create real downloadable files from recorded rows, quote values and neutralize spreadsheet formulas. Fake PDF/Excel/affiliate/clipboard success paths are removed. Desktop/mobile fixed inbox counts, fake quota/autonomy and Bakong-verified badges are removed. The live inbox's unsigned sample injection bar is removed; testing stays in the separate simulator with previous business-action guards. The existing shell, theme classes, Inter/Kantumruy Pro, private image blobs and order/reply command IDs remain.

**Preserved safeguards:** baseline hashes were checked for payments/orders/fulfillment/automation/outbox/inbound/auth, order model, migration 0006 and frontend private-image/manual-reply/fulfillment helpers. Native Gemini/FastAPI/PostgreSQL/Redis, one shop per owner, current DB/session/tenant/trust/takeover authorization, transactional inventory/payment/COD and unconditional DisabledAdapter/carrier boundaries remain. No historical financial/identity/source record was merged, deleted or automatically reclassified.

## Validation

| Check | Result and limits |
|---|---|
| Full backend pytest tests/ | **284 passed, 2 skipped**, 101 dependency/datetime deprecation warnings, 178.58 s |
| Real PostgreSQL/pgvector cases included | **124 passed**, including concurrent checkout/cancellation, settlement, fulfillment, auth/tenant/policy/outbox and new reporting |
| Migration + new reporting/consultant targeted run | **31 passed** (13 schema, 13 reporting PostgreSQL, 5 consultant); final reporting recheck **18 passed** after the last reporting edits |
| Fresh/incremental migration verification | Passed actual base/head and supported incremental upgrades; **head 20261109_0006 / 18 model tables** unchanged |
| Python syntax/dependencies | **90 files parsed**, pip check: no broken requirements; no claim of a Python CVE audit |
| Changed backend/test Ruff scope | Passed, eight files |
| Broad Ruff app/tests/alembic | **Failed: 112 existing findings** outside the cleaned scope; examples auth.py:73 E402, settings.py:62 E402, fixture redefinitions/unused imports. Full local output .venv/batch5-ruff-broad.log. No unrelated broad auto-fix |
| Clean npm ci on patched Node/npm | Passed; upstream peer metadata warnings retained |
| TypeScript / lint | Passed; **zero errors/warnings**, no suppression |
| Frontend regression tests | **20 passed**, including CSV/download/receipt/integration truth and preserved private-image/session/reply/fulfillment tests plus lint-rule probes |
| Production build | Passed native Windows **Next 16.4.6 Turbopack**, TypeScript and all 20 static pages; standalone serving passed on Node 24.22.2 |
| Real Chromium fixture flows | **8 passed**, final run 16.20 s: manual COD lifecycle, duplicate reply, private/missing image, empty APIs, errors/403, actual receipt labels, failed integration/onboarding saves, staff/expired sessions |
| Desktop/mobile inspection | Two bounded rounds; final screenshots show correct empty states, no fixed mobile badge, no horizontal page overflow; artifacts .venv/batch5-browser |
| Full npm audit | **0 info / low / moderate / high / critical**; no omitted dev/optional scope |
| Whitespace and preserved hashes | git diff --check passes; core safeguard/migration/helper hashes match starting baseline |
| Real Redis | **2 skipped**, no redis-server executable locally; existing fail-closed mocks pass; CI Redis configuration remains |
| Docker/Linux/remote CI | **Blocked/unexecuted locally**. Docker reports `open //./pipe/docker_engine: The system cannot find the file specified`. CI configuration is not a claimed remote result |

Tests used fresh UUID schemas in the dedicated loopback PostgreSQL 17.7/pgvector tokoai_payment_test database on port 55439, with TOKOAI_KEEP_TEST_SCHEMAS=1. No schemas were dropped; data remains for inspection. The test database and standalone frontend are stopped at handoff. Browser APIs were fully intercepted with fixture data; foreign requests were blocked. No real bank, TikTok, carrier, model or existing merchant database was contacted for validation.

Intermediate failures were corrected and rechecked: a new reporting join needed aliases to avoid SQLAlchemy correlation, one new fixture lookup needed a channel qualifier, and the first Turbopack build exposed the invalid spacing expressions. Six migration tests also caught a stray `s` introduced after the saved Batch 5 baseline; removing that byte restored the **exact original 0006 SHA256** 901155441bf393f5f18c6b4037b6e0f17ae8dfa9019fce13daf474edab5764f5. No migration semantics were changed. The subsequent full suite and all 13 migration tests pass.

## Remaining security risks and release blockers

There are **no remaining npm advisories** in the reviewed lockfile. There is a separate **Node.js 24.22.2 runtime HIGH security pre-alert**: the [official announcement](https://github.com/nodejs/nodejs.org/blob/main/apps/site/pages/en/blog/vulnerability/november-2026-security-releases.md) schedules further 22/24/26 fixes on or after **November 11, 2026**. The patch and exact CVE identifiers are unavailable on this November 10 review. The latest published 24.x patch has been applied; a further fix cannot be invented. **Keep release blocked, apply that update and revalidate when published.** npm audit does not cover Node, the OS or container base. [Node release/checksum and dependency details](BATCH_5_DEPENDENCIES.md).

Upstream lint peer metadata still needs correction despite passing official-adapter runtime coverage. LocalStorage JWT exposure, recovery/MFA/session UX, official TikTok wire/ack/idempotency and bank/carrier contracts, measured SLA/load, retention/alerts, backup/restore and approved migration/cutover rehearsal remain open. Uncertain pre-ledger effects, old CRM/cost defaults, unknown shipping outcomes and return/refund workflows require explicit reconciliation; none was silently backfilled. Real Redis/container/Linux/remote execution remains unverified. Broad Ruff remains a failed repository-wide check, not hidden by the scoped pass.

## Migration/deployment requirements and next batch

Batch 5 introduces **no new database migration**; existing approved schema head stays 0006. Backend/frontend reporting contracts should be released together after review (new nullable BI fields, current receipt source labels, message quota naming, explicit integration capability fields and create-shop-before-integration flow). Use the pinned patched Node/npm and lockfile, and apply the announced Node security fix before any approved launch. The user's system Node was not changed. Preserve private durable image storage, all earlier migration/history/data review requirements and disabled provider boundaries.

Next recommended batch: **the November Node security update first**, then provider-contract/sandbox verification and production operations (restore rehearsal, monitored durable queues, retention and reviewed cutover). Review historical cost/CRM/source evidence and define returns/refunds separately before exposing accounting or automatic-restocking claims. No deployment or application database migration is authorized by this report.

## Exact repository files changed

**63 paths**, relative to the saved Batch 5 starting hashes. Generated ignored dependencies, portable runtime, builds, logs and retained test schemas are excluded. Earlier dirty work was preserved.

- [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
- [AGENTS.md](../../AGENTS.md)
- [Dockerfile.frontend](../../Dockerfile.frontend)
- [app/api/v1/analytics.py](../../app/api/v1/analytics.py)
- [app/api/v1/consultant.py](../../app/api/v1/consultant.py)
- [app/api/v1/customers.py](../../app/api/v1/customers.py)
- [app/api/v1/products.py](../../app/api/v1/products.py)
- [app/api/v1/seller.py](../../app/api/v1/seller.py)
- [app/services/merchant_reporting.py](../../app/services/merchant_reporting.py)
- [docs/project-context/AI_AGENT_WORKFLOW.md](../../docs/project-context/AI_AGENT_WORKFLOW.md)
- [docs/project-context/ARCHITECTURE.md](../../docs/project-context/ARCHITECTURE.md)
- [docs/project-context/BATCH_5_AUDIT_BASELINE.json](../../docs/project-context/BATCH_5_AUDIT_BASELINE.json)
- [docs/project-context/BATCH_5_AUDIT_FINAL.json](../../docs/project-context/BATCH_5_AUDIT_FINAL.json)
- [docs/project-context/BATCH_5_DEPENDENCIES.md](../../docs/project-context/BATCH_5_DEPENDENCIES.md)
- [docs/project-context/BATCH_5_REPORT.md](../../docs/project-context/BATCH_5_REPORT.md)
- [docs/project-context/CODEBASE_MAP.md](../../docs/project-context/CODEBASE_MAP.md)
- [docs/project-context/CONTEXT_INDEX.md](../../docs/project-context/CONTEXT_INDEX.md)
- [docs/project-context/CURRENT_STATE.md](../../docs/project-context/CURRENT_STATE.md)
- [docs/project-context/DATABASE_AND_API.md](../../docs/project-context/DATABASE_AND_API.md)
- [docs/project-context/DEVELOPMENT_GUIDELINES.md](../../docs/project-context/DEVELOPMENT_GUIDELINES.md)
- [docs/project-context/FEATURES_AND_STATUS.md](../../docs/project-context/FEATURES_AND_STATUS.md)
- [docs/project-context/PROJECT_OVERVIEW.md](../../docs/project-context/PROJECT_OVERVIEW.md)
- [docs/project-context/TECHNICAL_AUDIT.md](../../docs/project-context/TECHNICAL_AUDIT.md)
- `frontend/.eslintrc.json` — removed (replaced by flat ESLint configuration).
- [frontend/.nvmrc](../../frontend/.nvmrc)
- [frontend/eslint.config.mjs](../../frontend/eslint.config.mjs)
- [frontend/package-lock.json](../../frontend/package-lock.json)
- [frontend/package.json](../../frontend/package.json)
- [frontend/src/app/dashboard/admin/page.tsx](../../frontend/src/app/dashboard/admin/page.tsx)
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
- [frontend/src/components/IntegrationSettings.tsx](../../frontend/src/components/IntegrationSettings.tsx)
- [frontend/src/components/MerchantOnboarding.tsx](../../frontend/src/components/MerchantOnboarding.tsx)
- [frontend/src/components/MerchantState.tsx](../../frontend/src/components/MerchantState.tsx)
- [frontend/src/components/MobileBottomNav.tsx](../../frontend/src/components/MobileBottomNav.tsx)
- [frontend/src/components/OrderFulfillment.tsx](../../frontend/src/components/OrderFulfillment.tsx)
- [frontend/src/components/ProductImage.tsx](../../frontend/src/components/ProductImage.tsx)
- [frontend/src/components/Sidebar.tsx](../../frontend/src/components/Sidebar.tsx)
- [frontend/src/components/Topbar.tsx](../../frontend/src/components/Topbar.tsx)
- [frontend/src/components/ui/card.tsx](../../frontend/src/components/ui/card.tsx)
- [frontend/src/lib/api.ts](../../frontend/src/lib/api.ts)
- [frontend/src/lib/merchant-query.ts](../../frontend/src/lib/merchant-query.ts)
- [frontend/src/lib/merchant-report.ts](../../frontend/src/lib/merchant-report.ts)
- [frontend/src/lib/types.ts](../../frontend/src/lib/types.ts)
- [frontend/tests/browser-smoke.cjs](../../frontend/tests/browser-smoke.cjs)
- [frontend/tests/lint-policy.test.cjs](../../frontend/tests/lint-policy.test.cjs)
- [frontend/tests/merchant-report.test.cjs](../../frontend/tests/merchant-report.test.cjs)
- [frontend/tests/product-image.test.cjs](../../frontend/tests/product-image.test.cjs)
- [frontend/tsconfig.json](../../frontend/tsconfig.json)
- [tests/test_merchant_consultant.py](../../tests/test_merchant_consultant.py)
- [tests/test_merchant_reporting_postgres.py](../../tests/test_merchant_reporting_postgres.py)
