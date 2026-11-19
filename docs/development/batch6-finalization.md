# Batch 6 finalization — 2026-11-13

## Superseding acceptance review — 2026-11-16

See [one-shot finalization](batch6-one-shot-finalization.md), [machine checklist](batch6-acceptance.json), [current evidence](batch6-verification.json) and [release procedure](batch6-release-procedure.md). Batch6 remains PARTIAL (11 PASS/1 FAIL/15 BLOCKED). Current focused165/config-parser/Compose/audit checks pass; historical application/frontend/scanner results below retain their original dates/scope. All five originals now stopped/no-restart; no data or production operation performed. Three adoption proposals remain unapplied; real operations, credential/recovery, PG/security, hosted-CI and full-build capacity gates remain open. Roadmap Batch7 has not started.

## Latest follow-up: Redis replay verified in synthetic CI

[Redis remediation](batch6-redis-remediation.md) supersedes the subsequent integration block below: verified official8.4.8 passes raw transaction/pending ARQ/application-worker restart with secure ACL/AOF and core-only nonroot startup. Fresh93 targeted app/2 client/157 overlapping host checks and18-table restore pass; scanner0 HIGH/CRITICAL/secrets,1 MEDIUM zlib. Production Redis/Alpine adoption stays unapplied; original exposure/backup/rotation and external operations/hosted CI remain blocked. Batch6 remains PARTIAL; no deployment or roadmap Batch7. Earlier acceptance tables retain their historical scope.

## Subsequent integration assessment — Redis adoption blocker

Read [batch6-integration-adoption.md](batch6-integration-adoption.md) before using
the historical acceptance table below. The next scoped session verified fresh
head0006 migrations,509 exact-Alpine backend tests, two glibc client tests, healthy
application-worker/HTTP readiness and complete18-table synthetic restore.87 host
checks overlap those groups (519 unique cases across environments).

**B6-REDIS-REPLAY remains failed:** both ARQ pending jobs and native MULTI/EXEC
writes disappear after a clean restart of the new synthetic Redis with restricted
default ACL; individual writes survive. The shared runtime gate now checks
transaction replay as well as SET. The earlier SET-only recovery results remain
historical observations, not proof of transaction durability. No ACL was broadened,
candidate promoted or original data accessed. Batch6 stays PARTIAL; adoption is
blocked pending a verified upstream-safe Redis remedy and separate release gates.

Status: **PARTIAL — authorized work finished; not release approval**. Branch `feature/v7-development`,
HEAD `2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`; all earlier uncommitted work preserved.
Initial C: free64,558,985,216 bytes (about60.1GiB). Docker Engine29.9.3 responds;
41 containers,55 listed image IDs,39 volumes and15 networks were inventoried.
All observed build-history records are completed/error, not active builds.

## Task inventory and safety gates

| Task | Status | Acceptance / boundary |
|---|---|---|
| A: recovery/network assessment | Assessment complete; exposure unresolved | Read-only metadata; no external probe, original authentication or network changes |
| B: patched Node | Verified | Official checksum, non-admin isolated24.22.3; type/lint/unit/build/browser pass |
| C: image remediation | Clean candidates verified; adoption pending | Exact Alpine backend/frontend scans zero; Python production recipe unchanged; no promotion |
| D: synthetic verification | Partial | Real PG/Redis/ARQ/native/recovery and181 tests pass; absent-schema fail-closed verified; migrations prohibited |
| E: backup/monitoring | Source checks complete; operations partial | Backup validation/timeout/redaction/alert tests and empty synthetic restore pass; full-schema recovery/operational provisioning unverified |
| Final acceptance | **PARTIAL** | No release approval or roadmap Batch7 start |

## Initial evidence

Sanitized before snapshot: `.venv/batch6-finalization-before.json`,
`2026-11-13T04:10:41.683543Z`. Original PG/Redis are running/restart=no; original
backend/worker/frontend are stopped/restart=no. No container/data action taken.
PG/Redis retain wildcard published bindings. Host5432 IPv4/IPv6 listeners belong
to native PostgreSQL PID6724; Redis has an IPv6 wildcard listener PID3152 and
loopback listener PID9748. Attribution and firewall/WSL forwarding need review.
Active Wi-Fi is Public. Firewall profiles are enabled; enabled Public-profile
Docker Desktop inbound Allow rules are present. These do not prove internet
reachability; no external probing is authorized or performed.

