# Security recovery plan: Step 1 containment and approval gates

## Batch 7A independent development scope completed - 2026-11-11

The user explicitly approved reproducible dependencies/CI and synthetic verification in [BATCH_7A_REPORT.md](BATCH_7A_REPORT.md), superseding earlier requests to obtain approval for that exact development scope. Fresh, isolated PG16/Redis resources and fixture credentials only; original/Step2H volumes and evidence were not reused. All five legacy services remain stopped/restart=no. Step2H PG/Redis were already stopped/exit255 before this batch and were left intact, not recovered. Local backend354/no skips and frontend/policy/integrity checks pass; hosted/full Compose/runtime release readiness remains unverified.

This advances independent synthetic development only. Original encrypted backup, account/database/JWT/webhook/provider recovery and unknown external exposure gates are unchanged. No protected original data, credential or schema was accessed/modified. No deployment, Git write or 7B work occurred. Obtain new 7B scope for hosted CI/private runtime-image verification; do not restart originals or infer recovery from a fresh fixture success.

## Step 2H independent synthetic track completed - 2026-11-11

[SECURITY_RECOVERY_STEP_2H.md](SECURITY_RECOVERY_STEP_2H.md) records explicitly approved new-only PG16/pgvector/Redis infrastructure, independent generated credentials, private ACLs/new volumes/Internal=true network, no host ports and restart=no. Guarded migrations reach head 0006; two generated owners/shops are AI-paused. All 296 selected backend tests pass in Linux containers, including real Redis/mock-backed ARQ crash recovery. Application fixtures and regression schemas are separate new databases; no existing/legacy database was overwritten. Final original-container/volume/network/native/WSL preservation passes with all five legacy services stopped. No source/business/security rule was altered to pass tests.

This satisfies the Step 2G proposed independent setup scope and enables a separately authorized development track without waiting for legacy access. It does not authorize Batch 7 or reopen protected original-data backup/rotation/schema/deployment gates. The original remains potentially sensitive/offline; unencrypted synthetic storage is not legacy recovery storage. Keep new services private/restart=no and the completed runner exited. Review the report before future test-only rebuilds or targeted disposable cleanup; never run its one-shot initializers against populated fixtures or default Compose/root.env. Real credential recovery and original backup remain separate authorized scopes, unchanged by this result.

## Step 2G sensitivity and parallel development recommendation - 2026-11-10

[SECURITY_RECOVERY_STEP_2G.md](SECURITY_RECOVERY_STEP_2G.md) classifies original legacy data as **Potentially sensitive or mixed data** because no exclusive synthetic provenance is evidenced. Documentary/source-history assessment only; no runtime/data access. Recommend separately approving a fresh isolated synthetic test environment/current guarded migrations, without root-env/legacy-data/secret/queue reuse. This independent path does not need the legacy backup first. Protected original backup/restore remains a gate before original database/account/schema changes or cutover; no storage requirement is bypassed. Original retention and separate real credential recovery remain necessary. No setup or Batch 7 has started, and source-only review is not fresh preservation verification.

## Step 2F sizing completed - 2026-11-10

[SECURITY_RECOVERY_STEP_2F.md](SECURITY_RECOVERY_STEP_2F.md) records completed user-approved metadata-only PG source measurement after explicit maintenance-window confirmation. One exact-image non-root source-RO/no-copy helper ran and was removed; no database/file-content access or copy. Apparent/allocated bytes are 66,877,072 / 66,957,312; no detected symlinks, external filesystem dependencies or metadata changes. Originals, volumes, native services and WSL remain preserved/offline as applicable. Planning allowance is 32 GiB free under unchanged Step 2E floor. Measurement approval is satisfied; next scope is exact encrypted storage/private directory/key/VHD/ext4/synthetic-integration preparation. This does not open backup/rotation/migration/deployment gates or certify unread configuration/byte integrity.

## Step 2E storage recommendation - 2026-11-10

