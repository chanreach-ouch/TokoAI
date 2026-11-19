# Credential exposure assessment before Batch 7

## Subsequent Step 2G data-handling classification - 2026-11-10

[SECURITY_RECOVERY_STEP_2G.md](SECURITY_RECOVERY_STEP_2G.md) distinguishes environment identity from data provenance: persistent local development does not establish disposable synthetic contents. The retained legacy DB is **Potentially sensitive or mixed data** for handling, without any business-record inspection or assertion of observed real data. Recommend independently approved fresh synthetic fixtures/environment while retaining originals offline; original backup/credential recovery obligations remain. No runtime/data/credential action occurred in Step 2G. The running-state descriptions below are historical pre-containment evidence; Steps 2C/2F record later shutdown/preservation.

## Subsequent authorized containment - 2026-11-10

The local runtime observations below are the pre-containment assessment. [SECURITY_RECOVERY_PLAN.md](SECURITY_RECOVERY_PLAN.md) records the later explicit user approval and completed Step 1: only legacy backend/worker/frontend were stopped (exit 0) and set to restart=no. PostgreSQL/Redis/volumes, unrelated containers and native services were preserved. The active historical database credential, legacy schema, direct data-service exposure and unknown account/provider/remote state remain unresolved. No credentials or DB contents were changed and Batch 7 has not started. Further recovery actions need separate approval.

2026-11-10, Asia/Bangkok. Branch: `feature/v7-development`; checkpoint `2e3cf17`.
The previous simulator remediation and its uncommitted changes are preserved.

**Recommendation: do not start Batch 7 yet.** A historical database-default
password is confirmed to authenticate the existing application database role
using SCRAM-SHA-256; that role has superuser capability. A running, persistent
local legacy stack is confirmed. Its backend/worker still select a historical JWT default
when no override is supplied, and the installed database lacks current session
revocation columns. Repository hardening has not reached these containers. Obtain
approval for containment and an environment-specific credential/migration plan
before using this stack or its data for further development. Remote environments
and account-level exposure remain unknown, not certified safe.

This assessment changed no application code, database contents, credentials,
container deployment, Git history or remote configuration. It started/stopped no
services, attempted no administrator login, minted no live JWT, and contacted no
TikTok, bank, courier or model service. Only existing local metadata, bounded
read-only PostgreSQL catalog queries, isolated fixture probes and public GitHub
metadata were inspected. No customer rows or password hashes were read.

## New evidence: repository state differs from running state

The Docker daemon is now accessible. This supersedes the earlier dated
"Docker unavailable" observation; it does **not** establish that Batch 6's
container configuration has been validated. The existing stack is older.

| Observed local asset | Evidence |
|---|---|
| `tokoai_frontend`, `tokoai_backend`, `tokoai_worker` | Running images/containers created November 6, before the hardening checkpoint. Last started November 10 at approximately 18:25 Bangkok time. No source bind mounts make working-tree changes available to these containers. |
| Backend and worker authentication source | Files read through the Docker archive API, without executing/importing them, contain the historical JWT fallback. Neither container environment supplies JWT_SECRET_KEY. The modern get_signing_key guard and token_version checks are absent. |
| Bundled simulator in backend/worker | Still has top-level request execution, no main guard and no dedicated test-secret requirement. It was read as source only and was **not executed**. The working-tree fix does not replace files in these old images. |
| `tokoai_db` | Running PostgreSQL/pgvector 16 container with named persistent volume `tokoai_postgres_data`, created September 29. Database/DSN passwords match a historical default and one another; a read-only backend-to-database connection confirmed this credential authenticates using SCRAM-SHA-256. |
| `tokoai_redis` | Running older `redis:7-alpine` container using persistent `tokoai_redis_data`, also created September 29. It is not the new reviewed authenticated Redis deployment merely because a newer Compose file exists. Redis contents were not read. |
| Published Docker ports | 3000, 8000, 5432 and 6379 have wildcard bindings. Native Windows PostgreSQL also listens on IPv4 port 5432; Docker has an IPv6 listener on that port. Firewall/NAT/Internet reachability was not probed. Wildcard binding is not proof of public Internet exposure. |
| Native Windows services | `postgresql-x64-17` and `pgagent-pg17` are running with automatic startup. Their database ownership, jobs and production use are unverified. The separate stopped test cluster is not this running service. |

