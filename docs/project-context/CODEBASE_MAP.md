# Codebase map

## Product excellence V2 entry points — 2026-12-01

AI changes reuse `app/agent/{context,grounding,language,retrieval}.py` and existing settings preview validation. Catalog API adds optional bounded `limit`/`offset`, retaining owner authorization/array responses. No model/migration/dependency changes. `scripts/ai_quality/conversation_eval.py` supplies the actual-PG development probe; `live_eval.py`/`live_scenarios_v2.json` prepare bounded separately approved raw-model review with dry-run default. Existing evaluators/pilot disclosure oracles recognize both historical cards and natural fact sentences without vacuous money checks.

Shared frontend design-system adds MetricStrip; Sidebar/Topbar/globals/layout apply the existing cobalt/light identity consistently. AssistantPreview extends bounded conversation input; catalog adds24-product pages/mobile search, ProductImage lazy loading, and inbox adds filters/timestamps/nonoverlapping visible-tab polling. Overview/analytics/payments/settings/consultant/orders receive the scoped presentation/query repairs in [V2 report](../development/product-excellence-v2-report.md). Existing browser harnesses cover13 prior actual flows, six product flows and13 fixtures separately.

Public `app/page.tsx`, `app/login/page.tsx` and `app/register/page.tsx` correct inherited unsupported marketing/provider claims and label preview simulations, illustrative prices/ROI/FX and one-shop policy. Public-only private browser evidence covers these routes at six widths with API offline; no provider behavior or theme change.

`scripts/dev/start.ps1` → `scripts/dev/local.py`: fresh guarded runtime, health/URL/private account instructions, Next development server and exact-session stop marker; Windows owned Node tree then normal owned data shutdown, no cleanup/resume/original operation. Existing pilot duplicate envelopes now reuse event timestamps across wall-clock boundaries, preserving application mismatch rejection. New tests: `test_product_v2.py`, `test_local_preview.py`, `test_pilot_webhook_clock.py`; existing AI/product PG tests cover current-name tenant/ambiguity and catalog windows. Synthetic source allowlist includes development helpers/review JSON. Private final evidence `.venv/tokoai-ci-tc0qfn47/product-v2-evidence.json`; [startup instructions](../../scripts/dev/README.md). F2–F5 stay paused.

## Product excellence entry points — 2026-12-01

AI changes reuse `app/agent/{context,language,retrieval,grounding,preferences,workflows,rag}.py`; preview history validation remains in `app/api/v1/settings.py`. `app/services/provider_dispatch.py` adds mock-only selection, not live dispatch. No model/migration/dependency changes. New checks: `tests/test_product_intelligence.py`, `test_product_intelligence_postgres.py`; fixed corpus `tests/fixtures/ai_quality/product-v2.json` and runner `scripts/ai_quality/product_eval.py`.

Frontend `AssistantPreview.tsx` replaces the ai-setup single-question page; `ProductEditor.tsx` uses existing authorized catalog PATCH. MobileBottomNav adds a native More dialog; Sidebar/Topbar/layout/shared design-system improve navigation/accessibility without changing the theme. Settings/inbox/catalog/orders/admin/onboarding/consultant receive the scoped repairs described in [product report](../development/product-excellence-report.md). Existing actual/fixture browser harnesses carry new preview/edit/navigation/order checks. Private evidence `.venv/tokoai-ci-62xm7mhs/product-quality-evidence.json` links baseline/final actual-service results and screenshots. F2–F5 remain paused; historical release manifests are not current product-source attestations.

## Batch 10 release preparation — 2026-11-22

`app/core/runtime_config.py`: shared fail-closed production policy; `transport.py`: verified PostgreSQL/Redis/ARQ TLS and URI credentials; API/worker startup and Alembic wire it through existing lifecycles. `app/ops/validate_config.py`: redacted no-network preflight; `backup.py`: public namespace inventory handling without cleaning data. No new model/revision/dependency.

`scripts/release/`: exact inherited blocker consolidation, local source manifest and mandatory GO check; owned client/clean-catalog migration fixtures, real worker/observability/restore/source rollback, dependency interruption and tiny cached-base packaging. [README](../../scripts/release/README.md) defines scope. `ops/production.env.example` and `ops/release/compose.proposed.yml` are unapplied/incomplete configuration inputs. CI policy and source-copy metadata include the current owner branch/release gates; active proposal is Batch10, all older patch bytes preserved.

Frontend `dashboard/help/page.tsx`, Sidebar/Topbar and MerchantOnboarding links provide truthful role-aware help; mobile topbar is compact without a theme change. Tests: `test_release_config.py`, `test_release_readiness.py`, `test_release_restore.py`, frozen identity migration fixture, CI policy regressions and existing browser harnesses. [Report](../development/batch10-report.md), [blockers](../development/release-blockers.json), [manifest](../development/release-manifest.json), [operations](../operations/deployment-runbook.md).

## Batch 9 simulated pilot additions — 2026-11-20

`scripts/pilot/fixtures/v1.json`: five profiles/90 new cases; `runtime.py` and `initialize.py`: new private owned resources/guarded empty migrations; `common.py`: external-only SDK/provider fixtures; `execute.py`: real APIs/PG/Redis/worker journeys and bounded metrics; `server.py`/`http_proxy.py`: actual Uvicorn plus loopback transport; `redis_fault.py`: owned normal-restart stages; `support.py`: append-only metadata triage/health. Reproduction and boundaries: [README](../../scripts/pilot/README.md), [runbook](../development/batch9-operations-runbook.md).

