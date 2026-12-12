# Production operations and disposable rehearsal

## Batch 7 source-only operating boundary ? 2026-11-19

Batch 6 remains **PAUSED, 13 PASS / 14 BLOCKED**; historical dated sections below are not current approval. No original data, Docker resources, providers, Git history or deployment were changed. Review [Batch 7 report](../development/batch7-report.md) before adopting head0007; readiness now requires that source head, but no merchant migration is authorized.

Provision MESSAGING_CREDENTIAL_KEYS as a secret JSON key-ID map to URL-safe base64 encodings of exactly 32 independent CSPRNG bytes; set MESSAGING_ACTIVE_KEY to an existing key ID. Do not reuse JWT, provider or metrics secrets. Settings accept service-mounted secrets through TOKOAI_SECRETS_DIR. Empty/malformed/missing rings fail closed. Keep keys in independently encrypted, access-controlled recovery storage together with encrypted DB/media backups. A DB dump alone cannot recover channel credentials or encrypted attachment locators.

To stage key rotation, add a new key ID and select it for new writes while retaining all old IDs. Do not retire an old key until a separately reviewed re-encryption/recovery procedure covers every retained credential and attachment. Automatic key retirement/re-encryption is not implemented. The channel credentials endpoint replaces a provider token for the same account, disables ingress and pauses work; operator-reviewed sandbox revalidation is required. Identity mismatch must never be repaired by copying credentials or changing tenant/account IDs.

For a shared Meta app, configure META_WEBHOOK_APP_SECRET and META_WEBHOOK_VERIFY_TOKEN in the server secret store, then choose platform mode. Merchant mode stores each app's secret/verifier encrypted. Domain/TLS, app identity, approved scopes, eligible accounts and subscriptions must be reviewed before any sandbox callback registration. Do not register a webhook during routine testing. No public endpoint enables ingress; live sending is unconditionally disabled. Do not add an enable flag as a cutover shortcut.

Disconnect is local: credentials are removed, ingress stops, conversation epochs advance and pending sends are blocked. Audit/history and confirmed account reservations remain. The owner must separately remove subscriptions/revoke permissions or regenerate bot tokens in the provider console. No remote revocation claim is made.

Media is private. Approve exact provider CDN hosts in MEDIA_ALLOWED_HOSTS only after checking the actual sandbox delivery contract; arbitrary hosts, redirects and private/reserved DNS addresses are rejected. Images are sanitized JPEG/PNG/WebP ?5 MiB; audio has MIME/magic and ?10 MiB bounds. Unsupported/multiple media hands off before model quota. Cached files are tenant-authorized on every read and sender deletion prevents later downloads. No media retention/purge policy was silently introduced.

Review unknown generation/submission outcomes and old edited/deleted input without resending/replaying business effects. Provider acceptance is not delivery. Standard Meta 24-hour replies only; ad/human-agent exceptions are not assumed. Telegram has no delivery/read receipts in this Bot API integration. Receipt recovery updates projections only, including for paused shops; it never sends or generates.

The separate batch7-ci-alpine-adoption.patch targets current head0007 and preserves the Batch 6 proposal files. Its hunk contexts/Python syntax were checked without Git; Docker/hosted execution remains unverified. Do not reuse cached head0006 image/build evidence for this changed application. Original migration, restoration/cutover, production operations and hosted CI still require the pre-existing review/approval gates.

## Batch 6 one-shot acceptance package — 2026-11-16

[Finalization package](../development/batch6-one-shot-finalization.md), [machine gates](../development/batch6-acceptance.json) and [current sanitized evidence](../development/batch6-verification.json) supersede earlier resume points. Batch6 is **PARTIAL:11 PASS/1 FAIL/15 BLOCKED mandatory gates**; roadmap Batch7 remains unstarted. Baseline feature/v7-development/2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab unchanged; existing dirty work preserved.

Today all five original containers are stopped/restart=no, unlike November13's running-data observation. All112 pre-existing container metadata records, original images/volumes/network and prior volumes/networks preserved. Two older unrelated Docera image IDs became unavailable while replacement Docera images appeared; whole-host image preservation is unverified and no repair/deletion was attempted. Five new inactive parser containers/two tool images/one guard-rejected anonymous volume retained;117 containers/65 images/69 volumes/26 networks. No original data access, credentials/network change, app migration, commit/push/deploy or cleanup. Free40.69→36.94GiB; next10GiB full build would violate30GiB projected reserve.

Current165 focused tests pass/no skips; Nginx syntax and Prometheus config/rules/three fixture groups pass in nonroot/read-only/networknone containers; current/proposed Compose isolation and missing-limit rejection pass. Offline locks/scoped Ruff/pip/workflow/actionlint and100-package Python/full npm audits pass/zero. Existing509 Alpine/519 unique/93 Redis/157 host and28 frontend/nine browser evidence is retained, not rerun;75 application/migration files/requirements/recipe still match the cached Alpine image. New paired musl/glibc/native CI patch is prepared, not built/adopted/hosted.

