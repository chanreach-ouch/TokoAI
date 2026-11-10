# Phase 1 batch 3 implementation report

Date: 2026-11-09 (Asia/Bangkok). Baseline: `ab7facd5135c25703e65a23340104a99bf6fbcd3` plus the preserved uncommitted audit, batch 1 and batch 2 work. This report lists changes made in batch 3 only. No commit, production deployment, dependency installation, application database migration or live provider operation was performed.

## Completed fixes and scope

- **A05:** current database account status, role, administrator flag and staff membership authorize requests. Stale JWT claims cannot grant owner/admin/tenant access. HS256 requires identity/expiration, startup validates the configured signing key, session versions implement all-account logout and suspension revocation, and seven-day expiration is retained for compatibility. Older signed unversioned tokens mean version 0 and still obey current DB permissions and expiration. Authentication reads use a separate session so they cannot break existing transactional service boundaries. Redis Lua limits register/login to 60 requests per IP and 10 per normalized account per five minutes, with Retry-After and a two-second fail-closed outage deadline. bcrypt runs outside the event loop, bounds input and handles malformed hashes. The login demo/default bootstrap password, DB password fallback, unused HMAC bypass and global TikTok sender token fallback are removed. Bootstrap credentials must be supplied explicitly; known old seed passwords cannot log in. No automatic password changes were made to existing users.
- **A08:** inbox CRM and conversation queries, worker ingestion, RAG history/CRM, checkout User associations and settlement CRM updates use shop/channel/buyer identity. Database composite uniqueness replaces global buyer identity. A unique owner constraint preserves one shop per owner. Real negative tests reuse a buyer ID across independent shops and TikTok/Messenger and verify contact, history, LTV, membership and media isolation. No unsupported channel is routed into the TikTok sender. Unverified social-comment ingress and unsafe historical follow-up jobs are disabled.
- **A09:** merchant AI pause is separate from account suspension; independent shop suspension is enforced. CAUTIOUS generates text drafts with no tools/send; BALANCED submits only exact, unique, current stored FAQ answers and drafts other inputs with no tools; AUTOPILOT may use existing validated sales tools. Quota is reserved before STT. Policy tickets capture identity, mode and owner/conversation epochs; checks run before generation, tool execution and outbound send, and inside checkout/negotiation transactions. Pause/resume, mode round trips, takeover, suspension and membership changes cannot authorize a stale turn. Shared owner/shop/conversation locks order actual send submission against human takeover. After takeover commits, no older turn can start another tool action/send. Already submitted provider/model requests cannot be recalled; their later results are discarded. Negotiated prices remain unapproved and block checkout without a merchant quote. No mode can settle funds, skip stock/tenant validation or book shipping automatically. Persisted drafts are reviewed/edited/sent through the manual human reply path, which activates takeover; no business-action approval ledger is implied.
- **Private image follow-up to A04:** product images remain private Bearer-authorized, tenant scoped and no-store. ProductImage fetches through Axios and displays temporary blobs with cancellation/revocation on source or session changes. Catalog, draft preview, dashboard thumbnail and onboarding use it. URLs never carry JWTs or storage paths; legacy static uploads remain inaccessible. Missing/expired media produces an accessible placeholder. Axios refuses foreign-origin credential forwarding, /auth/me supplies current UI roles, staff navigation matches permissions, registration updates AuthContext, and logout clears private previews immediately while requesting all-session revocation. A failed server logout is identified as local-only sign-out.

Existing payment callback/receipt protections, manual settlement ledger, exact SKU/variant/quantity validation, action idempotency, concurrent stock reservation and once-only cancellation restoration remain intact. No unrelated frontend redesign or validation suppression was introduced.

## Validation results