Default sandbox blocked the official Node metadata network request. The isolated
runtime helper refuses OS administrator elevation, uses official HTTPS/checksum
and unique destination/storage preflight; network sandbox permission is separate
from OS elevation. No system-wide PATH change or dependency installation.

## Final verification and remaining gates

This finalization supersedes the earlier overnight restriction on candidate builds
and small isolated Node installation, without authorizing migrations or candidate
promotion. Previous source work, containers and evidence are retained.

### Exact candidate results

Full sanitized package/advisory evidence: [batch6-image-findings.json](batch6-image-findings.json).
Counts below are package/advisory occurrences, not unique CVEs. Backend and worker
share a runtime; duplicating a scan by role would not double unique advisories.

| Candidate | Immutable image ID (SHA256) | CRITICAL | HIGH | MEDIUM | LOW | UNKNOWN | Secrets | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Bookworm, rejected | 86a85ee6ff239223bc3a0d74322d66ee715f6ff27e27d73da30a90488250a49e | 2 | 96 | 139 | 108 | 4 | 0 | Fail |
| Same-base Trixie cleanup | 591482701e72d492d7fd119f296e6329c3eed6222d7edf046d3d7731f1512db4 | 0 | 47 | 89 | 65 | 4 | 0 | Fail |
| Frontend Node patch only | af75056e1a3d4c6d86044aa33cc5cf491141516a8a4230e78186786b3dbef661 | 0 | 0 | 1 | 0 | 0 | 0 | Pass |
| Final frontend, zlib patched | 299fcd0713dc389a8cf8b7170bdeb90ebd8245e85fe6cc81aaef9d5e1202bc38 | 0 | 0 | 0 | 0 | 0 | 0 | Pass |
| Alpine backend candidate | 029f88e1a2d44f5c5f9c4e14688dfbd21483267a5444116ccc430a93dfbbb4c1 | 0 | 0 | 0 | 0 | 0 | 0 | Pass |

Trivy0.76.2 uses the checksum-pinned official binary, all severities and both
vulnerability/secret scanners. Ambient ignore/severity/config/token settings are
removed. No suppression, ignored-unfixed option, severity downgrade or package
inventory deletion is used. Earlier7B104 HIGH per backend/worker and frontend1
MEDIUM are historical snapshots; do not subtract different database snapshots
and claim an exact fixed-CVE count. The public JSON includes exact remaining
packages, versions, fixed versions/status and advisory URLs for rejected images.

Bookworm introduces two critical findings and is rejected. Supported Trixie
updates/removal of unused runtime tooling leave47 HIGH; upstream-unfixed findings
remain failing. Official Python3.12.16 Alpine3.24 with the same hashed application
dependencies and binary wheels avoids these Debian package findings. It is an
evaluation recipe only. `Dockerfile`, `Dockerfile.backend`, `Dockerfile.ci` and the
Python pin remain unchanged **by this finalization**: CI's Debian PostgreSQL-client
and installer assumptions must be reconciled before adopting Alpine. Clean
candidates do not establish that the required production/hosted CI gate is green.

Frontend runtime evaluation reuses the verified unchanged7B compiled application
and dependency graph on the patched official Node base, without npm installation.
The frozen artifact contains test configuration and must not be deployed. The
successful official Alpine zlib update is also applied to Dockerfile.frontend
source. No existing tags were overwritten or images promoted.

### Checks executed