Application changes: `app/agent/language.py`/`retrieval.py` unfamiliar names/colors, `app/api/v1/products.py` reviewed numeric/variant/current-session/expected_stock guards, `app/main.py` static safe catalog validation errors. Frontend: existing knowledge-base page plus `lib/product-draft.ts`; tests `product-draft.test.cjs`, `pilot-browser.cjs`, and existing fixture browser endpoint option. Backend tests `test_pilot.py`/`test_pilot_postgres.py`. No new application migration/model/dependency. Source-copy CI allowlist/helper use the unapplied Batch9 proposal while preserving prior patches. [Acceptance](../development/batch9-acceptance.json), [verification](../development/batch9-verification.json), [scenarios](../development/batch9-scenario-results.json).

## Batch 8 AI additions — 2026-11-20

`app/agent/language.py`, `context.py`, `retrieval.py`, `grounding.py`, `tools_contract.py`, `preferences.py`, `workflows.py` and `telemetry.py` support the existing `rag.py`/native SDK pipeline. `app/services/ai_budget.py` reserves merchant work for async `gemini.py`/`persona_learner.py`; settings/persona/escalation routes fence current sessions and epochs. No new ORM table or migration. Merchant controls remain in dashboard settings, ai-setup and existing product-image review/onboarding; `frontend/src/lib/product-draft.ts` validates reviewed price/stock.

Versioned synthetic expectations: `tests/fixtures/ai_quality/v1.json`. Reusable offline evaluation: `scripts/ai_quality/evaluate.py`, frozen baseline `legacy_v0.py`, safety/metric definitions in its README. Dedicated tests: `test_ai_quality.py`, `test_ai_quality_postgres.py`, `test_ai_model_services.py`; existing transaction/channel/crash suites remain authoritative. Evidence/status: [Batch8 report](../development/batch8-report.md), [verification](../development/batch8-verification.json), [acceptance](../development/batch8-acceptance.json). Read their scope before making quality claims.

## Batch 7 entry points ? 2026-11-19

- `app/integrations/messaging/`: provider contracts/capabilities, raw verification/normalization, bounded async identity/file/text clients. TikTok remains restricted; live sends disabled.
- `app/api/v1/channels.py`, `messaging_webhooks.py`: owner configuration and verified merchant/shared Meta callback routing; existing `inbox.py` adds assignment/read/private media/receipt state.
- `app/services/channels.py`, `channel_secrets.py`, `channel_events.py`, `channel_media.py`: tenant/version policy, encrypted envelopes, durable controls/projections and private media; `provider_dispatch.py` is fixture-only and reuses `outbox.py`.
- `app/services/inbound.py`, `automation.py`, `orders.py`, `app/worker/tasks.py`: existing processing/policy/business pipeline now explicitly channel-qualified. No parallel agent pipeline.
- `app/models/channels.py`, `alembic/versions/20261119_0007_messaging_channels.py`, `app/core/schema.py`: additive head0007 /22 tables and readiness contract.
- `frontend/src/components/ChannelSettings.tsx`, `InboxAttachment.tsx`, `lib/channels.ts`, `app/dashboard/inbox/page.tsx`: actual channel status, owner actions and authorized private attachment UI.
- `tests/test_messaging_contracts.py`, `test_channel_secrets.py`, `test_channels_postgres.py`, `test_channels_migration.py`, `test_channels_redis.py`: fake provider contracts, actual isolated DB/races, real ARQ crash recovery. `frontend/tests/channels.test.cjs` and `browser-smoke.cjs` cover merchant flows.

See [Batch7 report](../development/batch7-report.md) for exact verification scope and remaining provider approvals.

## Final execution delta — 2026-11-16

- `scripts/ci/integration.py`: explicit known PG image selection, retained-state/image identity guards and concurrency/capacity checks; `--test-selection postgres` reuses cached app/client images.
- `scripts/ci/integration_inside.py`: actual version/vector/HNSW/rebuild checks, affected126-case group and strict bounded ARQ health/counter checks; no production worker change.
- `app/config.py`, `app/agent/rag.py`, `tests/test_model_credentials.py`: explicit model-key startup boundary, no default/ambient fallback; no SDK/model call in missing-key tests.
- Current evidence, rejected pin review and required replacement build are in the existing authoritative finalization report; no second progress report created.

## Batch 6 one-shot acceptance package — 2026-11-16

- `scripts/ops/batch6_acceptance.py`: offline27-mandatory-gate evidence validator; partial default exits1, validate-only is not release approval.
- `scripts/ops/adoption_review.py`: isolated allowlisted source-copy proposal review, no workspace patch application or Docker start.
- `docs/development/ci-alpine-adoption.patch`: coordinated musl/glibc/native/test-limit CI proposal; paired with existing Redis/Alpine patches and hashed adoption manifest.
- `ops/tls/nginx.conf.template`, `ops/prometheus.proposed.yml`, `ops/alerts.test.yml`: unapplied host-local ingress/scrape and executable synthetic rule fixtures.
- `tests/test_batch6_acceptance.py`, `test_adoption_proposals.py`, `test_infrastructure_templates.py`: false-completion, source/target and template boundaries. CI context now includes reviewed ops/proposal inputs.
- Final package/current evidence and release/network/credential procedures are linked from [CURRENT_STATE.md](CURRENT_STATE.md). No application/schema/frontend/provider behavior changed.