Both Docker contexts, `default` and `desktop-linux`, reach the same observed
TokoAI containers/volumes; they are not counted as separate environments.
Unrelated projects were excluded from the substantive assessment; their data
was not queried. No Docker startup, restart, build, pull, migration, volume mount
change or cleanup was performed.

The running backend/worker contain the same configured TikTok app secret, TikTok
access token and Gemini key as local `.env` (compared in memory, never printed).
The app secret did not match the inspected historical webhook defaults. Presence
and equality do not establish validity, provider registration, rotation or actual
use. No external credential was tested. An old running worker must not be assumed
to honor the current repository's unconditional disabled-provider boundary.

## Environment inventory and classification

Classification describes the observed evidence, not an assertion of harmlessness.
"Persistent development" means a local persistent application configuration was
observed; whether it ever served real merchants/staging/production is separately
**unknown**. Nothing unavailable is classified safe merely from a name or label.

| Environment/configuration | Classification | Evidence and access limits | Required next action |
|---|---|---|---|
| Current isolated assessment/test subprocesses | **Verified disposable test** | Generated test-only settings, unreachable application DB/Redis URLs, MockTransport/in-process ASGI and mocked ingestion; 62 tests pass. No running application endpoint is targeted. | Keep isolated; never promote fixture keys or configuration into persistent services. No real credential rotation was performed/needed for generated test-only material. |
| Root `.env` and normal workstation application target | **Persistent development** | Loopback application DB on port 5432, not the dedicated test DB. APP_ENV not explicitly declared; modern source defaults to development. JWT/bootstrap password absent; provider fields present. Configured DB password matches a historical default. Ignored file was not modified. | Treat the configured DB role and any historical seeded accounts as requiring inventory/reset/rotation. Resolve the native-versus-Docker localhost routing before an approved operation. Do not use this as a test environment. |
| Existing local Compose project `tokoai` | **Persistent development** | Five running legacy containers; long-lived PG/Redis volumes; old source/configuration. APP_ENV and secret-file mount configuration are not declared in these containers. Actual past merchant/production use is unknown. | Approved containment of legacy API/worker/network exposure; preserve volumes/evidence. Approved account/secret rotation, schema reconciliation and reviewed replacement deployment are required. |
| Native PostgreSQL 17 / pgAgent service | **Unknown** | Persistent automatic services and IPv4 listener exist. The configured localhost connection failed authentication and did not establish which cluster was reached. No account rows, other database contents or job definitions were inspected. | Operator must identify cluster/roles/ownership and whether historical scripts used it. Reset affected seeded accounts and rotate reused/default DB credentials if use cannot be ruled out. No alternate password attempts are authorized. |
| Retained `.venv/payment-postgres-tests-...` cluster and four backup-rehearsal directories | **Unknown current contents; documented disposable origin** | Prior Batch 6 synthetic fixture/recovery provenance is documented. Local PG_VERSION marker says 17; no postmaster PID file. It was not started; catalogs and archive contents were not opened. Prior test success does not establish current contents. | Preserve retained evidence. Review provenance/credential reuse before any reuse; prefer a newly isolated fixture after approval. Do not reset/drop the retained cluster or promote its test settings. |
| `.venv/infra-test-...` generated Compose fixture | **Unknown current state** | Directory exists; content inspection returns PermissionError even with available elevated read access. Generator source intends fresh test-only secrets, but that does not establish the present files. No matching running test project was found. | Authorized owner must inspect the protected files/provenance. Do not weaken ACLs, assume the secrets are safe, or substitute these files for production secrets. |
| `.env.example`, current Compose and disposable-CI definitions | **Configuration descriptions, not observed deployed environments** | Template is intentional. Current Compose defaults to production/Secure cookies and secret files; the running containers do not match it. CI definitions use guarded test targets and fresh projects. | Their actual deployment/execution state is **Unknown** unless independently evidenced. Validate before use; never regard editing a template as credential rotation. |
| GitHub Actions hosting/secrets and other remote deployments | **Unknown for the current checkpoint** | Public workflow/run metadata is available; protected CI/organization secrets and external infrastructure are not. Four observed runs predate this checkpoint. No current-checkpoint run or staging/production deployment was verified. | Owner inventory/attestation of repository, environment and organization secret stores and manually deployed hosts. Rotate affected/reused values wherever use is uncertain. |
| TikTok/Gemini accounts and any remote/staging/production receiver | **Unknown** | Configured local fields do not establish active keys, callback registration or remote use. No provider console or remote DB was accessed. | Authorized provider/secret-store owners must verify and rotate/revoke affected secrets/tokens. Do not enable or test live integrations as part of this assessment. |