| Check / environment | Final result | Evidence / limits |
|---|---|---|
| Windows isolated official Node24.22.3/npm11.19.1 | Pass | SHA256 verified before execution; OS-admin=false; old runtime retained |
| Frontend typecheck/lint/units/production build | Pass;28 tests | Existing frontend.mjs, unchanged installed dependencies |
| Chromium fixture flows on patched runtime | Pass;9 tests,0 skips | Existing installed Chrome, loopback standalone frontend, mocked operational APIs/providers |
| Host Python3.12 security/tooling/backup/operations | Pass;202 tests,0 skips | `.venv/tokoai-ci-bpyxasss/pytest.xml`; isolated synthetic environment and private basetemp |
| Exact Alpine image application/security regressions | Pass;181 tests,0 skips | `.venv/tokoai-ci-l40hpi62/summary.json`; no conftest/migrations/live providers |
| Native packages/codecs/vector/TLS/shared-library resolution | Pass | Same exact image; asyncpg/psycopg2/cffi/greenlet/grpc/GenAI; PNG/JPEG/WEBP; optional Tk unavailable explicitly |
| Fresh PostgreSQL16/pgvector and Redis | Pass | New internal network/new volumes, no host ports; actual async SELECT1, vector extension availability |
| Mock ARQ job and Redis restart persistence | Pass | Pure synthetic echo task; normal shutdown/restart; no old queue/application jobs |
| Backend liveness/auth denial | Pass | Actual ASGI lifespan, live200 and unauthenticated products401 |
| Readiness/worker absent-schema safety | Pass | Readiness503; application worker rejects missing schema with42P01; **healthy full worker not verified** |
| Empty synthetic custom archive/restore | Pass, limited | pg_dump/pg_restore in new test server only;0 public tables before/after; not application18-table recovery |
| Final frontend container | Pass | Linux Node24.22.3, UID1000, login200, networknone/no ports/read-only/cap-drop/no-new-privileges |
| Scoped Ruff/Python syntax/pip check | Pass |18 changed Python files parse; scoped Ruff clean; host pip check clean |
| Offline locks and registry/SRI contracts | Pass | Exact uv0.13.4; generated exports unchanged; SQLAlchemy2.0 |
| Python dependency audit | Pass;100 locked distributions,0 vulnerabilities | Public advisory requests only; no dependency installation |
| npm full audit on patched Node | Pass;0 advisories | Official registry, empty explicit npm config files |
| Workflow policy/checksum-pinned actionlint | Pass | Least privilege/pins retained; separate shellcheck not enabled; hosted Actions not run |
| Compose config + isolation policy | Pass | Official installed Compose5.7.0 plugin; explicit fresh test env, render only; no services started |
| Original resource preservation | Pass, metadata only | All41 initial container records identical; all55 image IDs/39 volumes/15 networks retained |

These selections overlap;202+181 is not a unique full-suite total. Complete
migrated PostgreSQL business/concurrency tests were not rerun because migrations
are expressly prohibited. Historical migrated-schema results remain historical.

Failed intermediate checks are retained: one Dockerfile parse typo corrected
before build; unused NumPy assumption and optional Tk classification corrected
against the lock/official recipe; musl standalone-ldd Python symbol mismatch
replaced with strict bounded actual-loader checks. An ARQ logging-stream error
after pytest was fixed by resetting safe handlers; final l40hpi62 log has no
Logging error/Traceback. First host policy run had59 setup errors from inaccessible
default pytest temp storage; a new private basetemp gives202 passes. First browser
wrapper produced no completed result and is not counted; the explicit final
patched-runtime run exits0 with9 passes. Sanitized Docker CLI environment did not
discover Compose (exit125); invoking the verified installed official plugin
directly renders/validates successfully. No failed run is counted as a pass.

### Network and original-data preservation

The original IDs listed in prior recovery reports are unchanged. At final
snapshot `2026-11-13T05:46:54.892034Z`, original PG/Redis remain running with
restart=no (owner recovery predates this work); backend/worker/frontend remain
stopped/restart=no. Original volume identity/mount metadata and original network
identity/endpoints match the initial snapshot exactly. Only the original PG and
Redis containers consume their respective original volumes; no test container
mounts either. No original authentication, records, queue, filesystem contents,
backup or checksum was accessed. Metadata preservation is not byte-level proof
of a running database's contents.

Final inventory:63 containers/62 image IDs/52 volumes/21 networks. All22 new
containers are stopped, restart=no, retained. No prior resource is missing and
all41 prior container metadata records are identical. Failed test helpers and
private logs/archives are retained; no Docker deletion/prune or native service
change occurred.

Of13 newly observed volumes,12 have the exact six owned synthetic-run labels.
The remaining `docera_docera-data` is an unrelated Compose `docera` volume,
created05:06:28Z during the observation window. This task did not create/access/
modify it; its initiating operator is unknown. No associated new container is in
the final snapshot. Do not attribute all host/storage growth to this task or
claim exclusive system activity. No cleanup or repair of that resource occurred.

Wildcard original Docker PG/Redis mappings remain. Windows native PostgreSQL
owns IPv4/IPv6 wildcard5432; Docker backend owns IPv6 wildcard6379 and WSL relay
owns loopback6379. Public-profile Docker Desktop TCP/UDP inbound Allow rules
permit any port/address; firewall profiles are enabled. Read-only Hyper-V/WSL
inspection does not conclusively establish effective external reachability.
No outside probe was performed and **LAN/internet reachability is unverified**.
No firewall/port/WSL/container changes were authorized or applied. Current Compose
source has no data-service host ports and loopback application ports, but does
not alter existing legacy mappings.