PG16.15 fixture/client pin remains a FAIL despite newly advertised16.16 image metadata; extension/index/scan/migration/restore validation is pending. Redis MEDIUM/license/capacity/permissions/7→8 compatibility, production runtime adoption, original encrypted roles/media/restore and rotations, effective containment, real TLS/receivers/off-site/PITR/load/hosted CI/rollout remain open. Read the concrete release/recovery/network/credential procedures before action; all proposals are unapplied. Actual controls and provider-disabled/manual-business safeguards remain unchanged.

## Verified Redis8 synthetic recovery; production adoption still gated — 2026-11-13

[Redis remediation report](../development/batch6-redis-remediation.md) and [sanitized identities](../development/batch6-redis-resources.json) supersede the earlier Redis replay blocker. Use only fresh labeled fixtures: `scripts/ci/redis_replay.py --case fixed` requires explicit APP_ENV=test/TOKOAI_SYNTHETIC_ONLY=1, cached reviewed images,2GiB incremental allowance plus30GiB free reserve, no host ports and no original data. The canonical synthetic harness invokes the gate with its own built immutable backend. Baseline mode intentionally reproduces failure on a NEW isolated7.4.12 volume; never point it at an existing queue. Resources/evidence are retained and normally stopped; no cleanup is implicit.

Current CI pin is official8.4.8/amd6435b3979c…, core-only direct redis-server UID999:GID1000, read-only/cap-drop/no-new-privileges, AOF/everysec and explicit hashed named ACL. Default reset/off has no permissions; never broaden it. External module autoload is bypassed; built-in VectorSets remains but app commands are denied. Transaction and queue metadata must survive BEFORE worker start; missing jobs/AOF ACL replay errors fail the gate. Resume refuses changing Redis image or test scope on retained volumes. Integration defaults to full suite; --test-selection redis is explicitly recorded as93 targeted tests.

Fresh CI overlay/guards passed Compose rendering; production docker-compose.yml/ops/redis.conf remain unchanged. `docs/development/redis-production-adoption.patch` is unapplied and passes git apply --check only. Approval checklist: deployment license/amd64, owner-reviewed load limits (test64MiB/noeviction,128MiB container), data UID/secret permissions, encrypted backup/restore, AOF/RDB/module compatibility, fresh secrets and independent rollback data. Same RDB format12 is not downgrade approval. Do not attach old volumes/replay uncertain jobs or silently switch production pins.

Final93 app/2 client/157 overlapping host checks and complete18-table synthetic restore pass; Redis image retains1 MEDIUM zlib CVE-2026-4738,0 HIGH/CRITICAL/secrets. No hosted CI/PITR/off-site/live alert/TLS proof. Original PG/Redis remain already running/restart=no; apps stopped. No original data access/rotation/network changes. Address their separate exposure and protected-backup gates before real adoption. Keep all new retained evidence, including failed baseline/helpers; authorized cleanup must name exact owned resources.

## Redis replay stop gate and migrated recovery evidence - 2026-11-13

[Integration/adoption report](../development/batch6-integration-adoption.md) verifies fresh head0006/18-table synthetic migrations, business/concurrency tests, actual worker/readiness and complete custom-format synthetic restore. It also records **B6-REDIS-REPLAY**: restricted-default-user Redis AOF transaction replay loses pending ARQ/native MULTI writes after normal restart, despite healthy PING/individual SET persistence. Production/legacy data was not checked and must not be assumed affected or safe from these fixtures alone.

Do not accept a restart rehearsal unless both scalar and transactional queue-like markers survive. `scripts/ci/runtime_probe.py` now enforces both. Treat AOF-loading-client/EXEC/NOPERM startup errors as a stop/cutover blocker; provision log collection/alerts separately. Never enable default access, broaden ACL or disable/rewrite AOF to turn the gate green. PostgreSQL ledgers remain authority; recovery must preserve ambiguous-effect review and never replay raw old jobs or settle from OCR.

`scripts/ci/integration.py` reuses exact reviewed cached images, private owned new resources and existing bootstrap/tests. No Docker socket/provider secrets/data host ports or installs. Alpine runs509 application tests; glibc client runner preserves both PG16 executable tests. Source provenance/budget/current ownership/atomic state and safe bounded evidence extraction are checked. Resume stages require private matching state and prior successful evidence; independent backup/client continuation after failure still exits1. Never substitute original volumes or default environment files. Do not blindly resume retained fixtures from a later task without reviewed scope.

Retained synthetic evidence `.venv/tokoai-ci-j7n2qimh/` includes an18-table archive/manifest and full restore/negative tenant/worker checks. All18 task containers stopped/restart=no; resources retained. Archive is generated synthetic data only, not legacy encrypted backup/PITR/off-site approval. No real credentials changed. Next: separately approved supported Redis fix evaluation and Alpine/CI adoption, then operational/legacy recovery gates. Hosted CI/TLS/receivers remain unverified.

## Batch6 finalization operator handoff - 2026-11-13