[SECURITY_RECOVERY_STEP_2E.md](SECURITY_RECOVERY_STEP_2E.md) completes read-only attached/registered storage inventory, finding no verified encrypted destination. C: remains unencrypted; no external/secondary disk exists in the returned inventory. Windows Home cannot be treated as manual BitLocker provisioning support. Recommend dedicated Home-compatible encrypted external storage plus a new ext4 VHDX, with an empty integration test before data. First obtain narrowly scoped source-RO metadata-only sizing approval; no source file contents/mounts were accessed by Step 2E. Then review exact-device private storage/key/ACL/VHD preparation. No host encryption, Docker relocation, settings/service/permission change or backup occurred. Existing backup approval remains conditional, and originals stay offline.

## Step 2D execution gate update - 2026-11-10

[SECURITY_RECOVERY_STEP_2D.md](SECURITY_RECOVERY_STEP_2D.md) records conditional approval for offline source-RO clone/logical backup/restore, stopped before any volume access. Source/offline/preservation gates pass; C:/Docker backing storage reports no BitLocker encryption/protection, no private encrypted working destination is verified, capacity adequacy is unknown and Docker API access/exclusivity remain incomplete. No destination, mount, helper, clone, archive or restore was created. Approval for the unchanged Step 2D work remains conditional, not absent; do not request it again merely due to this stop. Any host encryption/storage relocation/access-policy change needs separate scope. Keep originals offline and defer rotation/reset/migration until recoverable-copy controls are satisfied.

## Step 2C completed update - 2026-11-10

[SECURITY_RECOVERY_STEP_2C.md](SECURITY_RECOVERY_STEP_2C.md) records explicit approval and completed exact-container data shutdown. Both approved IDs received restart=no before Redis SIGTERM/final RDB persistence, then PG SIGINT/normal shutdown checkpoint; exited 0, no forced kill. Both data volumes, all original containers/network, native services, WSL and unrelated projects are preserved. No active target-volume user or data endpoint remains; native 5432 still listens and global exposure is not certified safe. All five legacy TokoAI containers must remain stopped. Next: obtain new protected-storage/offline RO-copy/clone/recovery-container scope before backup; no backup, volume-file read/mount, rotation, migration, restart or deployment occurred. Earlier shutdown-approval requirements below are historical and satisfied only for the completed Step 2C scope.

## Step 2B assessment update - 2026-11-10

[SECURITY_RECOVERY_STEP_2B.md](SECURITY_RECOVERY_STEP_2B.md) evaluates stopping only the exact TokoAI PG/Redis containers instead of changing shared firewall/WSL scope. Snapshot consumer/transaction/persistence evidence supports a controlled stop, but both remain running/restart=always; no action was authorized by this assessment. Their one-second stop limits must be overridden without forced-kill fallback. Next approval should cover only restart=no, clean Redis persistence/normal PG fast shutdown and preservation/endpoint verification, then stop. Prefer later offline original-volume RO copying and isolated recovery on a clone; new volume/copy/container operations need explicit scope. No backup, volume-file read, restart, rotation or migration occurred. Earlier firewall-only recovery prerequisites are superseded by this proposed exact-container alternative, not by completed protection.

## Step 2A execution update - 2026-11-10

[SECURITY_RECOVERY_STEP_2A.md](SECURITY_RECOVERY_STEP_2A.md) records the approved network-containment attempt. UAC administrator read-only inspection resolved the earlier firewall access gap, but current host 5432 ownership conflicts with prior evidence and shared WSL/HNS paths are not sufficiently scoped. No rule was changed under the user's explicit conflict stop. App containment and data/native-service preservation pass; exposure protection and the backup gate remain unresolved. No backup, rotation, migration, restart, deployment or Batch 7 work occurred. Approval-needed language below is historical: targeted Step 2A protection was approved conditionally, but not applied because its safety gate failed.

## Step 2 execution update - 2026-11-10

