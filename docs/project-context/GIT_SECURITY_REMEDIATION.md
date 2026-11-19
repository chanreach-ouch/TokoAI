# Git security gate remediation before Batch 7

## Subsequent assessment evidence - 2026-11-10

Read [CREDENTIAL_EXPOSURE_ASSESSMENT.md](CREDENTIAL_EXPOSURE_ASSESSMENT.md) for the later read-only environment investigation. It confirms an active historical database password on the local Docker network, legacy running images and schema, and public GitHub history. The original remediation below describes the earlier task and its then-unverified environment state; it is not a rotation attestation. The current simulator fix is still intact, but it has not replaced the bundled legacy container code. Stop before Batch 7 pending approved containment/rotation/schema review. No real rotation, account update or deployment has occurred.

2026-11-10, Asia/Bangkok. Branch: `feature/v7-development`. Baseline:
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab` (Batches 1-6 checkpoint).

**Code remediation is implemented in the working tree. Operational rotation
remains required because active or previous persistent use cannot be ruled out.
Batch 7 has not started.** No commit, push, merge, deployment, history rewrite,
real credential rotation, account update or application database query occurred.
The current branch has no upstream configured; this was left unchanged.

## Findings and exposure classification

The local history audit covered all 18 commits reachable from local refs and
reflogs, 293 tree objects and 578 unique file blobs (5,328,938 bytes, no size
exclusions). Historical additions/removals and Python assignments, dictionaries,
environment fallbacks and password hash inputs were inspected without recording
credential values in this report. The full scan was repeated after remediation.

| Paths | Evidence | Classification and affected scope |
|---|---|---|
| `scripts/create_admin.py` | Historical literal password passed to the password hasher, with a database commit. The old script alone did not explicitly set the current superadmin flag. | Public/shared development bootstrap credential; accounts created with it require investigation/reset. A script's name does not establish its actual privileges. |
| `recreate_db.py`, `local_fix_db.py` | Additional historical literal bcrypt password inputs. At `ab7facd`, SQL inserts seller accounts with the superadmin flag inside a database transaction. | Persistent privileged-account creation was possible. Any resulting administrator accounts, their sessions and accessible tenant data are in scope. These destructive helpers were **not run**. |
| `app/core/auth.py` | Historical JWT signing-key fallback values; source changes traced through older commits, removed by `2e3cf17`. | Shared signing defaults, not trustworthy keys. All tokens signed under an affected key, including owner/staff/admin and browser sessions, could be affected. Current configured secure key use is not proof that old instances/tokens were retired. |
| `app/config.py`, `app/core/security.py`, `app/api/v1/tiktok_webhook.py` | Historical webhook signing defaults, including declarations and missing-environment fallback paths. | Authenticity could be lost wherever a known default was used. Affected TikTok apps/webhook receivers and any reused secrets require manual provider-side/configuration verification. HMAC validity never proves an authentic provider when the signing key is public. |
| `simulate_tiktok_chat.py` | Before this remediation, it borrowed application settings and fell back to a historical shared secret. Importing the script immediately signed and sent a request. | Unsafe current tooling path, now removed in the working tree. It could previously target a locally running API backed by persistent data; loopback is not proof of a disposable service. |
| Historical `docker-compose.yml` and application settings | Persistent PostgreSQL volumes, application database URLs and database credentials/defaults exist in historical deployment configuration. | Evidence of a **persistence-capable configuration**, not evidence it was executed or deployed. Rotate database credentials wherever historical defaults were used/reused; retained volumes do not reset passwords when an environment variable changes. |

These values were development/default/bootstrap material, not verified live
provider credentials. Their presence in history makes them unsuitable for reuse.
Historical account-creation code and persistent volumes prevent classifying the
exposure as harmless solely because current code removed a fallback. Repository
reports do not prove the absence of older developer, staging or production
instances. No verified deployment record, provider console evidence, account
inventory or rotation completion record was available in this review.

Local configuration was examined **in memory**, without printing values or
opening network/database connections. The inspected `.env` names a loopback
application database, not the explicitly disposable integration-test database;
it does not explicitly declare APP_ENV. It has a configured webhook secret that
did not match the inspected historical named webhook defaults. Neither that
file nor this shell supplied a JWT signing key or bootstrap password. This is a
limited configuration observation, not proof of what any running process,
secret-file mount, OS service, container, CI environment or remote deployment uses.
Local `.env` remains ignored and was not modified.

Current authentication fails closed without a secure signing key and rejects
the known short historical signing defaults. The old bootstrap password is
blocked by the login path's existing reset requirement; current bootstrap helpers
require operator-supplied values. Current webhook paths reject missing/specific
known placeholder configuration and verify HMAC before durable ingestion. None
of these source controls proves that old account hashes, processes, secrets,
sessions or provider registrations have been rotated. Their active status is
**unverified**; required rotation is not marked complete.

## Completed code changes

`simulate_tiktok_chat.py` now:

- Has no hardcoded signing key, application-key fallback, `.env` loading or
  import of application settings. Import has no configuration/signing/network
  side effects; execution is behind the main guard.
- Requires APP_ENV=test, TOKOAI_SIMULATOR_ENABLED=1 and a dedicated explicitly
  supplied TOKOAI_SIMULATOR_SECRET of at least 32 ASCII non-whitespace characters.
  Production/staging/development and missing/invalid settings fail safely before
  an HTTP client is created. No replacement real credential was generated.
- Requires an explicit HTTP numeric-loopback URL, port and exact TikTok webhook
  path, plus test-prefixed fixture buyer/recipient IDs. Credentials in URLs,
  query strings, fragments, implicit ports and alternate paths are rejected.
- Uses asynchronous HTTPX, bounded timeouts, no environment proxies and no
  redirects; signs the exact UTF-8 body. Input/acknowledgment size is bounded.
- Never prints supplied secret, signature, text, identity or raw response/error
  body. It recognizes only the current durable-acceptance acknowledgment and
  explicitly does not claim generation or outbound delivery.

`tests/test_simulator_security.py` adds missing/test-only configuration, unsafe
destination, weak secret, fixture identity, import/no-I/O, exact HMAC/body,
redirect/error/false-success, size and output-redaction cases. A fixture-only ASGI
test exercises the actual application signature boundary, mocked durable storage
and failed Redis notification, then confirms DisabledAdapter remains disabled.
An AST regression guard prevents nonempty literal defaults for the affected
credential fields and hardcoded password inputs in critical auth/bootstrap/
simulator paths, including direct bcrypt inputs. Tests use generated throwaway
test secrets; they do not embed the historical credential values.

No authentication, authorization, CSRF, session, tenant, webhook, delivery,
payment, inventory, fulfillment or automation service was changed. Models and
migrations are unchanged; Alembic head remains `20261109_0006` (18 model tables).

## Test-only simulator operation

The simulator was **not** sent to a running local or external service during this
task. All HTTP checks used MockTransport or an in-process fixture API.

For a separately approved manual test, explicitly supply these process variables:

| Variable | Requirement |
|---|---|
| APP_ENV | `test` |
| TOKOAI_SIMULATOR_ENABLED | `1` |
| TOKOAI_SIMULATOR_SECRET | Fresh throwaway test material, never a live/provider key; value intentionally omitted |
| TOKOAI_SIMULATOR_URL | Numeric loopback plus an explicit port and `/api/v1/webhooks/tiktok/` |
| TOKOAI_SIMULATOR_BUYER_ID | Existing disposable fixture identity beginning `test-` |
| TOKOAI_SIMULATOR_RECIPIENT_ID | Existing disposable fixture shop/page identity beginning `test-` |

Configure the **disposable test API** explicitly with the matching test signing
key; the CLI never inherits it from TIKTOK_APP_SECRET. Independently verify that
the target API uses disposable fixture data, no live model/provider credentials,
and paused automation/stopped workers as appropriate. These CLI flags and ID
prefixes cannot attest the server's database/environment. Do not point the CLI at
the normal local application merely because its address is loopback. Never use
real customer text or rerun destructive seeds to provision it.

## Required manual administrator reset

This is a reviewed operator procedure, **not an executed reset**. There is no
implemented self-service password recovery endpoint. The existing create-admin
script creates missing accounts; it does not reset an existing account. Never
use recreation/seed helpers to perform a password reset.

1. Inventory developer/staging/production instances, CI secret stores, retained
   database volumes/backups and restored clones that may have run these commits.
   Identify every seeded/reused account using operator-controlled records. Do
   not copy historic passwords, hashes, account emails or customer rows into
   tickets/repository reports. Verify the administrator's identity separately.
2. Obtain approval for the specific environment and immutable seller/account UUID.
   Pause automation and drain affected workers/submissions before maintenance;
   do not bypass existing owner/actor/shop lock order on an online system.
3. Choose a fresh unique password through the approved password manager and
   secure channel. Do not put it in CLI arguments, shell history, SQL literals,
   code or logs. Prepare its bcrypt hash with the existing
   `app.core.auth.get_password_hash`; respect the bcrypt 72-byte limit and current
   registration validation. Use masked input/protected memory, not printed output.
4. In an approved transaction on the verified database, select the exact seller
   UUID FOR UPDATE. Confirm the expected role/admin/active flags and require
   exactly one row. Set the prepared hash using a bound parameter; increment
   token_version and automation_version; keep owner AI paused. Preserve role,
   membership and suspension flags. Never reset by an ambiguous name, silently
   elevate privileges, enable a suspended account or insert a duplicate shop.
5. Commit only after reviewing the target and affected-row count. Discard secret
   inputs; do not retain a plaintext recovery file. Via a controlled session,
   verify that the new password works, old credentials and pre-reset Bearer/cookie
   sessions fail, and current tenant/admin/staff restrictions still apply.
6. Review old login/admin/audit activity and queued actions without exposing
   payloads. Reconcile stale/uncertain outbox work rather than replaying it.
   Record only environment, account UUID, operator, time and verification result
   in the restricted incident record. Do not mark completion from source changes.

## Required JWT rotation and session invalidation

1. Inventory **all** API/ARQ instances, local/staging/prod secrets, CI/CD variables
   and recovery copies. Treat any environment with unknown exposure history as
   requiring rotation. Obtain a maintenance/change approval; pause automation
   and drain workers before modifying accounts or keys.
2. Generate a new cryptographically random signing key of at least 32 bytes in
   the approved secret manager. No replacement value is provided in this report.
   Update the actual secret-file/environment source used by every instance;
   changing an unused `.env` or host variable is insufficient for a mounted file.
3. Under approved maintenance, increment token_version and automation_version
   for affected accounts using reviewed deterministic lock ordering. This also
   invalidates persisted session/policy versions on queued actions. Key rotation
   alone rejects old JWTs but does not change those persisted DB versions.
4. Restart/recreate all applicable API/worker processes consistently with the
   new key; verify no stale process or compromised-key fallback remains. The
   current HS256 implementation has one signing key: do not add dual acceptance
   or retain an exposed key as a grace-period/rollback key.
5. Verify old Bearer tokens, HttpOnly cookies, legacy exchanges and session-bound
   CSRF/view proofs are rejected; fresh login receives a valid session with
   unchanged current DB permissions/expiry/CSRF rules. Never print JWTs in probes
   or put them in URLs/localStorage. Review stale/uncertain messages manually.
6. Retire old secret versions with approved recovery handling. A pre-rotation DB
   backup/secret restoration can revive old versions: rotate/reconcile again
   before any approved restored-service cutover. Recovery never re-enables an
   exposed key. Record completion evidence outside the repository, without values.

## Required webhook/provider and related-system actions

1. Inventory the exact TikTok application/product, provider-managed signing
   credential, callback registration and all receivers/secret stores. Confirm
   whether any historical default or reused value was configured. The provider
   contract/version remains unverified; do not invent a regeneration API or assume
   TikTok Shop, developer and Business Messaging products share a contract.
2. An authorized provider administrator must regenerate/rotate the actual signing
   credential using the selected product's verified console/contract, then update
   TIKTOK_APP_SECRET in the real API/worker/test-independent configuration. Some
   app secrets are provider-assigned; setting an arbitrary local key is not a
   provider rotation. Handle dependent OAuth tokens/clients if the provider
   requires them to be reauthorized. Keep unsupported sender/carriers disabled.
3. Coordinate the receiver restart and provider change during approved maintenance.
   Keep HMAC verification fail closed; never use signature bypass, old-key grace
   acceptance or receipt OCR to maintain apparent service success. Preserve the
   durable ledger. Review expected provider retry/gap/reconciliation behavior
   before changing a callback; no provider network call was made in this task.
4. Using an approved sandbox/verification event only after separate authorization,
   confirm old signatures fail before ingestion and new exact-body signatures
   enter the bounded durable path. HTTP acceptance is not delivery. Reconcile
   any gap/uncertain events; do not fabricate or blindly replay business effects.
5. Check persistent PostgreSQL roles and any other system where these defaults
   were reused. Rotate actual role/provider/CI credentials through the appropriate
   operator procedures and update all consumers; editing POSTGRES_PASSWORD or
   an environment template does not rotate an existing database role. Do not
   recreate volumes, reset databases or rotate unrelated bank/carrier credentials
   without evidence and approval. GitHub/VCS tokens were not detected by this scan.

External/manual owners: administrator account owner, database operator, API/ARQ
deployment owner, secrets/CI administrator, TikTok app administrator and backup/
incident operator. Provider console state, deployed account/session versions,
external secret stores and actual credential activity remain unverified.

## Repository safety and validation

Historical shared credentials remain in the unchanged committed history. The
simulator fix exists in the working tree until an explicitly approved commit;
no remote branch is claimed remediated. Rotation is the primary containment.
Any future history cleanup needs separate scope/approval and coordination of
clones, forks, cached artifacts and protection rules; rewriting history never
substitutes for rotation. No rewrite/filter/force-push command was run.

The repeated local-ref/reflog scan found no private key material, non-template
tracked `.env`, database dump signatures, runtime media/backups, virtualenv,
node_modules or build directories. Credential-bearing URLs/test literals were
classified as templates, synthetic fixtures or the historical defaults above.
No new live credential/token, customer export dataset or generated artifact was
identified in current tracked/new files. This is a focused pattern/AST/manual
audit, not proof that arbitrary unlabeled/encoded material cannot contain a
secret. Unfetched remote-only commits, forks/caches, ignored private files and
external systems are outside its completeness claim. `.env.example` is an
intentional template, not a deployed secret file.

During investigation, one diagnostic emitted a known historical development
password while rendering a nested AST call. That was a redaction error. The
diagnostic was corrected to emit identifiers/metadata only; the value was not
copied into new tests, source changes or this report. The same required rotation
classification applies; this is not evidence of a new live provider credential.

Tests ran with unreachable application DB/Redis URLs and generated fixture signing material;
no real accounts, merchant data, model or provider were accessed. Existing
authorization/CSRF/session/HMAC/durable-ack and disabled-provider logic is
exercised by the targeted suite; no frontend interface was changed.

## Validation results

| Check | Result |
|---|---|
| Targeted pytest: test_simulator_security.py, test_auth_security.py, test_browser_sessions.py, test_webhook.py | **62 passed, 0 failed, 0 skipped**, 9.20 seconds; two existing Starlette/httpx deprecation warnings |
| Simulator transport/HMAC boundary | MockTransport and actual in-process ASGI webhook/HMAC with mocked durable ingestion/Redis notification; no network/DB/model/provider call |
| Existing account/role/membership/revocation/CSRF/HMAC/disabled-adapter checks | Pass in targeted suite; unchanged production sources verified with Git |
| Changed Python Ruff and syntax | Pass for simulator and new security test module |
| Dependency consistency | pip check passes; no package/lockfile change |
| Migration head | `20261109_0006`; no schema/model/migration file changed or database migration run |
| Repeated reachable-history scan | 18 local-ref/reflog commits, 578 blobs, 293 trees; known historical defaults remain; no private-key/dump/runtime artifact match |
| Final worktree/commit-text scan | 243 tracked/new files and 18 commit messages scanned; no high-confidence new credential/private-key/token or artifact/data-export match; known template/fixture/history limitations remain |
| Runtime preservation | app/, alembic/ and frontend/ unchanged under Git line-ending normalization; ten critical auth/bootstrap/HMAC/policy/ledger/provider files individually checked |
| Git whitespace/index | diff --check passes; no staged changes; branch and HEAD preserved |
| Full backend, PostgreSQL/Redis integration, frontend/browser/container suites | **Not rerun for this root-CLI/documentation-only remediation**; no claim of live/provider/deployment evidence or a new full-system validation |
| Real rotation/provider/admin verification | **Not performed; required manual action remains blocked pending approval/operator evidence** |

Local sanitized scan metadata and test output are retained under ignored
`.venv/git-remediation-*` / `.venv/git-security-*`. No raw secret inventory or
plaintext replacement credential file was written.

## Exact files changed

- `simulate_tiktok_chat.py`
- `tests/test_simulator_security.py` (new)
- `docs/project-context/GIT_SECURITY_REMEDIATION.md` (new)
- `docs/project-context/CURRENT_STATE.md`
- `docs/project-context/CONTEXT_INDEX.md`
- `docs/project-context/TECHNICAL_AUDIT.md`
- `docs/project-context/DEVELOPMENT_GUIDELINES.md`
- `docs/project-context/OPERATIONS_RUNBOOK.md`
- `docs/api_testing_tutorial.md`

## Remaining blockers and stop point

- Required administrator/signing/webhook/database-default use inventory and
  manual rotation/invalidation have not been performed or attested complete.
- Live/deployed credentials, accounts, processes, provider callback configuration
  and previous staging/production use remain unverified.
- Historical exposures remain reachable, intentionally; remote history/branch
  contents have not been rewritten or pushed.
- Existing Batch 6 infrastructure/provider/runtime release blockers remain;
  this remediation is not permission to start Batch 7 or deploy.

**Stop after this report.** Resume Batch 7, perform a real reset/rotation, commit,
push, merge, deploy or rewrite history only after the user's explicit approval
for that action. No schema migration is required for this code remediation.