| Check | Result |
|---|---|
| Full backend pytest | **198 passed, 1 skipped**, 44 deprecation warnings, 52.14 seconds |
| Included real PostgreSQL/pgvector tests | **55 passed**: payment safety, concurrent checkout/cancellation/settlement, auth/staff login/logout/suspension, channel/tenant CRM/media, policy/takeover/send races, model tool restrictions and narrow data-preserving migrations |
| Real Redis concurrency/Lua test | **Skipped locally**: no available Redis server/Docker daemon. Opt-in test refuses anything except disposable localhost DB 15 and deletes only its own UUID-derived keys. CI provisions Redis 7 and enables it; remote CI was not run |
| Python syntax | **85 Python files parse** across app/tests/scripts/Alembic/root utilities |
| Installed Python dependencies | `python -m pip check`: **No broken requirements found** |
| Alembic head | Single head **20261109_0003**; no application upgrade executed |
| Ruff | **Blocked**: `No module named ruff`; no dependency installation performed |
| Frontend image/Axios/React SSR tests | **6 passed**, `node --test tests/product-image.test.cjs`; verifies URL restrictions, actual Bearer interceptor, blob cleanup/cancellation, expiry redirect, foreign-origin rejection and no private URLs/JWT in SSR HTML |
| TypeScript | **Fails on pre-existing errors** listed below; no additional diagnostic introduced by this batch |
| Frontend lint | **Blocked by installed dependency state**: missing TypeScript ESLint plugin |
| Frontend production build | **Blocked by installed Windows SWC binary**; no browser build/interactive E2E claim |
| Impeccable scoped UI detector | Two pre-existing `border-b-2` style warnings in knowledge-base/page.tsx:245 and :257; unrelated styling preserved |
| Git whitespace check | Passes; Git reports only normal LF/CRLF conversion notices |

The PostgreSQL server was the existing dedicated loopback test cluster at port 55439, database `tokoai_payment_test`, PostgreSQL 17.7 with pgvector. Each case used only fresh UUID-generated schemas; fixtures removed those schemas. No existing application/merchant database or live model, bank, messaging or courier was contacted. The test server is stopped at handoff. CI is configured for PostgreSQL 16/pgvector and Redis 7; no remote CI result is claimed.

Frontend errors were rechecked separately with `node node_modules/typescript/bin/tsc --noEmit --incremental false`, `npm.cmd run lint`, and `npm.cmd run build`:

- `src/app/dashboard/orders/page.tsx(284,12): TS2552 Cannot find name 'Input'. Did you mean 'oninput'?`
- `TS7016 Could not find a declaration file for module 'lucide-react'` across existing pages/components (including unchanged imports in touched views).
- `src/app/dashboard/analytics/page.tsx(4,98): TS2307 Cannot find module 'recharts' or its corresponding type declarations.`
- `src/components/ui/button.tsx(1,43): TS2307 Cannot find module '@base-ui/react/button' or its corresponding type declarations.`
- `src/components/ui/input.tsx(2,41): TS2307 Cannot find module '@base-ui/react/input' or its corresponding type declarations.`
- Lint: `Cannot find module '@typescript-eslint/eslint-plugin'`, required by installed `eslint-config-next/index.js`.
- Build: installed `@next/swc-win32-x64-msvc/next-swc.win32-x64-msvc.node is not a valid Win32 application`; Next then reports `Failed to load SWC binary for win32/x64` and `Jest worker encountered 1 child process exceptions, exceeding retry limit`.

These failures were present before this batch. No missing imports, dependency versions, unrelated components or build suppression settings were changed to hide them. Full browser/E2E verification remains blocked by this toolchain and unavailable browser-test dependencies. The passing Node integration/SSR checks are not a replacement for browser validation.

## Migration and deployment requirements

1. **Resolve A07 and inspect staging schema first.** The historical initial migration still does not provision the full current ORM. Revision 0003 requires the corresponding existing tables/columns and does not repair that entire gap. It was tested as a narrow upgrade, including old User uniqueness implemented as either an index or a constraint.
2. Review existing duplicate owners and customer identities before uniqueness enforcement. Duplicates abort the migration transaction; do not delete/merge business histories to make it pass. The revision adds Seller revocation/automation fields, Shop.is_active, Conversation shop/channel/epoch, Message draft/delivery fields, User channel, composite identities and unique shop owner. Downgrade intentionally refuses to discard security/history fields.
3. Existing Conversation shop/channel and User channel remain NULL until provider evidence supports explicit attribution. Unknown conversations cannot enter inbox/automation; legacy orders with unknown buyer channel cannot settle. Existing customer channel/source errors and prior false payments/CRM values are not silently repaired. Review historical account `is_active=false` values: prior UI pause conflated pause and suspension, so do not reactivate by guessing.
4. Drain/stop old workers and coordinate API/worker/frontend deployment with the reviewed migration. Mixed legacy workers do not enforce the new policy. Take backups and stage the complete chain; no destructive recreation script is a deployment strategy.
5. Set a random JWT signing key of at least 32 bytes and an explicit DATABASE_URL/strong POSTGRES_PASSWORD. Configure healthy shared Redis, HTTPS and trusted proxy IP handling. Rotate any previously used development passwords/keys through an operator-assisted procedure; do not re-enable the old demo account. Bootstrap requires explicit TOKOAI_BOOTSTRAP_EMAIL/PASSWORD (12+ characters, normal strength policy), never printed. Seed targeting uses explicit TOKOAI_SEED_SELLER_EMAIL.
6. Persist private UPLOAD_ROOT for API/worker and use the correctly built NEXT_PUBLIC_API_URL. Keep legacy uploads private and configure MEDIA_ALLOWED_HOSTS only after reviewing actual CDN endpoints. Do not add JWT URL parameters or expose the upload tree.
7. Validate frontend dependencies and the production build in a supported toolchain, then run real authenticated browser smoke/E2E checks. Exercise the real Redis test and staging/provider sandbox contracts before production use. No real provider credentials were used here.