## Redis reliability entry points — 2026-11-13

- `scripts/ci/redis_policy.py`: reviewed baseline/fixed digests and least-privilege synthetic ACL generation.
- `scripts/ci/redis_replay.py` / `redis_replay_inside.py`: owned fresh raw/MULTI/AOF/ARQ baseline/fixed and security checks; mandatory canonical synthetic CI gate.
- `scripts/ci/integration.py` / `integration_inside.py`: reviewed unchanged Alpine candidate, fresh migrated synthetic infra, explicit full/Redis test selection, worker/restart/backup/restore phases.
- `tests/test_redis_policy.py` / `test_ci_security.py`: principal/default/commands/image identity/core startup regressions.
- [Redis report](../development/batch6-redis-remediation.md), [sanitized resource identities](../development/batch6-redis-resources.json), [unapplied production proposal](../development/redis-production-adoption.patch). Production adoption and legacy recovery remain separately gated.

## Migrated candidate integration - 2026-11-13

- `scripts/ci/integration.py`: cached-image/source/ownership/storage validation, fresh private PG/Redis, existing bootstrap, paired Alpine/client tests, normal shutdown and retained failure gate; atomic private resume state.
- `scripts/ci/integration_inside.py`: guarded migration initialization, complete test groups, actual WorkerSettings/HTTP checks, synthetic service checkout, full catalog/aggregate/negative restored-tenant verification. CHECK comparisons reparse through PostgreSQL in temporary rolled-back tables.
- `scripts/ci/dependency_integrity.py`: installed active requirement/version/marker verification without adding pip to runtime.
- `scripts/ci/runtime_probe.py`: scalar plus transactional zset restart gate, exposing B6-REDIS-REPLAY instead of trusting PING/SET only.
- `Dockerfile.ci`, `synthetic.py`: required public Node/Docker/alert test inputs; no private configuration. Production Dockerfiles/pins unchanged in this session.
- `tests/test_integration_evaluation.py`, `test_dependency_integrity.py`: negative scope/budget/image/archive/resume/dependency checks; existing CI/backup module fixtures updated without relaxing assertions.
- [Integration/adoption report](../development/batch6-integration-adoption.md) and [resource inventory](../development/batch6-integration-resources.json): exact checks/IDs and unresolved Redis/production gates.

## Batch6 finalization tooling - 2026-11-13

- `scripts/ci/candidate_build.py`, `candidate_scan.py`: unique owned candidate builds, incremental30GiB storage forecasts/live build buffer, exact-ID full vulnerability/secret scans and retained evidence.
- `scripts/ci/candidates/`: evaluated Bookworm/Trixie/Alpine backend and frozen frontend runtime recipes; not automatic production replacements.
- `scripts/ci/frontend_artifact.py`, `frontend_probe.py`: strict retained-artifact contracts and actual non-root private frontend startup.
- `scripts/ci/infra_only.py`: fresh no-port PG/Redis/native/mock ARQ/tests/empty restore/persistence checks; no migrations or old resources.
- `scripts/ci/native_probe.py`: actual server native/codecs/vector compatibility, bounded strict musl loader/glibc ldd; explicitly unavailable optional GUI.
- `app/ops/backup.py`: explicit DSN/TLS/libpq inheritance, manifest safety and bounded client processes; no original backup approval.
- `tests/test_backup_config.py`, `test_candidate_budget.py`, `test_frontend_artifact.py`, `test_frontend_probe.py`, `test_infra_only.py`, `test_monitoring_policy.py` plus existing CI/native/scan tests cover these boundaries.
- [Final report](../development/batch6-finalization.md), [public findings](../development/batch6-image-findings.json): exact files/images/checks and remaining gates. Clean candidate images do not promote Python production recipes.

## Overnight runtime/scan policy hardening - 2026-11-13

- `scripts/ci/runtime_policy.py`: private saved-state validation, current role/ID/mount verification, stale bookkeeping rejection shared by runtime and scan entry points.
- `scripts/ci/runtime.py`:30GiB full-build/12GiB non-stop budgets, refreshed/rechecked shutdown ownership; stop remains available.
- `scripts/ci/image_scan.py`: bounded checksum-verified archive reuse, unique private evidence, export capacity budget, report inventory validation and unchanged severity/secret gate.
- `scripts/ci/native_probe.py`: explicit Linux/native/codec pre-adoption checks; not production startup or a verified candidate-runtime result.
- `tests/test_runtime_policy.py`, `test_image_scan_safety.py`, `test_native_probe.py`, existing readiness/CI tests: offline negative/retention/identity regressions.
- Frontend .nvmrc/package/root lock, Dockerfile.frontend and pins.json: verified24.22.3 source targets; runtime verification pending. Report: [overnight-progress.md](../development/overnight-progress.md).

## Batch 7B runtime and image verification - 2026-11-11