[Finalization report](../development/batch6-finalization.md) supersedes earlier pending patched-runtime/candidate verification: isolated Node24.22.3 and clean exact Alpine/backend and frontend candidates are verified, but not promoted. Do not run default Compose/root.env or restart legacy apps. Original PG/Redis are already running/restart=no after owner recovery; their exposure/credential/encrypted-backup gates remain unresolved. All previous resources/evidence retained; no cleanup authorized.

New evaluation tools: `candidate_build.py` requires reviewed incremental storage budget (>=30GiB projected free, monitored buffer), unique candidate tags, source allowlist and no concurrent builds. `candidate_scan.py` validates private state/labels/exact image and retains archive/scanner/cache/report; clears ambient Trivy policy/token overrides and keeps all severity/secret findings. `frontend_artifact.py` verifies frozen test-only app provenance; `frontend_probe.py` tests private networknone runtime. Never deploy this frozen test artifact.

`APP_ENV=test TOKOAI_SYNTHETIC_ONLY=1` with `scripts/ci/infra_only.py --image <reviewed immutable candidate ID>` creates fresh private synthetic resources only; no host ports or migrations. It retains/stops its own containers normally, checks real PG/Redis/ARQ/native/API absent-schema guards and an **empty-database** backup/restore, not full application recovery. Review storage/source and exact candidate ownership first; do not blindly rerun or substitute original volumes. Final evidence is `.venv/tokoai-ci-l40hpi62`; all newly created resources are stopped/restart=no.

`app.ops.backup` requires explicit PostgreSQL host/database/user, accepts only reviewed TLS query options, clears inherited PG variables, refuses preexisting manifest/archive and bounds tools to one hour by default (max24h). Unsupported options fail before effects; use reviewed explicit DSNs. Restores require custom-format manifest and disposable target. Original sensitive backups still require separate encrypted-storage/exclusive-control approval. Live alert delivery/TLS/off-site retention/PITR/full18-table restore remain unverified. No migrations, promotion, deletion or legacy rotation is authorized by this handoff.

## Overnight recovery evidence and source safeguards - 2026-11-13

[overnight-progress.md](../development/overnight-progress.md) supersedes S2's unresponsive-engine status: Engine29.9.3 responds and41 retained containers remain. Original PG/Redis were already running when this session began, with wildcard published bindings and restart=no; three legacy apps stay stopped. No data/queue query or runtime change occurred. Legacy exposure, encrypted-backup/credential/schema gates are open; obtain scoped containment/recovery approval rather than testing against these services. Redis PING/database contents were not independently verified.

Runtime prepare/build/all now enforce30GiB free, including saved-state entry; other non-stop phases retain12GiB and normal stop remains available at low capacity. Saved state must be runtime-state.json in its matching private .venv root with an exact generated project and private secrets path. Current role IDs, labels and mounts are verified before any signal; stale missing-role IDs are removed. Read-only secret binds and the exact private Redis config are allowed, never general host binds.

State replacement is atomic; allocation failure preserves the last state file. Shutdown performs no state allocation before signals, including explicit stop at zero free space. Start/resume/recovery require all images already local and explicitly prohibit implicit build/pull. Data-image acquisition is confined to the30GiB explicit build phase, with another capacity check before app builds. Real rebuild/restart validation remains pending; local Compose help confirms the options exist.

Scans verify every application container before downloads/exports, reserve12GiB plus twice each image's reported size, and retain logs/reports in a new `image-scan-*` directory under that rehearsal root. Only newly created temporary tar exports are removed. An existing official archive may be supplied with `--scanner-archive`; pinned SHA256 and size checks still apply. Each run retains its scanner/cache/evidence, so account for this storage before retries. Do not prune earlier evidence. Scanner image config IDs and Docker manifest IDs are recorded separately; none of these changes suppress HIGH/CRITICAL/secrets or establish a clean image.

Node source requires24.22.3/npm11.19.1, with verified immutable official Alpine image pin. Actual download/build/revalidation remains pending; historical24.22.2 passes are not patched-runtime acceptance. Python base changes remain unadopted until native codec/linker/database-client checks and real synthetic tests pass on a newly authorized candidate. This overnight scope authorizes no builds, migration, service start/stop, cleanup, production/provider cutover or Git write.

## Batch 7C-S2 readiness hold - 2026-11-12

[BATCH_7C_S2_READINESS.md](BATCH_7C_S2_READINESS.md) supersedes S1's capacity measurement: owner game removal leaves about64.7GiB free on C:, passing the required30GiB full-build gate. Docker Desktop process presence still does not establish engine health; elevated local server/resource queries time out after15s. Current original stopped/no-restart/volume-consumer and synthetic/unrelated preservation gates remain unverified. No build or service start is authorized by this readiness result. Keep all resources/evidence; diagnose Docker read-only before proposing any separately scoped recovery action. Remeasure30GiB and compare exact immutable IDs, volumes, mounts, networks and retained images once the engine responds. Existing lower code floors do not replace the30GiB full-build requirement.

## Storage incident diagnosis and hold - 2026-11-11