[SECURITY_RECOVERY_STEP_2.md](SECURITY_RECOVERY_STEP_2.md) records the user-authorized backup attempt's preflight/exposure gate. Work stopped before backup because immediate beyond-host exposure is suspected from wildcard data bindings, active Public Wi-Fi and an enabled broad Public Docker TCP Allow rule, with the known DB credential still unrotated. Firewall enumeration also returned partial AccessDenied. No archive, restore resource, network rule or runtime change was made. Step 1 containment is intact. Approve only a reviewed narrow restriction before proceeding; the already approved same-target backup/rehearsal can resume after protection and storage gates pass. Do not rotate/migrate/restart/deploy or start Batch 7 under this update.

2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint `2e3cf17`.
This document records the narrowly approved **local containment only**. It is not
approval for credential rotation, database writes/migration, replacement deployment
or Batch 7 development.

## Completed containment

At approximately **20:06:31 Bangkok time**, the three confirmed legacy application
containers had exited with code 0. Read-only verification at approximately 20:10
confirmed they remained stopped and their Docker restart policies were disabled.

| Compose service / container | ID prefix | Before | After | Restart policy |
|---|---|---|---|---|
| backend / `tokoai_backend` | `e3dbd5d7f858` | Running | Exited, code 0 | always -> **no** |
| worker / `tokoai_worker` | `302cc1ecc1bd` | Running | Exited, code 0 | always -> **no** |
| frontend / `tokoai_frontend` | `c54a05952011` | Running | Exited, code 0 | always -> **no** |
| postgres / `tokoai_db` | `3e601f380833` | Running | **Still running** | always, unchanged |
| redis / `tokoai_redis` | `fa8c5109f95e` | Running | **Still running** | always, unchanged |

Full immutable IDs used for targeting:

```text
tokoai_backend  e3dbd5d7f858ed498609293776d461eb2a40dd930d200ee9b49411f226862b8b
tokoai_worker   302cc1ecc1bd43fc942d8f6cef8fee17c0ff1bdefe3b9a7d91f22f299252be54
tokoai_frontend c54a059520113d69bdda781645ce2fd09b13c66315d2478122cc31f4e53a8871
tokoai_db       3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857
tokoai_redis    fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95
```

### Target ownership, dependencies and method

- Docker context `desktop-linux` was verified as a local socket. All five IDs,
  creation times, names, `com.docker.compose.project=tokoai`, service labels and
  Compose working-directory ownership matched the previously assessed workspace.
  This identifies the approved project; Docker labels do not attest a human owner.
- All use `tokoai_default`. Backend/worker depend on postgres and redis;
  frontend depends on backend. No links/volumes-from, automatic removal, shared
  container PID namespace or external-orchestrator labels complicated stopping
  these exact application containers. The three app containers have no mounts.
- The frontend was included because it served the legacy application and could
  direct browsers to the unsafe API; it was stopped under the explicit approval.
- Only the three app IDs received `docker update --restart=no`. That setting was
  verified before any signal. PostgreSQL/Redis policies were not altered.
- Their configured Docker stop timeout was only one second. Instead of invoking
  that forced-kill deadline, each received its verified **SIGTERM** through the
  Docker signal API (`docker kill --signal=SIGTERM`), then was observed for exit.
  No SIGKILL, forced-stop fallback or restart was used. Backend/frontend waits
  were bounded at 45/30 seconds and the worker at 330 seconds; all exited promptly.
- Exact IDs were used instead of applying today's Compose definition to the old
  project. No compose up/down, rebuild, container/volume removal, prune, seed,
  recreation or migration was run.

Docker-native automatic restart is now disabled for the three application
containers, including after a daemon restart. A later explicit docker start,
Compose operation or external operator can still reactivate/recreate them;
this change is not an immutable access-control rule. Do not restart these images.
The Docker daemon was not restarted to test this, since doing so would affect
preserved/unrelated services.