- `scripts/ci/runtime.py`, `runtime_probe.py`: private fresh full-stack startup/API/recovery/shutdown rehearsal; `scripts/compose_rehearsal.sh` is the shared hosted entry.
- `scripts/ci/image_scan.py`, `pins.json`: verified scanner/downloads, exact local image archives, private raw evidence, required HIGH/CRITICAL/secret failure.
- `app/core/runtime_config.py`: API/worker non-test fixture-control rejection; `app/ops/bootstrap_test.py`: explicit synthetic/empty-target bootstrap.
- `tests/test_runtime_guards.py`, `test_ci_security.py`: runtime/test/bootstrap and CI/image/port policy regressions.
- [BATCH_7B_REPORT.md](BATCH_7B_REPORT.md), [BATCH_7B_REVIEW_MANIFEST.md](BATCH_7B_REVIEW_MANIFEST.md), [BATCH_7B_IMAGE_FINDINGS.json](BATCH_7B_IMAGE_FINDINGS.json): exact local results, proposed Git inputs and public package findings; no hosted result/deployment.

## Batch 7A locking and CI entry points - 2026-11-11

- pyproject.toml/uv.lock -> three requirements*.txt hashed exports; scripts/ci/locks.py verifies freshness and npm SRI/root contracts; scripts/ci/audit.py audits every platform's locked distributions. Use patched uv0.13.4/Python3.12, keep SQLAlchemy2.0.
- scripts/ci/synthetic.py -> curated source build/Dockerfile.backend/Dockerfile.ci -> NEW private PG16/Redis resources -> scripts/ci/inside.py empty bootstrap/fixtures/full tests; sitecustomize.py denies external Python network. No legacy/env/queue reuse.
- .github/workflows/ci.yml -> Node24/full-SHA Actions, contents-read, guarded backend, Windows/Linux frontend, policy/audit and private Compose rehearsal. scripts/ci/workflow_policy.py/actionlint.py/compose_policy.py enforce the supported scope; compose.ci.yml adds internal/restart=no behavior.
- scripts/ci/frontend.mjs/node-network.cjs -> pinned/sanitized frontend type/lint/unit/build and standalone fixture browser. frontend/tests/browser-interception* handles only proven request/document disposal; browser-smoke.cjs waits for document readiness.
- Read BATCH_7A_REPORT.md for exact files/local results versus unverified hosted/full-Compose evidence. No product API/model/migration change.

## Batch 6 entry points - 2026-11-10

- app/core/browser_session.py, core/auth.py, api/v1/auth.py, frontend/src/lib/api.ts and context/AuthContext.tsx: HttpOnly browser sessions, CSRF, legacy exchange, authoritative revocation, opaque view/cross-tab/stale-response guards. Login/register use browser-login.
- app/api/v1/operations.py, core/observability.py, core/logging.json, ops/probe.py: live/ready probes, safe structured logs and independent-secret aggregate metrics. app/worker/worker.py and core/redis.py: readiness/heartbeat and async shutdown.
- app/ops/backup.py: exclusive logical backup and guarded retained disposable restoration. app/ops/bootstrap_test.py and scripts/prepare_infra_test.py: explicitly test-only provisioning. scripts/compose_rehearsal.sh and .github/workflows/ci.yml: fresh/restart/graceful-stop/persistence checks, strict Python and npm audit gates.
- Dockerfile, Dockerfile.backend, Dockerfile.frontend, docker-compose.yml and ops/redis.conf: private network/media, ACL/AOF, non-root/read-only services, secret files and build-time public API URL. ops/alerts.yml: unprovisioned monitoring rule template.
- tests/test_browser_sessions*.py, test_operations*.py, test_backup_rehearsal.py, test_worker_crash_redis.py and helpers/crash_worker.py; frontend/tests/product-image.test.cjs and browser-smoke.cjs: added security/recovery regressions.
- OPERATIONS_RUNBOOK.md, PROVIDER_READINESS.md and BATCH_6_REPORT.md: exact verified versus unverified scope; BATCH_6_*_AUDIT*.json: retained dependency findings/final evidence.

## Batch 5 entry points (2026-11-10)

- app/services/merchant_reporting.py: exact receipt projection, Cambodia daily totals, AI-turn provenance, paginated ledger and honest BI.
- app/api/v1/analytics.py, customers.py, consultant.py: owner/staff reporting contracts; seller.py: persisted provider-disabled integration status and locked saves; products.py: missing costs stay unknown.
- frontend/src/lib/merchant-query.ts, merchant-report.ts: session-qualified abortable reads, receipt contracts/labels, safe CSV export. components/MerchantState.tsx, IntegrationSettings.tsx, MerchantOnboarding.tsx: truthful states, saved identifiers and shared actual-persistence setup.
- Dashboard/analytics/customers/payments/settings/integrations/onboarding/consultant pages and Sidebar/Topbar/MobileBottomNav: recorded merchant information without fabricated operational data or capability claims. Existing private-image/order/reply helpers remain.
- frontend/eslint.config.mjs, package*.json, .nvmrc, tsconfig.json, Dockerfile.frontend and .github/workflows/ci.yml: supported framework/runtime/tooling, official flat config, explicit separate gates/full audit. Legacy .eslintrc.json is removed.
- tests/test_merchant_reporting_postgres.py, test_merchant_consultant.py; frontend/tests/merchant-report.test.cjs, lint-policy.test.cjs and browser-smoke.cjs: negative evidence/tenant/auth, unknown costs, failed analysis, real exports and browser states.

Exact manifest and checks: [BATCH_5_REPORT.md](BATCH_5_REPORT.md). Full original/final npm audits and [BATCH_5_DEPENDENCIES.md](BATCH_5_DEPENDENCIES.md) preserve security evidence. Migration head 0006 / 18 tables is unchanged.