[BATCH_7C_STORAGE_DIAGNOSIS.md](BATCH_7C_STORAGE_DIAGNOSIS.md) is diagnostic-only. No prune/delete/restart/compaction was authorized or performed. Current ~20GiB free follows owner cleanup, whose exact paths need review; Docker remains unresponsive. Do not infer current original-container/volume preservation from historical snapshots or VHD presence. Reverify engine, immutable IDs/stopped/no-restart, volume identities/no active consumer and all protected evidence before resumed validation. Never delete/compact/relocate the mixed Docker VHD or Windows page/hibernation/WSL files to obtain space under this scope.

Maintain existing12GiB runtime and10GiB synthetic gates; recommend >=30GiB available on the actual backing volume for full validation, sequential heavy jobs and a stop threshold before12GiB. This is a conservative capacity recommendation, not a completed peak benchmark or approval to resume. Proposed generated-cache cleanup totals only~0.5GiB and requires separate exact-path approval; it cannot supply adequate headroom alone. Additional capacity/disposable build storage is preferable to guessing at shared/protected resources.

## Batch 7B isolated runtime rehearsal (2026-11-11)

Read [BATCH_7B_REPORT.md](BATCH_7B_REPORT.md). Only after preservation preflight, use APP_ENV=test and TOKOAI_SYNTHETIC_ONLY=1 with Python3.12 `scripts/ci/runtime.py --context desktop-linux` locally (omit context on hosted Linux). It creates a unique private context/project/secrets/network/volumes, publishes no ports, verifies empty migration and real synthetic API/persistence flows, then stops its own services using normal signals with no automatic SIGKILL. Never select an original/Step2H/7A project or env. `--state <private runtime-state.json>` and explicit phases address only this harness's generated project; resume skips initialization. Retain exact IDs/private evidence and stop for ambiguous ownership. Do not use compose down -v or global prune.

CI invokes `sh scripts/compose_rehearsal.sh --scan`; the required image gate currently fails on backend/worker HIGH findings. Raw scan/fixture logs stay private and are never uploaded; sanitized inventory is in project context. Originals remain offline/no-restart, encrypted backup and legacy rotation still gated. Node24.22.2 is pending its announced patch. Existing production runbooks are procedures, not evidence of provisioned/verified infrastructure or permission to deploy. Next Git operations require separate approval.

## Batch 7A CI and synthetic runtime boundary (2026-11-11)

[BATCH_7A_REPORT.md](BATCH_7A_REPORT.md) records approved new-only CI/locking work, not legacy recovery or deployment. scripts/ci/synthetic.py uses fresh labeled resources, protected per-run configuration/evidence, an internal network/no data host ports/restart=no and current-role/provider-disabled tests. Each run checks empty identity before reviewed head-0006 migrations, retains separate app/regression databases and generated restore evidence, and normally stops only owned containers. New local data is synthetic-only; unencrypted storage still cannot receive original sensitive data. Docker admins remain trusted. Do not reuse any retained queue/database or old environment for the next run.

The Compose rehearsal remains configured, now with explicit APP_ENV=test/TOKOAI_SYNTHETIC_ONLY=1 guards, a UUID project/fresh secrets, compose.ci.yml Internal=true/restart=no overlay and rendered-plan checks before startup. This plan/shell syntax were verified; full application Compose/Alpine startup and remote CI were not run. Original services remain stopped and were never mounted/accessed. Step2H PG/Redis were found already stopped/exit255 before this batch and remain untouched. Independent private CI volumes/results are retained after normal shutdown; avoid global prune or cleanup against original/Step2H IDs.

Python 3.12 locks/hashes and Node/npm lock enforcement now gate builds; the backend runs its locked /opt/venv. Patched uv0.13.4 is required in project tools; the global old executable is unchanged. All-platform Python/npm audits are zero; no OS/runtime/provider certification is implied. No new schema revision/deployment/rotation occurred. Keep incident backup/rotation/remote uncertainty gates separate; 7B requires new scope/approval.

## Recovery Step 2H: verified independent synthetic infrastructure (2026-11-11)

Read [SECURITY_RECOVERY_STEP_2H.md](SECURITY_RECOVERY_STEP_2H.md) for immutable IDs and retained evidence. Project `tokoai-syn-2h-ffc8fb8016a3` has new PG16/pgvector and Redis volumes, fresh random test configuration, an internal bridge, no published ports and restart=no. Redis/test runners share only the new PG namespace so localhost fixture guards reach neither host/native PG nor legacy services. The non-root read-only/cap-drop runner also denies Python external networking. Private `.venv` artifacts allow only operator/SYSTEM/Administrators; Docker admins remain trusted. C: is still unencrypted: never copy legacy data or real keys into this synthetic-only environment.