## Remaining risks and next batch

Production release is still blocked. A07 full schema/provisioning/data reconciliation should be next, followed by **A10 durable inbound/outbound processing**: outbox/delivery ledger, retry/recovery, provider response contracts, correctly scoped follow-ups and crash-safe deduplication. A13 real courier acceptance/fake-success removal and COD lifecycle also remain. Do not re-enable social comments or follow-ups before verified channel attribution and delivery controls exist.

Session access tokens still live in browser localStorage and last seven days; XSS-hardening/HttpOnly cookie or short-lived refresh-session design, MFA, account verification, reset/recovery and per-device session management remain future work. All-session logout/suspension revocation is implemented, but remote revocation cannot be guaranteed when the backend is unreachable; UI local-only sign-out identifies that case. Already submitted external requests cannot be recalled, and `submitted` records transport submission rather than verified delivery. No exactly-once outbound guarantee, approved discounted quote, complete financial/business-action approval workflow, refund workflow, secret encryption, audit/retention/operational monitoring or live provider acceptance is claimed. Merchant manual catalog/persona/consultant generation is a separately authenticated workflow; buyer trust modes do not authorize financial actions.

The frontend's unrelated validation/operational-truth defects remain explicitly open. Native architecture and prior security fixes are preserved. No Phase 1 completion or production readiness claim is made.

## Exact files changed in batch 3