## Batch 4 C/D entry points (2026-11-10)

- models/fulfillment.py: Shipment, FulfillmentAction, CODCollection; models/order.py: independent order_state; models/__init__.py registers all 18 tables.
- services/fulfillment.py: scoped manual transitions, UUID commands, immutable receipts, COD attribution/credit, order views and settled-order predicate. core/tenancy.py: lock_operating_shop. services/orders.py: shipment-aware safe cancellation.
- api/v1/orders.py: bounded views, fulfillment and disabled legacy waybill endpoints. api/v1/analytics.py: evidence-based financial reporting. integrations/logistics.py: production carrier disabled.
- alembic/versions/20261109_0006_fulfillment.py: frozen additive DDL; preserved 0005 predecessor.
- frontend/src/components/OrderFulfillment.tsx, frontend/src/lib/fulfillment.ts and frontend/src/app/dashboard/orders/page.tsx: explicit manual workflow, retained request IDs and distinct states. frontend/src/app/dashboard/payments/page.tsx: real receipt facts without fabricated empty/error records.
- frontend/src/lib/types.ts, frontend/src/lib/errors.ts and frontend/src/components/ui/design-system.tsx: source type/lint repair. frontend package.json/package-lock.json/.nvmrc/next.config.mjs, Dockerfile.frontend and CI: reproducible install/build, restored gates and honest failing security audit.
- tests/test_fulfillment.py, test_fulfillment_postgres.py, schema/auth migration tests; frontend/tests/fulfillment.test.cjs and browser-smoke.cjs: unit/PostgreSQL/browser evidence.

Prefixes above are relative to app/ except explicit frontend/alembic/tests paths. [BATCH_4_REPORT.md](BATCH_4_REPORT.md) has the exact changed-file manifest and next-batch blockers.


## Batch 4 Sub-batch B entry points (2026-11-09)

- app/services/inbound.py: bounded normalized ingestion, immutable turns, per-buyer PostgreSQL lane lock, run/lease fencing, quota/checkpoint/review recovery.
- app/models/messaging.py: InboundEvent, InboundTurn, OutboundMessage and DeliveryAttempt; registered in models/__init__.py. app/models/chat.py adds supporting composite unique bindings.
- app/services/outbox.py: transactional enqueue, current authorization, ordered fenced dispatch, max-five verified-rejection retries/backoff/jitter and expired-send review. app/services/delivery.py: normalized result validation and unconditional production DisabledAdapter. app/integrations/tiktok_client.py: direct sends forbidden.
- app/api/v1/tiktok_webhook.py: HMAC + durable event commit + post-response Redis notification; app/services/media.py caps webhook bytes. app/core/debouncer.py contains legacy advisory atomic Lua buffering only.
- app/worker/tasks.py and worker.py: durable lane/outbox jobs, five-second/startup bounded tenant recovery scan, quarantined old raw jobs; social follow-ups stay disabled.
- app/services/automation.py: policy plus turn/run fences, atomic draft/outbox/turn finish; app/agent/rag.py: memory excludes unaccepted output, existing deterministic tool checks retained.
- app/api/v1/inbox.py: UUID manual reply command, current session/staff checks, per-message failures/turn statuses and owner review without resend. frontend/src/lib/manual-reply.ts + inbox/page.tsx: per-session duplicate/lost-ack handling and truthful delivery labels.
- alembic/versions/20261109_0005_durable_messaging.py: frozen additive four-table DDL, composite chat keys, recovery indexes. Head 0005 / 15 tables.
- tests/test_durable_messaging.py, test_schema_reconciliation.py, test_automation_postgres.py, test_webhook.py, test_login_limit_redis.py, frontend/tests/manual-reply.test.cjs and product-image.test.cjs: durability/migration/policy/UI checks.

The exact changed-file manifest and unverified provider/deployment boundaries are in [BATCH_4_REPORT.md](BATCH_4_REPORT.md). Continue C/A13, then D; all earlier security controls remain.

## Batch 4 Sub-batch A change map (2026-11-09)

- alembic/env.py: complete metadata registration, native async connection lifecycle, injected connection tests, retained-history autogenerate exclusions and explicit online-inspection requirement.
- alembic/versions/20261109_0003_auth_identity_policy.py: minimal additive initial-schema prerequisite and duplicate-owner/CRM preflight. Revision graph unchanged.
- alembic/versions/20261109_0004_reconcile_schema.py: frozen 11-table schema, lossless legacy reconciliation/guards, explicit identity and tenant constraints, expected lookup/vector indexes.
- app/models/{user,customer,order,payment_transaction,shop,product,chat,seller}.py: explicit UUID CRM association, supporting/composite tenant constraints, indexes, stock/activity nullability and named deferred cyclic FK.
- app/services/{orders,payments}.py: exact CRM link validation/population within existing transactions. app/api/v1/customers.py: unknown legacy activity is reported truthfully.
- tests/test_schema_reconciliation.py: complete real chain, original/current incremental upgrades, transactional failure preservation, PostgreSQL tenant constraints and commerce workflows on migrated schema. Existing payment fixtures support retained-schema validation.

See [BATCH_4_REPORT.md](BATCH_4_REPORT.md) for the exact file list and resume Sub-batch B next.

## Batch 3 change map (2026-11-09)

See [BATCH_3_REPORT.md](BATCH_3_REPORT.md) for the exact per-file manifest. Current entry points:

- app/core/auth.py, tenancy.py, login_limit.py, bootstrap.py: authoritative authorization, membership, revocation, shared abuse protection and explicit administrator bootstrap.
- app/api/v1/auth.py, admin.py, settings.py, inbox.py: login/profile/invite/logout; seller/shop suspension; versioned pause/trust settings; tenant/channel history, takeover and manual replies.
- app/services/automation.py: PolicyTicket, authoritative policy, pre-tool checks, takeover, unapproved bargaining and locked outbound finish. Existing orders.py/payments.py preserve deterministic transactions and add channel/shop-status checks.
- app/worker/tasks.py: strict signed TikTok page routing, tenant-qualified ingestion, pre-STT policy/quota, exact FAQ/draft/validated sales pipeline; historical follow-up functions disabled. social_comments.py: disabled pending authenticated contracts.
- alembic/versions/20261109_0003_auth_identity_policy.py: narrow auth/shop/policy/identity migration; full historical schema alignment remains open.
- frontend/src/components/ProductImage.tsx + lib/product-image.ts: safe private image fetch and blob lifecycle. AuthContext + lib/api.ts: authoritative profile/session/logout and origin-restricted JWT headers. Existing navigation, inbox, upload and preview views consume these boundaries.
- tests/test_auth_security.py, test_auth_identity_migration.py, test_automation_postgres.py, test_tenant_identity_postgres.py, test_login_limit_redis.py; frontend/tests/product-image.test.cjs: security, concurrency, migration and image/session regressions.

## Batch 2 file additions and boundaries

New runtime files:
- app/core/tenancy.py: fresh account/current owner/staff membership and one-shop resolution.
- app/services/media.py: validated pixels-only image codec, private tenant paths, bounded upload ASGI middleware, approved-host DNS-pinned HTTPS fetcher shared by image/STT.
- app/services/orders.py: Checkout schema, exact variant/price/fee validation, atomic create_order, locked change_order_status and once-only reservation release.
- alembic/versions/20261109_0002_order_actions.py: nullable action/fingerprint fields, stock_released and unique shop/action key; no complete v2 repair.

New regression files: tests/test_orders.py, tests/test_orders_postgres.py, tests/test_security_media.py, tests/test_checkout_agent.py. tests/test_khqr.py adds tenant/UTF-8 byte-length/CRC coverage. Existing payment suites remain intact; CI's existing disposable PostgreSQL service automatically covers the new integration cases.

Affected callers: seller.py persona operations, products.py upload/private reads, orders.py membership/status/fulfillment locking, rag.py delegate/safe media, worker/tasks.py server action derivation, voice_service.py shared fetcher, khqr_generator.py explicit tenant fields, config.py storage/host settings, main.py body limit and removal of public static mount. .gitignore excludes var/media. No frontend source was changed.

One shop per owner remains the confirmed policy; runtime ownership ambiguity fails closed. Database uniqueness enforcement still needs existing-data reconciliation. See CURRENT_STATE for the full exact file inventory and verification.

Source baseline `ab7facd`; updated 2026-11-09 after Phase 1 batch 2. Paths are relative to repository root. Ignore `.venv`, `node_modules`, `.next`, Python/tool caches, binary/logo assets and generated uploads when exploring source. `.agents/skills/` is tooling, not the commerce runtime.

## Structure and entry points

```text
TokoAI/
  AGENTS.md, DESIGN.md                 contribution and visual constraints
  app/main.py, app/config.py           ASGI app/router registration; Pydantic settings
  app/core/                           auth, DB, Redis/ARQ, debounce, security, limiter
  app/api/v1/                         15 router modules
  app/models/                         Base plus 11 ORM entities
  app/agent/                          sales RAG, prompts, deterministic helper tools
  app/services/                       GenAI helpers, persona extraction, voice STT
  app/integrations/                   TikTok sender; courier adapters
  app/worker/                         ARQ settings, processing and reminder tasks
  frontend/src/app/                   marketing/auth/setup/dashboard route tree
  frontend/src/components/            navigation and two UI primitive sets
  frontend/src/context/, lib/         session/toasts and Axios client
  tests/                             historical tests, payment regressions, opt-in PostgreSQL concurrency tests
  alembic/                           environment and one outdated initial revision
  scripts/, root *.py                DB/setup/seed and separate live simulation utilities
  docs/                              historical plans/tutorials; project-context is current baseline
  .agents/rules/                     historical subsystem descriptions, partly stale
  .github/workflows/ci.yml            backend tests and frontend build
  Dockerfile*, docker-compose.yml     container runtime/build configuration
```

- Web server: `uvicorn app.main:app`; `/health` checks the process only.
- Worker: `arq app.worker.worker.WorkerSettings`; task and cron definitions in worker files.
- Web UI: `frontend/src/app/layout.tsx` -> AuthProvider -> ToastProvider; dashboard shell in `dashboard/layout.tsx`.
- Migration metadata: `app/models/__init__.py` imports all entities; `alembic/env.py` connects metadata/config.

## Backend file/function responsibilities