`tokoai_synthetic_fixture_test` is migrated to head 0006 with two AI-paused synthetic owners/shops; `tokoai_payment_test` is the separate regression DB with empty public/retained generated schemas. Final 296 selected backend tests, pip check and 103 syntax files pass; real Redis/ARQ mock-backed crash behavior is verified, not live provider/full Compose/frontend readiness. PG/Redis remain running privately, runner exited 0. Do not blindly rerun one-shot empty-gate initializers/test commands, publish ports, attach root.env/default Compose, or use old raw queues. Future approved development needs a reviewed current-source test-only runner and fresh regression fixtures; any cleanup must first verify exact new labels/IDs and exclude originals.

All 18 original containers and original volumes/network/native services/WSL remain unchanged; five legacy services stopped/restart=no. Original backup/storage/credential/schema/provider risks and native wildcard 5432 remain unresolved. No original mount/access/backup/rotation/migration, deployment, Git commit/push or Batch 7 work occurred.

## Recovery Step 2G: preserve unknown legacy; isolate new fixtures (2026-11-10)

Read [SECURITY_RECOVERY_STEP_2G.md](SECURITY_RECOVERY_STEP_2G.md). Treat original as **Potentially sensitive or mixed data**; demo labels, small size and separate synthetic tests do not prove its provenance. Do not mount/query/reseed/delete/start it for classification. Recommended next scope is fresh uniquely isolated synthetic PG16/Redis test setup with clean explicit fixture config/current guarded migrations, no old volumes/queues/root.env/provider keys or retained unknown fixtures. No setup is authorized by this assessment. Legacy backup gates apply to original DB/account/schema recovery, not independent fixture credentials; external real key revocation still needs separate exact-scope approval. Preserve originals offline; no new runtime verification was done here.

## Recovery Step 2F: footprint known; keep originals offline (2026-11-10)

Read [SECURITY_RECOVERY_STEP_2F.md](SECURITY_RECOVERY_STEP_2F.md). One approved read-only metadata helper completed and was removed after owner/label/inactive-state verification. PG volume is about 64 MiB: 66,877,072 apparent / 66,957,312 allocated bytes, no detected link/boundary dependency or scan error. No source file contents/configuration/records were opened or hashed; normal DB entrypoint never ran. All originals remain stopped/restart=no, original volumes/native/WSL preserved. Use the 32 GiB free Step 2E planning floor for now; it is conservative, not measured DB size. Next approve exact encrypted storage/private VHD/ext4/canary preparation, not an exposed source start. No backup/clone/encryption/key rotation or migration has occurred. Byte equality and configuration-contained external paths remain unverified.

## Recovery Step 2E: recommended dedicated external working storage (2026-11-10)

Read [SECURITY_RECOVERY_STEP_2E.md](SECURITY_RECOVERY_STEP_2E.md). No suitable encrypted attached/registered destination was identified; only internal C: plus boot/recovery partitions. Windows Home is verified; do not assume manage-bde presence enables manual To Go provisioning. Prefer new Home-compatible encrypted external storage, ext4 inside a dedicated new VHDX for PG datasets, and protected archive storage. No direct PGDATA-on-NTFS fallback. Verify an empty WSL/Docker bind/durability/private-permission test before source copying; exact integration is unverified. Next proposed approval is only source-RO inode/byte/count measurement, no data-file contents or database startup. No mounts, encryption, ACL/daemon/service changes or backups were performed. Preserve originals and do not bypass conditional Step 2D gates or invent source size from the shared Docker VHD.

## Recovery Step 2D: stopped before source mount (2026-11-10)

Read [SECURITY_RECOVERY_STEP_2D.md](SECURITY_RECOVERY_STEP_2D.md). Offline source/image/preservation gates passed, but administrator inspection reports C: FullyDecrypted/None/Protection Off, and Docker's current data disk is on C:. No encrypted clone/archive/restore destination or actual recovery-directory ACL was established; capacity adequacy and effective Docker API/exclusive control are not verified. No new directory/container/volume/mount/copy/backup/restore was created. Do not treat an encrypted final archive as protection for an unencrypted working clone or restore. Existing same-target Step 2D approval can be used once all gates pass; do not silently enable host encryption, move Docker storage, change memberships/ACLs globally or weaken prerequisites. Originals stay stopped/restart=no; no rotation/reset/schema/deployment/Batch 7 operation is authorized by this gate report.

## Recovery Step 2C: data shutdown complete; keep originals offline (2026-11-10)

Read [SECURITY_RECOVERY_STEP_2C.md](SECURITY_RECOVERY_STEP_2C.md). Exact TokoAI PG/Redis now exited 0/restart=no after approved normal SIGTERM/SIGINT shutdowns with timeout=-1, verified final RDB/checkpoint and retained volumes. Their configured one-second stop limits remain unchanged for any future invocation. All five legacy apps/data containers stay stopped; no automatic rollback to always or Compose/start is authorized. No active target-volume user or data-network endpoint remains; native PostgreSQL 5432 and pgAgent/WSL remain running unchanged. Backup has not run. New offline source-RO copy/private-clone/network=none recovery/storage scope needs approval before any mount/start/copy. Do not alter shared firewall/native services, run repair/reset/migration, rotate credentials or replay queues under the shutdown approval.

## Recovery Step 2B: proposed data-service shutdown, not executed (2026-11-10)