### Backup, monitoring and storage

Backup tooling now rejects ambiguous DSNs/unknown libpq options, clears inherited
PG overrides, rejects existing/symlink manifests, validates custom archive format
and bounds client processes. No credentials enter argv/reports. Synthetic tests
cover redaction, readiness and actual alert contracts for failed payments,
ambiguous delivery, queue/job failures and tenant authorization errors. Actual
TLS, metrics receiver/alert delivery, encrypted off-site retention, PITR and
full18-table recovery remain unprovisioned or unverified. No original backup was
created; retained legacy sensitivity/encrypted-storage gates still apply.

C: free initially64,558,985,216 bytes (~60.1GiB), finally49,474,174,976 bytes
(~46.1GiB). Initial build forecast24.25GiB leaves~35.9GiB; remaining-work forecast
18.25GiB accounts for earlier allocations already in used space. Successful
build monitored minima are64,124,628,992 /61,162,659,840 /58,254,348,288 /
54,986,473,472 /51,530,432,512 bytes, all above30GiB. Scans and synthetic starts
also passed incremental preflights. Do not interpret build sampling as a
continuous record of every scanner/host allocation. Retained images, exports,
caches and synthetic evidence consume space; do not repeat builds or delete
evidence without a separately reviewed budget/authorization.

### Exact source files changed in this finalization

Relative to the captured initial working-tree hashes, rather than claiming all
earlier uncommitted changes: **35 source/documentation files**. Final Git diff
whitespace check and all checked local documentation links pass. Branch/HEAD
remain unchanged; private runtime/archive/evidence paths are Git-ignored.

- `Dockerfile.frontend`; `app/ops/backup.py`.
- `scripts/ci/candidate_build.py`, `candidate_scan.py`, `frontend_artifact.py`,
  `frontend_probe.py`, `image_scan.py`, `infra_only.py`, `native_probe.py`,
  `synthetic.py`.
- `scripts/ci/candidates/Dockerfile.backend.alpine`, `Dockerfile.backend.bookworm`,
  `Dockerfile.backend.trixie`, `Dockerfile.frontend.runtime`.
- `tests/test_backup_config.py`, `test_candidate_budget.py`, `test_ci_security.py`,
  `test_frontend_artifact.py`, `test_frontend_probe.py`, `test_image_scan_safety.py`,
  `test_infra_only.py`, `test_monitoring_policy.py`, `test_native_probe.py`.
- `docs/development/batch6-finalization.md`, `batch6-image-findings.json`,
  `overnight-progress.md`.
- `docs/project-context/CURRENT_STATE.md`, `CONTEXT_INDEX.md`, `TECHNICAL_AUDIT.md`,
  `OPERATIONS_RUNBOOK.md`, `DEVELOPMENT_GUIDELINES.md`, `CODEBASE_MAP.md`,
  `ARCHITECTURE.md`, `FEATURES_AND_STATUS.md`; `README.md`.

Ignored `.venv` helpers/runtime/private test and scan evidence are local only;
no secret files, archives or generated Docker evidence should enter Git.

### Exact next steps requiring separate scope

1. Review Alpine runtime adoption and CI PostgreSQL-client/tooling compatibility;
   authorize **fresh synthetic head0006 migrations only**, full business/concurrent
   PostgreSQL tests and healthy full-stack/application-worker recovery. No legacy
   migration or candidate promotion is implied.
2. Separately approve original PG/Redis containment/exposure remediation and
   protected encrypted legacy backup/restore, then required credential/account/
   session/schema recovery. Historical credentials remain rotation-required;
   no real secret was changed here.
3. Provision/verify actual TLS, monitoring and alert receivers, retention/PITR and
   full-schema disposable restore; approve a real hosted-CI run when appropriate.
4. Reassess release gates before declaring Batch6 complete. Provider messaging,
   bank and courier integration remain disabled/contract-blocked. **Roadmap
   Batch7 did not start.** No commit, push, deployment or image publication.

### Primary reference evidence