| Files | Core entry points / purpose |
|---|---|
| `core/auth.py` | password hash/verify, access token, token verification, seller/owner/agent/admin guards |
| `core/db.py` | engine, AsyncSessionLocal, get_db; no async_session_maker export |
| `core/redis.py` | redis_pool and get_arq_pool |
| `core/debouncer.py` | push_and_debounce; 2.5s Redis burst batching |
| `core/security.py` | verify_tiktok_hmac helper with dev bypass; **not used by active webhook** |
| `core/rate_limit.py` | process-memory SlowAPI limiter |
| `api/v1/auth.py` | register, login, get_me, invite_staff |
| `api/v1/seller.py` | shop/integration upserts, ingest_chat_history, persona/voice/escalation GET/PUT |
| `api/v1/tiktok_webhook.py` | active HMAC verification and enqueue |
| `api/v1/webhooks_bakong.py` | disabled callback, 503 without parsing or database effects |
| `api/v1/payments.py` | owner manual-payment-confirmation endpoint |
| `api/v1/social_comments.py` | keyword lead capture -> CRM/conversation -> DM attempt |
| `api/v1/products.py` | owner-checked validated private extract_vision/product_image plus catalog CRUD |
| `api/v1/orders.py` | member-scoped list_orders, service-backed update_order_status, serialized payment-gated waybill flow |
| `api/v1/inbox.py` | get_conversations/history, toggle_takeover, send_manual_reply |
| `api/v1/settings.py` | settings read/write and write-capable simulate_reply |
| `api/v1/faqs.py` | FAQ list/create/delete |
| `api/v1/customers.py` | detect_carrier and searchable UI-shaped CRM results |
| `api/v1/analytics.py` | get_analytics; get_business_intelligence velocity/P&L/drop-off |
| `api/v1/consultant.py` | chat_consultant and separate merchant tool implementations |
| `api/v1/admin.py` | seller overview and activity toggle aliases |
| `agent/rag.py` | safe media loading, retrieval, tool orchestration; checkout delegates to transactional service using trusted action_id |
| `agent/prompts.py` | TONE_INSTRUCTIONS, get_system_prompt, SYSTEM_PROMPT |
| `agent/tools/khqr_generator.py` | generate_khqr_payload, generate_khqr_image_base64; global merchant settings |
| `agent/tools/address_parser.py` | regex phone extraction and alias-based delivery fee/zone |
| `agent/tools/inventory_check.py` | check_inventory; scope optional, not active Gemini tool |
| `services/gemini.py` | sync embed_text/embed_query/extract_vision_data; older generate_chat_reply |
| `services/persona_learner.py` | extract_seller_persona_from_transcripts and save_learned_persona |
| `services/voice_service.py` | transcribe_khmer_voice_note; no TTS/cloning output |
| `services/payments.py` | ManualPaymentConfirmation, confirm_manual_payment, require_settled_payment; current authorization, exact identity/amount matching and atomic idempotency |
| `integrations/tiktok_client.py` | send_message; text-only HTTPX sender, hidden failures |
| `integrations/logistics.py` | hub resolver; J&T/VET adapter with fake-success fallback |
| `worker/tasks.py` | process_tiktok_message, abandoned_cart_followup, abandoned_bargain_followup |
| `worker/worker.py` | WorkerSettings functions and hourly/half-hour cron registrations |

Every backend path in this table is under `app/`. Models are `base.py`, `seller.py`, `shop.py`, `product.py`, `user.py`, `customer.py`, `order.py`, `chat.py` (Conversation and Message), `faq.py`, `seller_persona.py`, `payment_transaction.py`, and registry `__init__.py`.

## Frontend location map

Full route/status descriptions are in FEATURES_AND_STATUS. All pages below live under `frontend/src/app/`:

```text
page.tsx                            marketing and local demo interactions
login/page.tsx                      login through AuthContext
register/page.tsx                   register/login then onboarding
onboarding/page.tsx                 first setup wizard
dashboard/layout.tsx                desktop/mobile shell and session check
dashboard/error.tsx                 recoverable dashboard error boundary
dashboard/page.tsx                  command cockpit
dashboard/inbox/page.tsx            polling chat, takeover/manual reply, media UI
dashboard/knowledge-base/page.tsx   products, vision drafts, variants and FAQs
dashboard/orders/page.tsx           orders, dispatch, card/table/print
dashboard/customers/page.tsx        CRM search and demo fallback
dashboard/payments/page.tsx         order-derived settlements/demo fallback
dashboard/analytics/page.tsx        summary API plus static Recharts data
dashboard/consultant/page.tsx       BI tables and advisor conversation
dashboard/ai-setup/page.tsx         agent simulator
dashboard/integrations/page.tsx     page/Bakong ID configuration
dashboard/settings/page.tsx         bot safeguards, quota and staff invitation
dashboard/admin/page.tsx            tenant listing/activity control
dashboard/onboarding/page.tsx       second setup wizard and timed demo
```

Navigation: `components/Sidebar.tsx`, `Topbar.tsx`, `MobileBottomNav.tsx`. Active primitives: `components/ui/design-system.tsx` (Button, Input, Textarea, Card, Badge, Modal, Divider, SectionLabel). Separate `button.tsx`, `input.tsx`, `card.tsx`, `table.tsx`, `label.tsx` use Base UI/cn patterns and should not be assumed interchangeable. Contexts are `AuthContext.tsx` and `ToastContext.tsx`; `lib/api.ts` configures Axios/JWT/401 behavior.

Visual configuration: `app/globals.css`, `tailwind.config.ts`, `postcss.config.mjs`, root DESIGN. Build/types/lint: `next.config.mjs`, `tsconfig.json`, `.eslintrc.json`; dependencies/lock in frontend package files. `components.json` describes scaffold configuration; no test runner is declared for frontend.