Read [SECURITY_RECOVERY_STEP_2B.md](SECURITY_RECOVERY_STEP_2B.md) before further recovery. Read-only metadata supports stopping the two exact data containers after approval, without shared firewall changes. They still run/restart=always with one-second stop timeouts; do not use a bare/default docker stop. Plan normal Redis SIGTERM/final RDB persistence and PG SIGINT/fast shutdown, unlimited daemon grace with a 300-second operator review window and no automatic forced kill. No shutdown or setting change occurred. Prefer later approved offline copying with original RO, original stopped/exclusive, and exact-image recovery on a private clone with network=none/no ports. Do not run PG on a read-only data directory, mount original for two servers, weaken backup-wrapper guards or assume native port 5432 closes. Backup/exposure gate and Batch 7 remain blocked.

## Recovery Step 2A: conflict stop, no network change (2026-11-10)

Read [SECURITY_RECOVERY_STEP_2A.md](SECURITY_RECOVERY_STEP_2A.md) before recovery commands. Administrator read-only inspection is complete, but current host 5432 ownership is native PostgreSQL on both families, differing from prior Docker attribution; shared WSL/HNS paths remain unresolved. No new rule or network rollback is present. Do not block 5432 globally, disable Docker's broad Allow rule, change shared WSL policy or recreate data containers to bypass this gate. Apps remain stopped/restart=no; PG/Redis/volumes/native services are preserved. Backup gate remains closed; no backup/rotation/reset/migration/deployment/Batch 7 action occurred. Resolve exact endpoint/filter scope before a subsequent authorized restriction.

## Step 2 exposure gate blocked - 2026-11-10

Follow [SECURITY_RECOVERY_STEP_2.md](SECURITY_RECOVERY_STEP_2.md). A suspected-immediate-exposure condition stopped work before backup: Docker PG/Redis wildcard bindings and a Public-profile broad Docker inbound Allow rule apply on active Public Wi-Fi, while the historical database credential remains active. Partial firewall enumeration AccessDenied prevents complete effective-policy assurance. No backup/restore or restriction was performed. Administrator-assisted read-only visibility is needed; applying rules/port/network changes still needs explicit approval. Preserve native Windows PostgreSQL on the shared port and do not disable Docker-wide access indiscriminately. Only after this gate clears may the existing same-target backup/rehearsal approval proceed, with protected storage and equivalent restore isolation verified first.

## Step 1 containment completed - 2026-11-10

[SECURITY_RECOVERY_PLAN.md](SECURITY_RECOVERY_PLAN.md) records explicit user-approved local containment. The exact legacy backend/worker/frontend IDs are retained, stopped with exit 0, and restart-disabled. PostgreSQL/Redis and all data/evidence volumes remain running/mounted unchanged; unrelated Docker/native services were untouched. Do not manually start or Compose-recreate the legacy apps. The old DB schema lacks current version columns and still needs approved reconciliation; no password/key/reset/backup/migration was performed. The next plan requires separate approval for data-service access protection, protected backups/disposable restoration, credential/account recovery and hardened replacement. Containment is not release approval or completed rotation.

## Active legacy environment warning - 2026-11-10

[CREDENTIAL_EXPOSURE_ASSESSMENT.md](CREDENTIAL_EXPOSURE_ASSESSMENT.md) confirms a running persistent local legacy stack and an active historical-default database credential with superuser rights. Current repository changes are not present in those images; their DB also lacks revision/session-version metadata. Do not use the new reset/version procedures blindly on that schema, assume the fixed CLI is bundled, or stamp/recreate the database. Obtain approval for containment, exact-account/role/provider rotation inventory, backup/reconciliation and a reviewed replacement deployment. Preserve existing volumes and uncertain effects. No operational change was performed by the assessment, and Batch 7 remains blocked.

## Credential incident gate before Batch 7 (2026-11-10)

Read [GIT_SECURITY_REMEDIATION.md](GIT_SECURITY_REMEDIATION.md) for exact-account administrator reset, JWT/session invalidation and provider-side webhook rotation procedures. Historical shared values remain in Git; active/previous use cannot be ruled out. Real rotation and deployment are not authorized or performed by the code remediation. Current source removal, an ignored local config file or a changed container variable is not evidence of completed rotation. Stop before Batch 7 until explicitly authorized; never restore an exposed signing key from a backup or recreate a database to reset a password.

2026-11-10. This is an implemented local tool/runbook, not deployment approval.
See BATCH_6_REPORT.md for executed evidence and PROVIDER_READINESS.md for external
boundaries. No application or merchant database was migrated in this batch.

## Runtime and browser sessions