- [.env.example](../../.env.example)
- [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
- [AGENTS.md](../../AGENTS.md)
- [alembic/versions/20261109_0003_auth_identity_policy.py](../../alembic/versions/20261109_0003_auth_identity_policy.py)
- [app/agent/rag.py](../../app/agent/rag.py)
- [app/api/v1/admin.py](../../app/api/v1/admin.py)
- [app/api/v1/analytics.py](../../app/api/v1/analytics.py)
- [app/api/v1/auth.py](../../app/api/v1/auth.py)
- [app/api/v1/consultant.py](../../app/api/v1/consultant.py)
- [app/api/v1/customers.py](../../app/api/v1/customers.py)
- [app/api/v1/faqs.py](../../app/api/v1/faqs.py)
- [app/api/v1/inbox.py](../../app/api/v1/inbox.py)
- [app/api/v1/products.py](../../app/api/v1/products.py)
- [app/api/v1/seller.py](../../app/api/v1/seller.py)
- [app/api/v1/settings.py](../../app/api/v1/settings.py)
- [app/api/v1/social_comments.py](../../app/api/v1/social_comments.py)
- [app/api/v1/tiktok_webhook.py](../../app/api/v1/tiktok_webhook.py)
- [app/config.py](../../app/config.py)
- [app/core/auth.py](../../app/core/auth.py)
- [app/core/bootstrap.py](../../app/core/bootstrap.py)
- [app/core/login_limit.py](../../app/core/login_limit.py)
- [app/core/security.py](../../app/core/security.py)
- [app/core/tenancy.py](../../app/core/tenancy.py)
- [app/integrations/tiktok_client.py](../../app/integrations/tiktok_client.py)
- [app/main.py](../../app/main.py)
- [app/models/chat.py](../../app/models/chat.py)
- [app/models/customer.py](../../app/models/customer.py)
- [app/models/seller.py](../../app/models/seller.py)
- [app/models/shop.py](../../app/models/shop.py)
- [app/models/user.py](../../app/models/user.py)
- [app/services/automation.py](../../app/services/automation.py)
- [app/services/orders.py](../../app/services/orders.py)
- [app/services/payments.py](../../app/services/payments.py)
- [app/worker/tasks.py](../../app/worker/tasks.py)
- [docker-compose.yml](../../docker-compose.yml)
- [frontend/src/app/dashboard/inbox/page.tsx](../../frontend/src/app/dashboard/inbox/page.tsx)
- [frontend/src/app/dashboard/knowledge-base/page.tsx](../../frontend/src/app/dashboard/knowledge-base/page.tsx)
- [frontend/src/app/dashboard/onboarding/page.tsx](../../frontend/src/app/dashboard/onboarding/page.tsx)
- [frontend/src/app/dashboard/page.tsx](../../frontend/src/app/dashboard/page.tsx)
- [frontend/src/app/login/page.tsx](../../frontend/src/app/login/page.tsx)
- [frontend/src/app/register/page.tsx](../../frontend/src/app/register/page.tsx)
- [frontend/src/components/MobileBottomNav.tsx](../../frontend/src/components/MobileBottomNav.tsx)
- [frontend/src/components/ProductImage.tsx](../../frontend/src/components/ProductImage.tsx)
- [frontend/src/components/Sidebar.tsx](../../frontend/src/components/Sidebar.tsx)
- [frontend/src/components/Topbar.tsx](../../frontend/src/components/Topbar.tsx)
- [frontend/src/context/AuthContext.tsx](../../frontend/src/context/AuthContext.tsx)
- [frontend/src/lib/api.ts](../../frontend/src/lib/api.ts)
- [frontend/src/lib/product-image.ts](../../frontend/src/lib/product-image.ts)
- [frontend/tests/product-image.test.cjs](../../frontend/tests/product-image.test.cjs)
- [local_fix_db.py](../../local_fix_db.py)
- [recreate_db.py](../../recreate_db.py)
- [scripts/create_admin.py](../../scripts/create_admin.py)
- [seed_mock_data.py](../../seed_mock_data.py)
- [seed_shop.py](../../seed_shop.py)
- [tests/test_auth_identity_migration.py](../../tests/test_auth_identity_migration.py)
- [tests/test_auth_security.py](../../tests/test_auth_security.py)
- [tests/test_automation_postgres.py](../../tests/test_automation_postgres.py)
- [tests/test_checkout_agent.py](../../tests/test_checkout_agent.py)
- [tests/test_login_limit_redis.py](../../tests/test_login_limit_redis.py)
- [tests/test_orders_postgres.py](../../tests/test_orders_postgres.py)
- [tests/test_payments.py](../../tests/test_payments.py)
- [tests/test_tenant_identity_postgres.py](../../tests/test_tenant_identity_postgres.py)
- [docs/project-context/AI_AGENT_WORKFLOW.md](../../docs/project-context/AI_AGENT_WORKFLOW.md)
- [docs/project-context/ARCHITECTURE.md](../../docs/project-context/ARCHITECTURE.md)
- [docs/project-context/CODEBASE_MAP.md](../../docs/project-context/CODEBASE_MAP.md)
- [docs/project-context/CONTEXT_INDEX.md](../../docs/project-context/CONTEXT_INDEX.md)
- [docs/project-context/CURRENT_STATE.md](../../docs/project-context/CURRENT_STATE.md)
- [docs/project-context/DATABASE_AND_API.md](../../docs/project-context/DATABASE_AND_API.md)
- [docs/project-context/DEVELOPMENT_GUIDELINES.md](../../docs/project-context/DEVELOPMENT_GUIDELINES.md)
- [docs/project-context/FEATURES_AND_STATUS.md](../../docs/project-context/FEATURES_AND_STATUS.md)
- [docs/project-context/PROJECT_OVERVIEW.md](../../docs/project-context/PROJECT_OVERVIEW.md)
- [docs/project-context/TECHNICAL_AUDIT.md](../../docs/project-context/TECHNICAL_AUDIT.md)
- [docs/project-context/BATCH_3_REPORT.md](../../docs/project-context/BATCH_3_REPORT.md)

**73 files** in this batch manifest, including this report. Older working-tree changes outside this list belong to previous batches and remain preserved.