## Tests, operational files, and historical context

| Files | Responsibility / caution |
|---|---|
| `tests/conftest.py` | asyncio backend fixture |
| `tests/test_webhook.py` | two signature/enqueue tests; disables limiter globally in test process |
| `tests/test_rag.py` | mocked product retrieval test |
| `tests/test_khqr.py` | one CRC/amount smoke test |
| `tests/test_variants_and_stock.py` | three local-object simulations; do not call actual checkout/cancellation |
| `tests/test_payments.py` | actual payment service/API/agent/signing regressions with isolated fake transactions |
| `tests/test_payments_postgres.py` | real row-lock/reference-uniqueness tests on explicitly named disposable PostgreSQL/pgvector DB; random per-test schemas |
| `pytest.ini` | pytest path/async mode |
| `alembic.ini`, `alembic/env.py`, `script.py.mako`, `README` | migration environment/scaffold |
| `alembic/versions/20261022_0001_initial_schema.py` | only revision; schema drift documented in audit |
| `recreate_db.py` | destructive public schema reset and fixed-admin seed; never routine validation |
| `local_fix_db.py` | DB writes at import, ad hoc index/admin setup |
| `seed_mock_data.py` | v2 demo catalog/shop/CRM/persona/order setup; may call embeddings and write data |
| `seed_rich_demo_data.py` | all-seller richer UI data seeding |
| `seed_shop.py` | raw SQL linking sample shop to admin |
| `scripts/init_db.py` | extension/create_all setup, not upgrade |
| `scripts/create_admin.py` | stale session import; not a reliable admin provisioner |
| `scripts/seed_vector_store.py` | legacy audio seeding with obsolete Product fields |
| `simulate_tiktok_chat.py` | signed localhost webhook POST; enqueues real work |
| `test_ai_live.py`, `evaluate_chatbot.py` | standalone mock catalog/tool flows making real GenAI calls; not production integration tests |
| `requirements.txt` | mostly unpinned Python distributions, both Google SDK packages |
| `docker-compose.yml`, `Dockerfile.backend`, `Dockerfile.frontend` | active five-service topology and images |
| `Dockerfile` | legacy Python 3.11 image; Compose does not use it |
| `Makefile` | service/test/format/migration shortcuts; some mutate state |
| `.env.example` | names/template only; missing several direct-environment options |
| `.gitignore`, `.dockerignore`, frontend ignore | generated/dependency/env exclusions |
| `.github/workflows/ci.yml` | pytest with disposable pgvector/Postgres 16 service for payment concurrency; frontend build remains permissive |
| `README.md`, `frontend/README.md`, `TASK_LIST.md` | historical/template docs with outdated claims |
| `docs/saas_architecture_plan.md`, `system_management_upgrade.md` | older tenant/RBAC/rollout plans |
| `docs/why_no_langchain_and_langgraph.md` | native pipeline rationale; guarantees require independent verification |
| `docs/api_testing_tutorial.md` | stale endpoint names/development bypass instructions |
| `docs/competitor_analysis_tobsar.md` | product strategy/competitor claims, externally unverified |
| `.agents/rules/01-architecture.md` through `04-project-state-and-roadmap.md` | historical subsystem/rule guides, not current completion evidence |
| `.impeccable/critique/` | prior visual critique artifact, not a current rendered audit |
| `docs/project-context/` | current persistent project memory and audit baseline |

Logos/icons, `.gitkeep`, LICENSE and desktop metadata have no executable application role. `.env` and excluded customer/competitor binaries are not documentation sources for secret/customer values. No data CSV, agent memory.py, schemas directory, or models/conversation.py described in the older README exists in current tracked source.

## Where to make common changes

| Requested change | Trace first |
|---|---|
| Buyer reply/language | prompts -> run_agent context/tools -> worker memory/delivery -> inbox rendering |
| Retrieval/catalog | Product -> products API + gemini embedding -> rag retrieval -> Knowledge Base |
| Order/payment behavior | rag order tool + Order/User/Customer/PaymentTransaction -> centralized payments service/manual API (bank callback disabled, receipt evidence only) -> fulfillment gate -> frontend/payment UI -> migrations |
| Tenant/auth/staff | core/auth -> auth/seller routes -> every data filter -> AuthContext/sidebar -> models/migrations |
| Handoff/automation | Conversation/Seller/Shop policy -> worker/STT -> agent tools -> inbox/settings/topbar |
| Voice/persona | voice_service/persona_learner -> seller routes/model -> prompts/worker -> media inbox |
| Courier dispatch | orders route -> logistics adapter -> Orders UI -> provider config and state transitions |
| Analytics/advisor | analytics and consultant implementations -> order/payment truth -> consultant/analytics/cockpit screens |
| Deployment/schema | Compose/Dockerfiles -> validated settings -> alembic revision -> API build URL/storage/network/readiness |

Consult the audit before copying any current implementation pattern into new code.

Batch 2 storage note: .dockerignore excludes both var/media and legacy app/static/uploads so private images are not embedded in build contexts. Custom UPLOAD_ROOT locations must also stay outside build contexts or be explicitly excluded. The fetcher explicitly rejects multicast/NAT64 ranges as well as non-public addresses; tests cover these despite is_global classifications.
