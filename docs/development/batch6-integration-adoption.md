# Batch6 integration and Alpine adoption readiness — 2026-11-13

## Follow-up: verified Redis remedy; production adoption still pending

Read [batch6-redis-remediation.md](batch6-redis-remediation.md) for the subsequent authorized work. B6-REDIS-REPLAY is resolved for fresh official8.4.8/amd64 synthetic/CI fixtures: baseline7.4.12 fails, fixed raw/ARQ and actual app worker restart pass without broadening default ACL or disabling AOF.93 targeted Alpine/2 client/157 overlapping host checks, complete18-table synthetic restore and unchanged security gates pass. Redis scan0 HIGH/CRITICAL/secrets,1 MEDIUM zlib. Production Redis/Python recipes remain unadopted; Batch6 PARTIAL. The blocked status and509-test results below describe this earlier session, not a current unqualified Redis blocker. Original data untouched; no Git/deploy/roadmap Batch7.

**Status: BLOCKED for adoption; Batch6 remains PARTIAL.** Fresh migrations,
application/business tests, healthy worker operation and full-schema synthetic
recovery are verified. A newly reproduced **Redis transaction replay data-loss
blocker** prevents acceptance. No production image was promoted or replaced.

## Starting state and scope

Branch `feature/v7-development`, HEAD
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`, preserved throughout. The working tree
already contained earlier uncommitted hardening, locks, CI, recovery reports and
candidate tooling. This report claims only changes relative to the captured
starting file hashes, not ownership of that earlier work.

Docker Engine29.9.3 responds to bounded local queries. At06:06:49Z,63 retained
containers matched the previous finalization snapshot exactly;62 image IDs,
52 volumes and21 networks were inventoried. Original PG/Redis were already
running/restart=no after owner recovery; three original application containers
were stopped/restart=no. Neither original volume was accessed or mounted.

Free C: space initially47,662,419,968 bytes (~44.4GiB). The incremental evaluation
forecast reserves5GiB: source context0.25, PG schemas/WAL/restoration2, evidence0.75,
paging/safety2. Projected remaining free exceeds30GiB, rechecked before allocating
runners. No rebuild, image pull, package installation, resource deletion or prune.

Only new private synthetic resources were initialized. Fresh random test keys
and passwords were generated; no root.env, retained legacy secret/provider token,
old queue or original dataset was reused. Test subprocesses use an explicit
network guard and internal Docker network, no published ports or Docker socket.

## Images and Alpine compatibility

| Role | Verified immutable image ID | Result |
|---|---|---|
| Alpine backend | sha256:029f88e1a2d44f5c5f9c4e14688dfbd21483267a5444116ccc430a93dfbbb4c1 | Python3.12.16, UID10001;509 tests, native initialization and dependency checks pass |
| Patched frontend | sha256:299fcd0713dc389a8cf8b7170bdeb90ebd8245e85fe6cc81aaef9d5e1202bc38 | Existing exact-image zero-findings evidence verified; not rebuilt |
| Existing client-test runner | sha256:3f5a7890973ad07b0034c3f10202a9ba35549f351dacbb62c7439341819d146a | Reviewed owned glibc test-only image, UID10001; PostgreSQL16 client tests pass |

`candidate_scan.candidate` rechecks immutable IDs, ownership labels and retained
tags before use. Current app/migration Python bytes and hashed requirements are
compared to the actual Alpine candidate build context; drift aborts evaluation.
The writable test-source copy has identical application bytes. No candidate app
was silently patched after building. All runtime dependencies remain locked.

The retained exact-image Trivy0.76.2 reports still have **zero vulnerabilities at
all severities and zero secrets** for both candidate images. Inventory validation
was rerun; there was no new scan/download or severity/ignore-policy change. Docker
manifest IDs and scanner configuration IDs are distinct and retained separately.
See [previous public findings](batch6-image-findings.json). Zero scanner findings
do not address the newly discovered Redis runtime failure.

The isolated installed Windows Node runtime still reports **v24.22.3**. No frontend
source/dependency change or dependency install occurred. The prior same-day
typecheck/lint/28 unit/build/nine Chromium results remain historical verified
evidence, not newly rerun frontend checks in this integration session.

Native server import/codecs/vector/shared-object checks ran during fresh
initialization before it returned exit0. Initial tmpfs evidence export failed,
so the detailed new native summary was not recovered; prior exact-image native
evidence remains retained. A separate actual candidate metadata check verifies
**78 installed distributions, zero unsatisfied active requirements**, without
installing pip. The checker evaluates platform markers and normalized names;
negative tests cover missing/incompatible dependencies. Host pip check and
offline uv0.13.4 lock/hashed exports/npm-SRI validation pass.

Debian assumptions are confined to the existing client-test build: apt libraries,
glibc pg_dump/pg_restore copies and pip. The minimal Alpine app deliberately has
no runtime pip or PostgreSQL client executables. The new evaluation path runs all
application tests on Alpine, and both existing PostgreSQL-client tests on the
already cached reviewed glibc runner. Actual full-database pg_dump/restore runs
inside the pinned PG16 service. This avoids incompatible binary copying and
preserves every test assertion without installing dependencies. It does not
claim that unmodified Dockerfile.ci can inherit Alpine directly.

## Fresh resources and isolation

All exact new identities, including retained failed helpers, are recorded in
[batch6-integration-resources.json](batch6-integration-resources.json); no Env,
credentials, customer records or password hashes are included.

Successful evaluation project:
`tokoai-b6-integration-f0caf31dc1484658b8bf099b854dd1cf`.

- PG container: `91f3224026f2f036e95d68d0d96167a53d2ccab6113452523248b528f62227b5`.
- Redis container: `0959c72ea747cef31519c721fc975211ddac62aee16044303aaed87f7c05e06a`.
- Internal network: `dbde09b41340b23239d289b0d921a435701a36833c1f20ca2caee83504744297`.
- New volumes: project prefix plus `-pg` and `-redis`.
- Private evidence: `.venv/tokoai-ci-j7n2qimh/`.

The initial project `tokoai-b6-integration-be3c45d01eaf49069ecbbccc62146dff`, its
two volumes/network and three containers are retained too. Its evidence is
`.venv/tokoai-ci-7xbfwu4p/`. No original/existing data volume was used.

Every data/container ID is checked against current labels/mounts before actions.
Runners use the exact candidate/client images, inherited non-root UID10001,
read-only root filesystems, cap-drop ALL, no-new-privileges, bounded memory/pids
and private tmpfs. Context binds are read-only under a new owner/SYSTEM/Admins
protected directory. All18 resources created as containers by this task are now
stopped/restart=no; images, networks, four new volumes and evidence are retained.

## Migrations and backend tests

The actual Alembic ScriptDirectory head is **20261109_0006**, matching current API
schema readiness. Existing empty-database bootstrap verifies the new server's
address, explicit test DSN/user and empty schema before migration. The entire
chain completes;18 application tables plus alembic_version are verified empty.
The migrated database is retained as `tokoai_fixture_test`; a second empty
`tokoai_payment_test` supports existing fresh-schema/concurrency regressions.
Two generated owners/one shop each start with AI paused. No original migration,
seed/recreate script or manual original-schema stamp occurred.

| Group | Final result | Environment / evidence |
|---|---|---|
| Backend application/business/database/security group | **509 passed;0 failed/errors/skips**,303.696s | Exact Alpine image; state phase_evidence.alpine-tests points to XML/private log |
| Existing backup/client module | **2 passed;0 failed/errors/skips** | Existing glibc CI image, current reviewed source, matching PG16 clients and same new server |
| Focused final host tooling/security regressions | **87 passed;0 failed/errors/skips** | Private `.venv/tokoai-ci-by7_7bmc/`; includes new archive/resume/dependency negative cases |
| Scoped Ruff / syntax / host pip check | Pass |9 changed Python files parse; scoped Ruff clean |
| Locks / workflow policy | Pass | Offline exports/SRI and least-privilege/pinned Actions unchanged |

JUnit node-identity union is **519 unique passing cases across these environments**;
the groups overlap, so do not sum them as598 unique tests. This does not mean
519 musl tests:509 ran on the exact Alpine runtime, two client tests ran on glibc,
and eight additional new tooling cases are included in the host selection.
The client module is deliberately routed to an environment with actual PG tools,
not skipped or mocked. Its real receipt/outbox restore test passes unchanged.

Coverage includes current DB auth/roles/sessions/CSRF, cross-tenant identities,
product/media permissions, order/stock reservations and concurrent cancellation,
payment restrictions/attestations, idempotency, migrations/schema reconciliation,
durable inbound/outbox/lease/crash review, fulfillment, Redis atomic limits and
worker crash recovery. AI/payment/messaging/courier paths remain mocked/disabled;
the external network guard is explicitly tested. No live provider request.

## Healthy worker and the failed Redis recovery gate

Real ARQ workers use application WorkerSettings/startup/shutdown and current
migrated database readiness. Valid tenant-scoped no-message lane jobs complete;
harmless echo jobs complete, duplicate IDs are rejected, retry runs successfully,
and an intentional synthetic failure is recorded. Database/Redis/media/heartbeat
checks and actual FastAPI ASGI lifespan `/health/ready` return200. Normal worker
shutdown closes pools. Production keep_result=0 is unchanged; longer result
retention is confined to evaluation fixtures.

**Failed: pending-job recovery after Redis restart.** Initial ResultNotFound was
first investigated as fixture retention. Longer test retention and a per-job
completion counter did not fix it. Further isolation proves a broader failure:

- A harmless ARQ job exists with TTL86400/queue_count1 before normal shutdown;
  after restart the job and queue entry are missing.
- An independent native Redis MULTI/PSETEX/ZADD/EXEC transaction has both keys
  before restart and neither afterward.
- Comparable individual SET/ZADD writes survive with the expected TTL.
- AOF is enabled; last write/rewrite status is ok and eviction count0. The retained
  synthetic AOF contains the transaction and future job expiry; this was not an
  ordinary60-second result expiry. Original Redis files were never inspected.
- Filtered ACL evidence: default user is **off**, commands `-@all`, empty key/channel
  permissions; anonymous PING remains rejected. Permissions were not broadened.

This matches the documented restricted-default-user AOF EXEC replay failure in
[Redis issue14156](https://github.com/redis/redis/issues/14156). The upstream
[fix14545](https://github.com/redis/redis/pull/14545) is merged into unstable; that
alone does not verify a backport in the pinned7.4 image. No patched release or
replacement image is invented or pulled. Do not enable default access, grant
blanket permissions, disable AOF or rewrite retained AOF as a workaround.

Finding **B6-REDIS-REPLAY** is an adoption/release blocker. The shared
`runtime_probe.py` now atomically creates/rechecks a harmless transaction marker
and sorted-set member across restart, in addition to the old SET-only check.
This strengthens the existing CI recovery gate; it is expected to fail for the
affected configuration. Main integration completion stays false and exits1 even
when independent backup/client phases succeed. No failing check is converted to
green or silently omitted.

PostgreSQL events/immutable turns/outbox remain business completion authority.
This finding does not establish loss of original data, whose contents/version/
ACL/persistence were not queried. Never replay original jobs or uncertain
business effects to compensate for lost Redis notifications.

## Complete synthetic schema backup and restoration

Supported order service creates one synthetic pending COD order/product, reserving
one of five units; owners are paused again. No payment is settled. PG16 pg_dump
creates a complete custom-format archive using the same pinned PG16 service,
with no roles/globals/password export. Binary archive is copied through Docker's
binary-safe file API into the private evidence directory. pg_restore --list and
exit-on-error restoration succeed into **new** `tokoai_restore_integration_test`,
never overwriting any existing database. Archive and all databases are retained.

- Private archive: `.venv/tokoai-ci-j7n2qimh/integration-f0caf31dc1484658b8bf099b854dd1cf.dump`.
- SHA256: `eccd63f2439db7c645e06888a85fcf268f349e06a66fc0c6a5fb7cb64bb7ca27`.
- Credential-free manifest: same directory, `backup-manifest.json`.
- Dump/list/create/restore/copy/checksum total measured time: **1.985s**.
- Final catalog/aggregate/negative integrity/restored worker/HTTP checks: **5.223s**.

All18 table counts, head, constraints, indexes (including HNSW), extension versions,
pending COD amount/state/stock aggregates and tenant linkage match. CHECK SQL can
be deparsed differently after pg_dump: whole-array casts become element casts.
Comparison canonicalizes every CHECK through PostgreSQL's own parser in rolled-
back temporary tables; no predicates/casts are stripped or ignored. Other
constraints/indexes are compared exactly. Negative inserts, rolled back, verify
the composite buyer/shop FK and one-shop-per-owner uniqueness on the restore.
Restored database readiness, real application worker and HTTP readiness200 pass.

The existing client test separately restores a synthetic manual payment receipt
and uncertain outbound ledger into another disposable database, verifies review
states/tenant constraints and rejects corrupt manifests. Only generated data was
copied; original volumes and credentials were not accessed. Protected synthetic
evidence is Git-ignored on current local storage; this is not encrypted legacy
backup approval, off-site retention, PITR or production cutover verification.

Limitations: `--no-owner --no-acl` uses the one synthetic fixture principal; real
role ownership/grants are not validated by this rehearsal. The archive does not
back up private media files; restored media readiness verifies an available test
directory, not recovery of a production media volume. Dataset/load/remote/off-site
and full production permission recovery remain separate checks.

## Corrected intermediate failures

- Docker cp cannot export these tmpfs files. Evidence now streams a binary-safe,
  size-bounded regular-file tar through exec; extraction rejects links, devices,
  traversal and overwrites. Earlier failed directories remain retained.
- Idle Python PID1 ignored default SIGTERM. The first owned idle supervisor was
  normally interrupted with SIGINT (exit130); no forced termination. Subsequent
  supervisors explicitly handle SIGTERM and exit0. New data services shut down
  normally, exit0; original services were never signaled.
- CHECK deparse differences were diagnosed and canonicalized through the server,
  not removed from comparisons. Negative test inserts were completed with required
  timestamps before they correctly exercised tenant/owner constraints.
- A target-safety test's DSNs lacked a user and hit new explicit-DSN validation
  before its intended loopback/database guard. Explicit synthetic usernames now
  reach that guard; the dedicated-loopback assertion remains unchanged. Missing-
  component failures remain covered separately.
- Four pre-existing semicolon Ruff findings in the touched runtime probe were
  formatted without behavioral changes. Final scoped Ruff passes.

## Preservation and network/operations review

Final snapshot07:01:40Z: all63 prior container metadata records are identical;
original two volume identities/mounts and original network/endpoints match.
All62 image IDs,52 prior volumes and21 prior networks remain. Final total83
containers/56 volumes/24 networks includes18 task-owned stopped containers,
four new owned volumes and two new owned internal networks.

Two unrelated additions, `docera-web` and `docera-api`, appeared running with
restart=unless-stopped, plus an additional network. They were not created,
stopped or modified by this task; initiating operator is unknown. Do not claim
exclusive system activity or attribute all storage changes to TokoAI.

Original backend/worker/frontend remain stopped/restart=no. Original PG/Redis
remain running/restart=no as at preflight. No original filesystem mount/query/
copy/backup/migration/hash/account change occurred. These are metadata checks,
not a claim that a running original database's bytes remain static.

Read-only listeners: native postgres PID6724 owns IPv4 wildcard5432; Docker backend
PID3152 owns IPv6 wildcard5432/6379; WSL relay PID9748 owns loopback6379. All
firewall profiles are enabled. Existing Public-profile Docker Desktop TCP/UDP
Allow rules permit Any port/address, IDs beginning
`TCP Query User{724B885D-87A1-4387-961C-DCB25CFBB030}` and
`UDP Query User{9F324BA6-C6C7-4EA7-8DD6-1C08A95A6E6D}`. Listener ownership changed
from earlier observations and must be reverified before containment. Local
evidence does not conclusively establish LAN/internet reachability; no external
probe or live original authentication was attempted. No firewall/WSL/native-service
or existing-container network change was made.

Separate approval is required for exact-target legacy containment/port rebinding;
stopping legacy data services would interrupt local consumers. Do not block native
5432 globally or disable broad Docker rules. TLS, real monitoring/alert receivers,
delivery verification, encrypted legacy/off-site retention, PITR and required
credential/account/session recovery remain unresolved. Redis PING/healthy readiness
does not certify AOF replay; monitor startup AOF/EXEC/NOPERM errors as well as
existing queue/review/payment/auth alerts once a log receiver is provisioned.

Final C: free45,805,821,952 bytes (~42.7GiB), above30GiB. No image builds/downloads
or dependency installs occurred. All resources/evidence remain; no cleanup or
Docker configuration/service restart beyond owned new fixtures.

## CI and adoption plan

Implemented evaluation entry: `scripts/ci/integration.py`. It validates pinned
candidate provenance, private state/current resource ownership and budgets, then
uses fresh reviewed bootstrap/current tests. Resume requires matching private
state, successful prior evidence and current ownership; it cannot select arbitrary
legacy IDs or skip the initial test gate without a validated state. State writes
are atomic. Explicit continuation after the Redis failure permits independent
work but retains overall failure. `Dockerfile.ci` now includes only the missing
public Node/Docker metadata and alert config consumed by security tests.

Default workflow permissions, full-SHA Actions, isolated services, mock-provider
guards, no-cache/no-upload/no-deploy and required image/recovery gates are unchanged.
Hosted Actions were not run. Existing production Python/CI image gates are not
declared green from a clean candidate. Current source adds a stronger replay gate.

Proposed adoption, **requiring separate approval**:

1. Resolve B6-REDIS-REPLAY using a verified supported upstream-fixed image/version
   or reviewed backport. Approve acquisition/evaluation only on fresh synthetic
   resources, keep default user disabled/restricted and do not alter originals.
   Re-run native MULTI and ARQ pending-job restart checks before accepting recovery.
2. Review replacing root/backend production recipes with the already evaluated
   pinned Alpine candidate recipe. Preserve Python3.12, uv/hashed app dependencies,
   native wheels, UID10001/read-only/cap-drop/no-new-privileges, app/migration/health
   contracts and private media. Do not add pg_dump/glibc/pip to production merely
   to satisfy test tooling. No replacement is performed here.
3. Review CI's paired Alpine application/glibc PG-client evaluation path, or
   separately authorize an Alpine-compatible client test image and validate its
   exact packages/hash-locked bootstrap and all original tests. Never blindly
   inherit the Debian apt/copy recipe from Alpine. Required audits/scans remain.
4. Rebuild only after approved source/pin adoption and a fresh peak-storage budget;
   scan exact resulting app/worker/frontend IDs and rerun affected checks. Current
   source recipes differ from existing immutable artifacts; no existing tag is
   overwritten or automatically published.
5. Rollback keeps prior source recipes/pins and all exact image IDs/evidence. Roll
   back only newly approved application artifacts after schema/ledger compatibility
   review. Never automatically start old vulnerable legacy apps, restore original
   data, replay old queues or reverse migrations. Original recovery is separate.
6. Complete legacy containment/encrypted backup/credential recovery, TLS/monitoring/
   alert/off-site/PITR and actual hosted-CI/production validation before release.

## Exact files changed this session (22)

- `Dockerfile.ci`.
- `scripts/ci/integration.py`, `integration_inside.py`, `dependency_integrity.py`,
  `synthetic.py`, `runtime_probe.py`.
- `tests/test_integration_evaluation.py`, `test_dependency_integrity.py`,
  `test_ci_security.py`, `test_backup_rehearsal.py`.
- `docs/development/batch6-integration-adoption.md`,
  `batch6-integration-resources.json`, `batch6-finalization.md`.
- `docs/project-context/CURRENT_STATE.md`, `CONTEXT_INDEX.md`, `TECHNICAL_AUDIT.md`,
  `OPERATIONS_RUNBOOK.md`, `ARCHITECTURE.md`, `DEVELOPMENT_GUIDELINES.md`,
  `FEATURES_AND_STATUS.md`, `CODEBASE_MAP.md`; `README.md`.

Ignored private `.venv` helper/log/archive/state files are local evidence only.
No secrets/customer artifacts are added to Git. No production Dockerfile/base pin,
application business/auth/provider behavior, schema or frontend feature is changed.
No commit, push, deploy, publication, real rotation or roadmap Batch7 work.

Final source-hash comparison confirms production Dockerfiles, frontend source,
Python/Node pins, workflow and dependency locks were preserved. Git whitespace
checks and checked documentation links pass. The attempted official7.4.13 release
URL returned404 at review; this is not evidence that an unreleased branch build
is an acceptable replacement. Verify an actual supported release/backport and
approve its isolated acquisition/testing before changing Redis runtime policy.
The only other cached official Redis tag is7-alpine declaring7.4.7 (image
02f2cc4882f8bf87c79a220ac958f58c700bdec0dfb9b9ea61b62fb0e8f1bfcf),
older than the affected pinned7.4.12. It is not a verified fixed alternative and
was not started, substituted or downgraded to.