**No staging/production runtime was verified. This does not establish that no
such environment exists.** No remote database, or database explicitly declared
as staging/production, was connected. Non-loopback targets and production-name/
environment markers were excluded by the metadata probe.

## Read-only database findings

Two bounded TCP connection attempts used only **currently configured** local
credentials: the Docker backend's configured DSN via its local published mapping,
and the root `.env` target. Both returned InvalidPasswordError before catalog
inspection. There was no password guessing, retry with historical candidates or
application-account login attempt. Failed host-route authentication is not evidence
of a completed safe rotation; local IPv4/IPv6 routing can explain a failure against
a different server than the application's actual Docker-network target.

Available local container socket authentication permitted catalog-only access to
the Docker instance using its existing configured role/database. `psql -X -w`
disabled startup files and prompts; connection startup options enforced
default_transaction_read_only. The query ran inside BEGIN READ ONLY, verified
transaction_read_only=on, and ended in ROLLBACK with statement/lock timeouts.
No password/token values were passed as command arguments and no password was guessed.

Observed metadata:

- PostgreSQL server version 16.15; pgvector extension present.
- 11 public base tables; public.sellers exists; public.alembic_version is absent.
- Seller token_version and automation_version columns are absent; the superadmin
  column exists. No seller/account rows, hashes, counts or identities were read.
- The configured local role has superuser capability. Socket access alone did not
  establish password validity; the separate Docker-network check below did.

A final bounded probe ran **only a metadata script**, without importing the
application, in the existing backend container. Its configured database hostname
was resolved and verified to match the inspected local database container's
address. No remote host or alternate password was tried. The probe used the
backend's existing DATABASE_URL without putting its password in command arguments,
enforced a read-only session/transaction before catalog access, and succeeded.
Catalog-based HBA matching identified SCRAM-SHA-256 for that connection, confirming
password authentication was required. Since the supplied password was already
verified to match the historical default, **active historical database-credential
use is confirmed on the local Docker-network path**. The host-loopback failures
do not negate this result. No administrator/application login was attempted.

This is **not** the current expected head `20261109_0006` / 18-model-table schema.
Do not stamp an unknown database at head, rerun recreation/seed helpers, assume
the existing password-reset procedure's version columns exist, or deploy current
code against it without reviewed reconciliation. Schema metadata cannot prove
whether the historical administrator account exists or remains usable. An
approved, separately scoped account inventory is still needed.

Native Windows PostgreSQL remains unverified; the catalog results above belong
only to the named local Docker instance. No other database was opened. Database
contents, business rows, pg_authid and stored password hashes were not queried.

## Current credential guards and simulator verification

There are two materially different application states:

1. **Working-tree/repository code:** the previous simulator fix is intact.
   It is import-inert, requires explicit test-only configuration and a dedicated
   secret, restricts the target and fixture identities, and does not print supplied
   content/credentials. The existing authoritative account/membership/session,
   CSRF, HMAC and provider-disabled tests pass. Local current settings have no JWT
   key, so current source fails closed for signing instead of selecting a default.
2. **Existing running images:** their selected source still has the old JWT
   default-selection path and neither container environment overrides it. This
   is a confirmed unsafe configuration path on active legacy processes. The
   in-memory process key and live request acceptance were not extracted/probed;
   no forged live token or login was used. Modern guards and the fixed simulator
   in the working tree cannot be assumed to protect these images.

An additional isolated configuration assessment exercised the **current** source
without contacting the running API: its one distinct historical JWT signing
default was rejected. For three historical webhook defaults, one was rejected
as the explicitly blocked placeholder; **two were accepted if explicitly supplied
as the configured signing secret**, using a valid synthetic HMAC and mocked
ingestion. Therefore absence of a fallback is not a universal ban on reused
compromised webhook values. No inspected local/container app-secret value matched
those historical defaults, but old deployments/provider state remain unknown.

This is an assessment finding, not a code change. A separately approved follow-up
should reject all identified compromised webhook configurations in a shared
validation path and cover them with value-safe tests. Configuration validation
does not replace provider-side rotation or establish a verified TikTok contract.