## Verification and preservation

| Check | Evidence/result |
|---|---|
| Applications stopped | All three retained, Status=exited, Running=false, exit code 0, OOMKilled=false, restart count 0 |
| Automatic restart | Name=no, MaximumRetryCount=0 on each app; persistent configuration rechecked |
| Application listeners | OS listening-port metadata showed no listener on 3000 or 8000; no HTTP/authentication probe was sent |
| Data services | PostgreSQL and Redis container IDs, running state, original start time/PID, restart policies and other captured metadata unchanged |
| Named volumes | `tokoai_postgres_data` and `tokoai_redis_data` remain present with the same creation/driver/ownership metadata and the same container mounts; neither was unmounted, removed or recreated |
| Other Docker projects | All **13 unrelated containers** retained identical normalized configuration and runtime state. They were stopped before and remain stopped; none was targeted |
| Native Windows services | postgresql-x64-17 and pgagent-pg17 remain Running/Auto with their original process IDs; com.docker.service remains Stopped/Manual. No Windows service-control command was issued |
| Credential configuration | Before/after Docker environment arrays matched for all five TokoAI containers, compared in memory without printing/storing their values |
| Data/account operations | No SQL, Redis data command, account reset, credential rotation, payment/webhook/authentication/model/provider call or migration was performed in this step |
| Evidence | All containers, writable layers, existing logs and volumes retained. Only safe metadata was exported; private application logs/customer content were not read |

An initial comparison flagged two unrelated containers because Docker returned
the same mount entries in different array order. Field-level review showed no
runtime change. Comparing mounts by stable destination/type/name resolved the
flag; no action was taken on either container. The original flag and its final
resolution are retained in the local evidence.

This verifies infrastructure preservation and the absence of database/account
mutation commands from the containment operation. It is **not** a byte-for-byte
or row-level database integrity attestation. No customer rows, hashes, queue
payloads or database contents were opened for comparison. Previously in-flight
legacy operations may have uncertain outcomes; clean process exit alone does
not prove every business operation completed. Review them before recovery, and
never automatically replay old jobs or infer payment/delivery from shutdown.

Sanitized local evidence is retained under ignored `.venv/security-containment-*`:
initial/apply-before/after/final snapshots, action records, normalized verification,
Windows-service snapshots and OS-listener metadata. It contains no raw Docker
environment/credential values. This evidence was not committed or published.

## What remains affected

[CREDENTIAL_EXPOSURE_ASSESSMENT.md](CREDENTIAL_EXPOSURE_ASSESSMENT.md) remains the
source for pre-containment evidence:

- Persistent local PostgreSQL still has the previously confirmed historical
  password on a superuser-capable application role. **It was not rotated.**
- PostgreSQL/Redis retain their existing host bindings and security configuration.
  Direct data-service exposure remains; application containment is not complete
  incident closure. Any proposed network restriction must distinguish Docker's
  bindings from unrelated native PostgreSQL sharing port 5432.
- The database has 11 public base tables, no Alembic version table and no seller
  token_version/automation_version columns. No new database check was performed
  in this containment step; these are the preceding read-only findings.
- Stopped images still contain old signing defaults, old simulator code and
  configured provider credentials. Retention preserves evidence, not trust.
- Native PostgreSQL ownership/use, protected CI secret stores, staging/production,
  remote/provider state and actual seeded administrator validity remain unknown.
  No production/remote environment was contained by this local action.
- Working-tree simulator/auth/tenant/payment/inventory/policy/durable messaging/
  fulfillment safeguards remain unchanged. They are not permission to point
  hardened code at the unreviewed legacy schema or enable providers.

## Future recovery actions: separate approval required

Everything below is **prepared, not performed**. Approval for Step 1 does not
authorize these account/data/deployment changes. Use
[GIT_SECURITY_REMEDIATION.md](GIT_SECURITY_REMEDIATION.md) and
[OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md) for the detailed operator controls.