- [Official Node24.22.3 security release](https://nodejs.org/en/blog/release/v24.22.3)
  and [official archive checksums](https://nodejs.org/dist/v24.22.3/SHASUMS256.txt).
- [Official Python image recipes](https://github.com/docker-library/python/tree/master/3.12)
  and [Alpine support policy](https://alpinelinux.org/releases/); evaluated runtime
  digests are recorded in candidate source and scan evidence.
- [Python3.12 ctypes loader contract](https://docs.python.org/3.12/library/ctypes.html)
  (POSIX RTLD_NOW) supports actual musl Python-extension loading checks.
- [Debian SQLite CVE-2025-7458](https://security-tracker.debian.org/tracker/CVE-2025-7458)
  and [zlib CVE-2023-45853](https://security-tracker.debian.org/tracker/CVE-2023-45853)
  explain the rejected Bookworm findings; vendor notes do not suppress this gate.

## Execution log

Results, exact changes and blockers are updated incrementally below.

- Node24.22.3 installed under a new unique .venv directory without OS elevation;
  old24.22.2 retained. Official SHA256
  `e612af99f626ab415ea225af6bce5c971feb448cb5cae250bb1c3fa50c5f7d9f`,
  archive37,762,649 bytes, extracted107,375,290 bytes. No frontend dependency
  install/upgrade or system PATH change. Existing frontend.mjs passes exact
  patched-version typecheck/lint/28 units/production build.
- Backup source now validates explicit host/database/user and allowed TLS options
  before effects, clears inherited libpq settings, refuses an existing manifest,
  validates restore format and bounds client-tool execution.138 focused backup/
  health/logging/runtime/security tests pass without database or provider access.
- Candidate budget: context0.25GiB, layers/cache8GiB, scanner/exports5GiB,
  native/synthetic2GiB, paging/safety9GiB =24.25GiB projected incremental peak.
  From about60GiB free, projected remaining is about35.7GiB, above the30GiB floor.
  All50 build-history records are complete/error,250 cache records not in use;
  native frontend build finished before candidate work.5 budget-negative tests
  pass. Candidate helper continuously monitors and cancels only its own CLI if
  the4GiB buffer above the floor is breached; cancellation requires engine review.
- Backend candidate uses verified official Python3.12.16 Bookworm digest
  `935c3c5b12357a7e10caa9c1e6ca5692344d97cf229832ef584be2cec9fc03df`,
  same-release supported security updates and unchanged hashed app dependencies.
  System libpq/production pip are omitted; native compatibility must be proven.
  Debian12 LTS remains supported through2028-06-30. Production Dockerfiles/pins
  are not replaced or promoted by this evaluation.
- The first build failed at Dockerfile parsing (an accidental joined comment),
  corrected before retry; its evidence is retained. Bookworm then built with
  minimum free64,124,628,992 bytes, but required Trivy0.76.2 reported96 HIGH,
  2 CRITICAL,139 MEDIUM,108 LOW,4 UNKNOWN, zero secrets. It is **rejected for
  adoption**. Critical IDs: SQLite CVE-2025-7458 and zlib CVE-2023-45853.
  Debian's SQLite record confirms Bookworm vulnerable; Debian's zlib note says
  vulnerable contrib/minizip is not built in that binary. Neither note is used
  as an exception or suppression; the gate remains blocked.
- The patched frontend runtime candidate reused only ownership/source-verified
  unchanged compiled application/dependency inputs from the retained7B image;
  changed browser test code is not part of the compiled artifact. No npm install.
  First candidate passes the HIGH/CRITICAL/secret gate but retains one MEDIUM
  zlib CVE-2026-4738 (1.3.2-r1; fixed1.4-r0). An official Alpine package update
  is prepared for a second candidate, not silently accepted or suppressed.
- Initial no-migration native checks caught assumptions in the previously unwired
  probe: NumPy is absent from the actual pgvector0.5 lock and official Python slim
  deliberately omits tkinter's GUI libraries. Probe now exercises the actual
  SQLAlchemy/list vector path and checks required server/application extensions;
  optional Tk support is explicitly reported unavailable, matching the official
  slim Dockerfile. Missing required app libraries still fail. Failed synthetic
  runs are retained/stopped; no original volume or fixture was used.
- A same-base Trixie candidate evaluates the runtime cleanup without the rejected
  Bookworm switch. After completed Node/Bookworm work, remaining-work budget is
 18.25GiB (context0.25,layers/cache4,scanner/export4,native/synthetic1,paging/safety9);
  earlier artifacts are already included in current used space. The30GiB floor
  and live4GiB cancellation buffer are unchanged. No image is promoted.
- Patched frontend candidate `af75056e1a3d4c6d86044aa33cc5cf491141516a8a4230e78186786b3dbef661`
  passed the required HIGH/CRITICAL/secret threshold (one MEDIUM). The production
  frontend source/dependency graph matched the retained artifact; only an
  uncompiled browser-test file differed. Runtime-only evaluation installs no
  frontend dependencies. New candidate upgrades only official Alpine zlib.
- Native diagnosis identifies `_tkinter` alone as the initially unresolved
  optional GUI library, explicitly excluded by the official slim dependency
  retention recipe. Required app libraries remain strict; a regression proves
  optional-GUI handling cannot hide a missing application extension. The server
  native result does not certify Tk support.
- The same-base Trixie runtime candidate built successfully with minimum free
  58,254,348,288 bytes. Its scan is pending. All candidate tags are distinct;
  no original image, tag, container, network or volume was replaced/deleted.
- Same-base Trixie scan:0 CRITICAL,47 HIGH,89 MEDIUM,65 LOW,4 UNKNOWN,
  zero secrets; gate remains failing. These are package/advisory occurrences,
  not47 distinct exploits. Historical7B104 HIGH was an earlier DB snapshot.
- Final Node24.22.3 + official Alpine zlib update candidate
  `299fcd0713dc389a8cf8b7170bdeb90ebd8245e85fe6cc81aaef9d5e1202bc38`
  has **zero reported vulnerabilities at every severity and zero secrets** with
  the required unsuppressed Trivy gate. No frontend dependency installation.
- New Trixie infrastructure run `.venv/tokoai-ci-6nxf0o72` passes native server
  dependency/codecs/vector checks, actual fresh PG readiness/vector availability,
  Redis PING, one pure mock ARQ job and graceful Redis persistence recovery.
  Actual backend liveness passes; readiness503 and application-worker refusal
  correctly enforce the absent schema. A custom-format backup of the empty
  synthetic database was verified/restored only into a new disposable database
  in that fresh test container;0 public tables before/after. This is **limited
  empty-database recovery**, not a migrated18-table/receipt/outbox restore proof.
  All new resources/volumes/archive are retained/stopped normally; no migration,
  original record, old queue, provider or business action was used.
- Fixed another reproducibility regression: backend test contexts lacked the
  frontend metadata/Dockerfile now consumed by Node pin policy tests. Added only
  those non-secret metadata files, never frontend sources/dependencies/envs; new
  context regression passes. Scanner execution now clears ambient token/ignore/
  severity settings and runs in a fresh directory, preventing silent weakening.
- Locked native packages all include compatible musl wheels (asyncpg, cffi,
  cryptography, greenlet, grpcio, Pillow, psycopg2-binary). One additional evaluation
  uses official Python3.12.16 Alpine3.24 digest
  `c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89`;
  Alpine3.24 main support runs through2028-06-01. Same application lock/hashes,
  only binary wheels, no promotion; real native verification is mandatory.
- Alpine runtime candidate `029f88e1a2d44f5c5f9c4e14688dfbd21483267a5444116ccc430a93dfbbb4c1`
  built with minimum free51,530,432,512 bytes, and required Trivy reports **zero
  vulnerabilities at every severity and zero secrets**. Required package managers'
  inventories remain intact; no advisory exceptions or severity changes.
- A musl diagnostic showed standalone ldd failing on Python extension symbols
  (for example PyInterpreterState_GetDict) while the actual Python loader succeeds.
  Musl verification now uses a bounded fresh Python RTLD_NOW loader process for
  every required shared object; missing libraries/symbols still fail. glibc keeps
  strict ldd checks. Tests cover loader failure, timeout and optional-GUI scope.
- Exact Alpine image passed **181 application/security regression tests, no
  failures/errors/skips**, plus native codecs/vector/SDKs, actual asynchronous
  SELECT1 against fresh PG, mock ARQ, API liveness/auth denial, readiness503 and
  worker refusal on missing schema, empty-database backup/restore and Redis
  persistence. A nonfatal test-capture logging-stream error was discovered after
  pytest; the harness resets safe handlers before subsequent ARQ operations and
  a clean final rerun is required below. No failure is silently accepted.
- Clean frontend candidate also actually serves login200 as UID1000 on Node24.22.3,
  read-only/cap_dropALL/no-new-privileges/networknone/no published ports. The same
  validated official zlib patch is added to Dockerfile.frontend source; no existing
  image/tag is promoted or replaced. Python production base remains unchanged.