The simulator tests were rerun with unreachable application dependencies and
fixture transports: **62 passed, zero failed/skipped**, 8.49 seconds, with two
existing dependency deprecation warnings. Existing application/CSRF/session and
disabled-adapter source files were not modified. No live webhook, model or
provider call was used to prove these results.

## Git, CI/CD and documented infrastructure

The configured origin still uses the former repository path. Public GitHub API
metadata redirects it to **chanreach-ouch/TokoAI**, which is public. This increases
the historical-default exposure from "available in local history" to publicly
accessible repository history. No remote URL/tracking configuration was changed;
`feature/v7-development` still has no upstream configured.

Unauthenticated commit-metadata requests also confirmed that both the checkpoint
and the pre-hardening `ab7facd` commit are publicly addressable. Their source/diffs
were not printed or downloaded in that public probe; local Git supplied the
already reviewed historical credential evidence.

Primary read-only evidence: [repository metadata](https://api.github.com/repos/chanreach-ouch/TokoAI),
[workflow runs](https://api.github.com/repos/chanreach-ouch/TokoAI/actions/runs?per_page=20),
[environments](https://api.github.com/repos/chanreach-ouch/TokoAI/environments),
[deployments](https://api.github.com/repos/chanreach-ouch/TokoAI/deployments).
Only HTTPS redirects within api.github.com were followed. Requests used no
authentication token; build logs, secret values and deployment payloads were not
read. These endpoints returned four runs: two success/two failure, dated October
22 through November 3, **none matching the current checkpoint**. Zero GitHub
environments/deployments were listed. That is not proof of no manual/other-cloud
deployment or organization/repository secret.

The local workflow triggers on main pushes and pull requests targeting main,
not arbitrary feature-branch pushes. It defines backend, disposable Compose and
frontend checks, with fixture values rather than live-secret references. No
deployment job or tracked Terraform/Kubernetes/Helm/hosting descriptor was found.
The guarded Compose rehearsal script is a test definition, not evidence it ran
successfully on this checkpoint. GitHub CLI/authenticated inventory was not
available; CI secret stores, caches/artifacts, external hosts, forks/clones and
backup custody remain outside verified access.

## Required manual remediation by environment

No action below was executed. Use the detailed approved-operator procedures in
[GIT_SECURITY_REMEDIATION.md](GIT_SECURITY_REMEDIATION.md) and
[OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md), with the following prerequisites.

### A. Running persistent local Docker stack: required before reuse

1. Obtain approval for containment. Identify/drain or isolate the legacy backend
   and worker and restrict wildcard API/DB/Redis exposure as appropriate. Preserve
   volumes/evidence; do not use down -v, seeds, recreation or automatic restarts.
   Do not rely on old pause/UI controls as proof of current backend safeguards.
2. Inventory the seeded/privileged accounts through a separately approved,
   restricted account audit. Reset all affected seed/admin credentials unless
   non-use/rotation is evidenced. Identify exact account UUIDs and ownership; do
   not guess identities or read/export hashes/customer data to this report.
3. Verify the database identity/lineage and take/rehearse an approved backup.
   Prepare reviewed schema/data reconciliation to current head before procedures
   requiring missing token/automation columns. No unknown-database stamp or data
   deletion is acceptable. Migrating this persistent database needs approval.
4. Rotate the shared signing default in **every** relevant API/ARQ instance and
   secret source; do not retain an exposed key for grace/rollback. Old in-memory
   processes must be retired through an approved replacement deployment. Once
   schema alignment is approved, increment affected account token_version and
   automation_version under reviewed lock order and reconcile queued effects.
   Do not pretend DB-version invalidation works on the current legacy schema.
5. Rotate the database role used by the backend/worker: its historical default
   is confirmed active. Update every consumer. Use an approved masked interactive or
   secrets-managed password operation, not CLI/plain SQL literals. Changing
   POSTGRES_PASSWORD in Compose does not rotate the role in an existing volume.
   Failed configured TCP authentication does not close this requirement.
6. Have the TikTok app owner inventory/regenerate the actual provider-assigned
   signing credential where historical/reused use is uncertain, update API/worker
   secret sources and dependent OAuth tokens if required, and verify old/new
   signatures only through an approved sandbox procedure. Review the configured
   TikTok access token/Gemini key on the old worker; revoke/rotate if affected or
   their custody/use cannot be established. Do not enable unsupported providers.
7. Separately approve replacing old images with the reviewed application and
   private/authenticated infrastructure. Verify real session/CSRF/tenant/payment/
   inventory/disabled-provider behavior and schema readiness on that deployment.
   A Git commit, edited `.env`, successful unit test or key rotation alone does
   not apply the rest of the hardening to existing containers.

### B. Root `.env` / native PostgreSQL: required inventory and conditional targets

- Resolve which cluster each address reaches; native IPv4 and Docker IPv6 share
  port 5432. Do not try alternate passwords or change a role on the wrong cluster.
- Have the owner identify affected databases, seeded accounts and job consumers.
  If historical/reused use remains uncertain, perform the same exact-account
  password resets, DB-role rotation and session/signing invalidation on those
  instances. Native service ownership and historical account state are unknown.
- Keep provider secrets in the local file and copied container environments in
  the same rotation inventory; updating one copy does not update a running
  process. Preserve existing suspension/membership/one-shop policies.

### C. CI, inaccessible fixtures, remote/staging/production and backups

- An authorized owner must inventory protected GitHub repository/environment/
  organization secrets, former deployments, collaborators/forks/clones and
  any manually managed servers. No listed GitHub deployment is not a waiver.
- For persistent or unknown environments, treat administrator resets, JWT
  replacement plus session/automation invalidation, webhook/provider rotation
  and affected/reused DB-role rotation as **required until non-use or completed
  remediation is established**. Apply it per verified environment, not by
  silently changing unrelated accounts or bank/carrier credentials.
- Inspect inaccessible generated fixture secrets only with authorized access;
  do not weaken permissions. Use new isolated test material after approval rather
  than promoting or blindly reusing unknown artifacts. Never wipe retained
  fixtures to make the uncertainty disappear.
- Old backups may restore exposed account hashes, signing/configuration copies
  and pre-invalidation versions. Keep restores isolated and automation paused;
  reconcile/rotate before any approved cutover. Preserve uncertain historical
  effects; never automatically resend, settle, restock or merge identities.

Store rotation attestations in a restricted incident record using environment,
account/role identifiers, operator/time and verification outcomes, without
plaintext passwords, tokens, hashes or customer records. History cleanup is a
separate approval and cannot substitute for revocation/rotation. No history was
rewritten and no commit/push/merge occurred in this assessment.

## Evidence limits and stop decision

Verified: an active historical database password with SCRAM authentication and
superuser role capability, persistent local legacy containers/volumes, old JWT selection path,
missing session schema, shared configured credential sources, public GitHub
history and the intact **working-tree** simulator fix. Unverified: actual seed
account existence/privileges/password validity, live JWT acceptance, provider
credential validity/registrations, native database ownership, protected CI stores,
remote deployments and Internet reachability. Those uncertainties remain open.

Read-only metadata probes created no SQL DDL/DML and made no account/secret/server
configuration change. Local helper/output files under ignored
`.venv/credential-assessment-*` contain metadata/booleans only. No secret value,
token, password hash, customer row or raw Docker environment was written to this
report. An early CI source-view tool output unnecessarily included public fixture
credential strings; that was an output-minimization error. They are not repeated
here, and subsequent configuration inspection emitted metadata/equality flags
only. Private `.env`/Docker credential values were not printed. The separate
prior remediation's diagnostic redaction incident remains documented there.

Final checks confirmed all five TokoAI containers retained their initial running
state and start times. The repository rescan covered 244 current/new files and
18 commit messages without a new high-confidence credential/artifact match;
historical exposures remain intentionally unchanged. Git whitespace checks pass,
the index remains unstaged, and app/, frontend/ and migrations are unchanged under
Git line-ending normalization. Source guard tests are evidence about the working
tree, not a passing security test of the legacy deployment.

Assessment documentation consists of this new report plus updates to
CURRENT_STATE.md, CONTEXT_INDEX.md, TECHNICAL_AUDIT.md, OPERATIONS_RUNBOOK.md and
GIT_SECURITY_REMEDIATION.md. Previous simulator/test changes are preserved; no
application implementation or Batch 7 code was added.

**Keep Batch 7 blocked now.** Request approval for containment and the specific
environment/account/secret/migration operations above, obtain evidence of their
completion, then explicitly authorize isolated Batch 7 development. Do not resume
against existing volumes or unknown deployments based on this assessment. No
rotation, migration, deployment, containment action or Batch 7 implementation was
performed. Stop after this report.