### 1. Confirm environment/accountability and protect access

Obtain a named owner and scoped approval for the local Docker database and any
native/staging/production environment separately. Record exact targets and
operator verification without credential values/customer records. Assess direct
DB/Redis exposure and propose narrowly scoped access restrictions; do not apply
a broad host-port rule that disrupts unrelated Windows PostgreSQL or projects.
Keep legacy application containers stopped and restart-disabled throughout.

### 2. Back up safely and rehearse recovery

Approve an exact database/volume backup scope and a restricted destination outside
public/build contexts. Create a transaction-consistent PostgreSQL custom-format
logical backup with matching client tools, protected manifests and encrypted
storage; require exclusive filenames and verify platform ACLs. Capture needed
extension/version/role-grant/configuration metadata without publishing passwords
or role password hashes. Preserve Redis/evidence according to an approved plan;
do not clear queues, copy active database files as a substitute for a consistent
backup, or assume legacy Redis markers prove business completion.

Restore only a trusted archive into a **new explicitly disposable local database**
with the matching pgvector/server prerequisites. Keep it isolated from real
providers, workers and credentials. Verify schema/constraints/indexes and privately
reconcile inventory/order/payment/control totals using approved aggregate checks.
Rehearse rollback/recovery, measure timing and retain the original DB/volumes.
No restore may overwrite the application database, stamp an unknown schema,
revive old credentials/sessions or automatically send/replay uncertain work.

The existing backup/restore helpers are references, not permission to execute
them against real data. Their test-only guards do not turn a merchant-data dump
into a harmless fixture. Backup generation, private-data handling and disposable
restore verification require explicit approval.

### 3. Rotate the database-role credential

After the target/backup controls are agreed, approve rotation of the exact role
referenced by the legacy backend/worker DATABASE_URL. The earlier active-default
authentication is the basis for requiring this; no new credential was generated.
Use a secrets-managed/masked operator procedure, never a password in CLI arguments,
SQL literals, reports or shell history. Update every approved consumer/secret
source. Editing POSTGRES_PASSWORD does not rotate an existing persistent role.
Review least privilege and separation of application versus migration roles;
creating roles/grants or changing ownership is a separately reviewed DB change.
Do not reactivate old applications merely to test the new password.

### 4. Replace JWT signing material and invalidate sessions

Approve a fresh cryptographically random key in the actual secret manager/file
sources for all future API/worker instances. Never reuse a historical key or add
old-key grace acceptance. Retire stale processes and sessions across every affected
environment. The legacy schema lacks session/automation version columns: do not
blindly run current version-increment procedures before approved reconciliation.
After alignment, invalidate affected token_version/automation_version values under
reviewed lock order and reconcile stale queued effects. Verify fresh login and
old-token/cookie/CSRF rejection without logging tokens or restoring localStorage
authentication. No JWT or session/account change was made in Step 1.

### 5. Inventory administrators and reset affected passwords

Approve a restricted read-only account inventory first; the metadata assessment
did not read account rows or establish whether old seeded administrators exist.
Verify exact immutable account UUIDs, ownership, role/admin and suspension flags.
Reset affected seeded/reused credentials through the existing validated bcrypt
path with protected input, binding only the approved account and preserving
permissions/suspension. Revoke sessions/automation versions after schema alignment.
Do not test historical passwords against the live API, export hashes/customer
records, elevate accounts, or run create/seed/recreation scripts as a reset tool.
Record operator/time/target/outcome in restricted incident evidence, not secrets.

### 6. Review TikTok/Gemini and other credential custody

The old backend/worker carried configured TikTok app/access and Gemini credentials.
An authorized owner must inventory provider registrations, validity and potential
reuse/exposure, revoke/rotate where affected or unverified, and update approved
secret stores. Provider-specific signing/OAuth procedures need the exact verified
product contract. Do not invent a regeneration endpoint, make live verification
calls, settle from receipt OCR, or enable unsupported bank/carrier/messaging
adapters. Unknown external environments require separate access/approval.