Node remains **24.22.2** in frontend/.nvmrc, package engines, all Docker stages
and CI's node-version-file. The [official November security announcement](https://raw.githubusercontent.com/nodejs/nodejs.org/main/apps/site/pages/en/blog/vulnerability/november-2026-security-releases.md)
targets November 11 and has no published replacement patch on this review date.
The [24.22.2 release](https://nodejs.org/en/blog/release/v24.22.2) is verified;
do not guess the future version. After publication verify official checksums,
update every pin together and rerun all gates. npm audit does not audit Node.

Browser login uses host-only HttpOnly SameSite=Strict cookies. Staging/production
require APP_ENV, HTTPS FRONTEND_URL and SESSION_COOKIE_SECURE=true, giving a
__Host-tokoai_session cookie (Secure, Path=/, no Domain). Use an HTTPS frontend
and API on the same site, preferably a reverse-proxied same-origin /api path.
Cookies across unrelated sites are deliberately unsupported. Only the exact
configured frontend origin gets credentialed CORS. Public Next API configuration
is a **build-time** argument; never compile a localhost API into a release.

GET /api/v1/auth/session returns current DB profile, original expiration, opaque
view ID and session-bound CSRF proof, not a JWT. Unsafe cookie requests require
exact Origin, no cross-site Fetch Metadata and X-CSRF-Token. X-Session-ID protects
initialized views from cookie/account swaps. Bearer API clients retain the old
contract and authoritative DB revocation/membership checks. Seven-day absolute
expiry remains; there is no silent refresh. Legacy localStorage JWTs are exchanged
once without extending expiry, then removed. A previously stolen Bearer token
still needs expiry/revocation; HttpOnly does not prevent XSS from acting as the
user. MFA/password recovery, per-device sessions and stricter CSP remain work.

Logout revokes **all** account sessions through token_version and clears the
cookie. If revocation fails, the UI clears locally, records a pending-clear flag
and explicitly reports local-only logout. Cookie clearing is not proof of server
revocation. Reload cannot silently restore a pending local logout. Cross-tab
epoch storage contains no credentials and hides old private views immediately.
Private product images continue authenticated blob fetching, never URL tokens.

## Compose rehearsal and secrets

Requires a working Docker daemon and Compose V2. **Do not start a desktop daemon
as validation without checking whether it will restart unrelated containers.**
The added to the repository CI script runs only a newly named disposable project:

```sh
APP_ENV=test TOKOAI_SYNTHETIC_ONLY=1 sh scripts/compose_rehearsal.sh --scan
```

It generates non-live secrets inside a new ignored access-restricted .venv/tokoai-ci-* directory, builds all
images, waits for PostgreSQL/pgvector and Redis, explicitly invokes the guarded
test-only schema bootstrap, then checks all service probes, Redis/media
persistence, restart, graceful shutdown and startup. It never enables a provider.
The bootstrap also requires TOKOAI_SYNTHETIC_ONLY=1 and an empty database; it refuses APP_ENV other than test, host other than postgres or DB
other than tokoai_payment_test. Volumes and test evidence are retained; no down -v,
schema recreation or unknown-database stamping is part of the script.

Production secrets are **not** generated by that test helper. Provide restricted
external files DATABASE_URL, REDIS_URL, JWT_SECRET_KEY, GEMINI_API_KEY and
OPS_METRICS_TOKEN plus postgres_password, redis_acl and redis_health_password in
TOKOAI_SECRETS_DIR. The DB/Redis URLs must match server users/passwords and private
service names. Redis ACL must disable default user, authenticate tokoai and permit
ARQ commands while denying FLUSH/CONFIG/SHUTDOWN/MODULE/DEBUG. Never print rendered
Compose configuration or secret files in CI logs. File mounts need service UID
read permission; the parent directory must remain operator-only. POSIX chmod is
not a Windows ACL substitute; verify host ACLs and container mount permissions.
Local Compose secrets are files, not an encrypted external secrets manager.

PG/Redis publish no host ports. Frontend/backend bind loopback only; operator TLS
termination, ingress/proxy rate limits and firewall deployment remain required.
Backend/root Dockerfile use Python 3.12, non-root 10001 and minimal runtime libs;
frontend uses node UID 1000. App roots are read-only with private tmpfs. Media
shares one private persistent volume across API/worker, never frontend/public
mounts. Redis 7.4.12 uses authenticated ACL, AOF/everysec and noeviction. AOF can
lose about one second of notifications on power loss: PostgreSQL is completion
authority. Monitor disk capacity, and set host vm.overcommit_memory=1 after
operator review; local WSL emitted the default-overcommit warning. Container
image tags remain mutable; digest pinning and image/OS scanning are release work.

No automatic migrations run at service startup. Before an approved production
upgrade: verify current revision/data compatibility, backup and rehearse restore,
pause AI, drain old workers, reconcile pre-ledger effects, review migration SQL,
then explicitly run reviewed Alembic migrations. Health checks never stamp a DB.
Worker grace period 330 seconds exceeds its 300-second job timeout. A killed
worker after a generation checkpoint enters owner review; do not replay effects.

## Probes, logs, metrics and alerts

- /health and /health/live are process liveness only. /health/ready checks actual
  Alembic head 0006, pgvector, Redis, writable private media and current ARQ
  heartbeat, returning 503 when a dependency fails. Checks are bounded; they do
  not verify payments, provider delivery or model availability.
- app.ops.probe powers container probes. Worker refuses unsupported schema at
  startup. API/worker shutdown closes async DB and Redis pools. Readiness verifies
  access, not a complete schema/data audit; migration tests remain necessary.
- JSON logging uses a strict whitelist of generated request ID, route template,
  method/status/duration and exception class. Raw messages, query parameters,
  JWTs, driver errors, job arguments, customer content and stack text are omitted.
  Uvicorn access logging is disabled and ARQ uses the same safe formatter from
  process startup. Do not replace it with verbose production debugging.
- /internal/metrics requires an independent ASCII OPS_METRICS_TOKEN >=32 chars;
  merchant/admin JWTs do not authorize this control-plane aggregate. Configure
  scraper authorization.credentials_file, private networking/TLS, never URL
  tokens. Queries enumerate shops then explicitly scope every business read.
  Output contains no tenant/customer identifiers; dependency failures return 503.
- Metrics include durable unassigned/processing input backlog, input failures,
  ambiguous/failed outbox, non-manual payment evidence needing review, uncertain
  shipments, ARQ queue depth/latest worker failures and process-local HTTP,
  authorization and rejected payment action counters. A pending order is not a
  failed payment; do not interpret backlog/review gauges as bank failure counts.
- ops/alerts.yml defines scrape-failure, review, backlog, failed-job, payment and
  authorization alerts. Thresholds are initial operating proposals, not measured
  SLOs. No Prometheus/Alertmanager server, pager route or external notification was
  provisioned/tested. Operators must configure receivers and verify a disposable
  alert drill before release. Metric counters reset on restart; current heartbeat
  reflects the single Compose worker, not a multi-replica fleet. Choose distinct
  worker heartbeat series/aggregation before scaling workers.

Compose log files rotate 10 MiB x 3 per service. Proposed central log retention:
14 days, metrics 30 days, access-controlled and encrypted; provision and review
those systems before claiming retention enforcement. Do not log financial refs
or customer bodies for correlation. Keep immutable event/turn/action/receipt
ledgers until a reviewed retention/export policy exists; never purge uncertain
work, Redis-delete business authority or schedule ad hoc cascading DB cleanup.

## PostgreSQL logical backup and restoration

Install matching/newer pg_dump/pg_restore client tools; TOKOAI_PG_BIN selects their
directory on Windows. Commands require an **explicitly selected** DSN variable;
there is no fallback to application DATABASE_URL. Supply DSNs through a restricted
environment/secret loader, never command arguments, shared logs or shell history.
For remote backups require sslmode=verify-full and a verified CA/certificate;
the wrapper maps libpq TLS query options. No remote backup was tested.

```sh
python -m app.ops.backup backup var/backups/unique-date.pgdump --database-env TOKOAI_BACKUP_URL
# Optional exact --schema name for a disposable schema rehearsal only.
python -m app.ops.backup restore-disposable var/backups/fixture.pgdump --database-env TOKOAI_TEST_POSTGRES_URL
```

Backups use custom format, no role ownership/grants, exclusive creation (no
overwrite) and a SHA256/UTC manifest without DSN/credentials. File mode 0600 is
requested; verify platform ACLs. Failed/incomplete dumps are retained and have no
valid manifest; use a new filename. Hashes detect corruption, not an adversary
able to replace both files. Keep **trusted**, encrypted archives and manifests
in access-controlled off-site storage with independently protected integrity.
pg_restore can execute archive SQL; never restore an untrusted archive.

The restore command checks hash/name, refuses non-loopback or non-test servers,
creates a unique tokoai_restore_test_UUID database, provisions vector and uses
pg_restore --exit-on-error, never --clean/drop/reuse. It retains destinations
even on failure. Local tests rehearse actual head migrations and synthetic exact
receipts, paused accounts/conversations, uncertain turns/outbox, tenant unique
constraints and HNSW indexes. This is not a full merchant-size or media restore.

For a production incident, restore only to a separately approved isolated host:
provision reviewed roles/vector/version; verify archive, inspect its table list;
restore to a **new** DB, separately restore role/grant configuration and private
media snapshot; validate head/FKs/counts/receipt sums/reservations/images and all
uncertain delivery states. Keep automation disabled and outbound credentials
absent during inspection. Revocation versions/signing keys from a pre-incident
backup may revive old sessions: rotate signing/ops credentials and reconcile
revocations before any approved cutover. Reconcile bank/parcel/external effects
that happened after the snapshot; never resend or restock from restored status
alone. Only then obtain cutover approval; retain original DB for investigation.

Proposed backup schedule is daily logical snapshots (14 daily, 8 weekly, 12
monthly) plus encrypted media and role/grant snapshots. Provision off-site jobs,
failure/age alerts and restore drills separately. No scheduler/off-site retention
or WAL/PITR was configured; no RPO/RTO is promised. Logical backups cannot meet a
sub-day RPO alone. Measure restoration time/data reconciliation on realistic
disposable volumes before selecting RPO/RTO and a WAL/PITR solution.