The assessment also found that current-source HMAC validation accepts two known
historical defaults if explicitly configured. A separate approved code fix and
value-safe regressions are required; that gap was not silently patched here.

### 7. Reconcile the legacy schema through reviewed migrations

Inventory actual schema/data lineage against supported frozen migrations and
current ORM contracts using the approved restored copy. Determine a reviewed
path to head `20261109_0006` and validate real base/head/incremental upgrades and
transactional failure behavior. Do not infer revision from table count, stamp
head, recreate tables, merge/delete tenants, guess channels, round financial
history or discard old source/evidence fields. One shop per owner remains policy;
legacy conflicts require explicit owner decisions, not automatic merges.

Payment evidence, exact reservations/stock restoration, tenant/channel identities,
nullable UUID CRM links, integer Order.user_id, composite FKs and all session/
policy/fulfillment/outbox guards must survive. Unknown shipping, receipt and
pre-ledger effects remain quarantined/reviewed. Applying migrations to this
persistent local DB, staging or production requires explicit approval.

### 8. Replace application containers with hardened code

Only after approved backup/rotation/reconciliation and reviewed test evidence:
build reproducible hardened images using the verified runtime/lockfiles; first
validate them in a fresh isolated test project. Re-check the official patched
Node release status rather than inventing a version. Review non-root/read-only
runtime, secret mounts, private persistent media, authenticated Redis, least
privilege, dependency readiness and adequate worker shutdown grace.

A reviewed cutover must use the correct database/media volumes and current
signing/provider controls. Saved/accepted does not mean delivered; DisabledAdapter
and carrier boundaries remain unconditional until separately approved verified
contracts/sandbox evidence. Do not restart/rebuild the retained legacy stack,
let Compose recreate old evidence implicitly, or reuse compromised configuration.
Deletion of old containers/images/evidence and any deployment are future approval
decisions, not part of this step.

### 9. Verify before resuming development

- Run isolated authentication/authorization/tenant/CSRF/session-revocation and
  historical-credential-rejection regressions, including the simulator and the
  separately approved webhook configuration fix.
- Run full backend tests and real PostgreSQL migration/concurrent checkout,
  cancellation, settlement, fulfillment and tenant-isolation cases on the
  explicitly disposable environment. Verify backups/restores without data loss
  or revived sessions. No real payment/provider request is test evidence.
- Run real Redis limiter/debounce/durable recovery and ARQ crash/lease/outbox tests.
  Reconcile legacy raw jobs/effects; do not replay them to make tests pass.
- Run TypeScript, lint, frontend regressions, private-media/session browser checks,
  production build, full dependency audits and available container/readiness/
  shutdown/restart validation. Keep failed/skipped/unverified checks explicit.
- Obtain restricted rotation/account/provider completion attestations and a
  reviewed rollback plan. Production/staging approval is distinct from permission
  to resume isolated Batch 7 development.

Application suites were not rerun merely to validate container lifecycle changes;
this step's evidence is exact-target/control/state/volume/service verification,
not a new passing application or production-readiness claim. Previous test
results remain dated evidence in the linked reports.

## Next proposed approval and stop point

**Completed:** only the three application restart-policy changes, SIGTERM shutdowns
and read-only verification/documentation above.

**Recommended next approval:** Step 2 scoped protection of remaining DB/Redis
access and a confidential consistent backup plus disposable restoration rehearsal,
followed by an explicitly approved DB-role rotation and schema/account recovery
plan. No real backup, role/password/key rotation, account inventory/reset,
migration, provider call, replacement deployment or Batch 7 work is authorized
by this document or was performed here.

Stop after reporting. Keep `feature/v7-development` and its existing commits and
pending remediation changes intact. No commit, push, merge, Git history rewrite
or production deployment occurred.
