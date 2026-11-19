# Batch 7A: reproducible CI and synthetic-only verification

2026-11-11, Asia/Bangkok. Branch `feature/v7-development`; unchanged baseline
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`. Earlier uncommitted recovery and
simulator remediation are preserved. No commit, push, deployment, image publishing,
history rewrite, legacy access/rotation/migration or Batch 7B work occurred.

**Implemented:** universal Python 3.12 locking, integrity-checked installations,
supported pinned Actions, fresh private synthetic test infrastructure, provider
egress controls, workflow policy tests and deterministic fixture browser controls.
**Local checks pass as detailed below; no GitHub-hosted run is claimed.**

## Recovery boundaries

Preflight verified all five originals stopped/restart=no and unchanged original
volume metadata. No active consumer of original PostgreSQL/Redis volumes existed.
All 21 pre-existing containers were recorded before edits. Step 2H's PG/Redis were
already stopped with exit 255 at `2026-11-11T03:52:26Z`, rather than the running
state in its dated report. That shutdown predates this batch; its cause was not
investigated. They were not restarted or repaired; their volumes, containers,
network and protected evidence remain retained.

Only new `tokoai-ci-<random>` resources and independently generated synthetic
credentials were used. No old `.env`, JWT/provider credential, fixture export,
database volume, Redis queue or native Windows database was used. No database
host port was published. Original-data classification, encrypted backup gates,
real credential recovery and unknown remote/provider exposure remain unresolved.

## Dependency decisions and integrity

- `pyproject.toml` declares the supported **Python >=3.12,<3.13** range and
  reviewed dependencies. Existing direct versions are preserved; SQLAlchemy is
  explicitly **>=2.0.54,<2.1**, locked at **2.0.54**. There is no ORM/API migration.
- `uv.lock` records universal platform resolution and artifact SHA256 hashes.
  Initial resolution used Step 2H's sanitized tested-version constraints, then
  removed that private prerequisite. The repository inputs/lock are self-contained.
  Existing legacy Google SDK dependencies are retained pending a separate import/
  removal review; the native GenAI architecture is unchanged.
- `requirements.txt`, `requirements-tools.txt` and `requirements-bootstrap.txt`
  are derived hashed exports for application/tests, isolated CI tools and pip
  respectively. `scripts/ci/locks.py` checks lock freshness offline and exact
  export agreement. CI/installations use `--require-hashes --only-binary=:all:`;
  no arbitrary source-distribution build is accepted.
- Python, PostgreSQL/pgvector, Redis and uv Docker inputs use verified immutable
  digests. Backend images build a locked `/opt/venv`, copy it to the same runtime
  path, run pip check and retain non-root/read-only deployment behavior. Neither
  application startup nor image build migrates a database.
- The initially available **uv 0.11.26** failed the tool audit with
  **PYSEC-2026-4321 / GHSA-hq85-5cpj-mr62 (HIGH)**, concerning a compromised
  certificate trust chain. The isolated tool, required version and Docker
  installer were updated to verified **0.13.4**, with no advisory exclusion.
  [Official uv advisory](https://github.com/astral-sh/uv/security/advisories/GHSA-hq85-5cpj-mr62)
  confirms the fixed version. The pre-existing global workstation uv executable
  was not modified; project commands must use the patched isolated tools.
- `scripts/ci/audit.py` audits **all 100 locked distributions**, including
  conditional dependencies for other platforms. A Windows-only requirements
  audit would omit Linux's uvloop. Final all-platform audit: **zero advisories**.
  Separate local application/tool audits also report zero.
- Frontend package versions and SRI artifacts are unchanged. Existing
  `package-lock.json` remains authoritative; Node **24.22.2** and npm **11.19.1**
  are enforced. The only lockfile edit is the root npm engine contract.
  `.npmrc` enables engine-strict/save-exact; clean installs disable dependency
  lifecycle scripts. Registry/SRI/root-contract checks supplement npm ci.
  Full npm audit: **zero info/low/moderate/high/critical**. Existing bundled
  ESLint peer-metadata warnings remain visible, not suppressed.

Lock update procedure: use the isolated hash-installed tools on Python 3.12;
review a targeted `uv lock --upgrade-package <name>` change, export with
`python scripts/ci/locks.py --write`, check with `python scripts/ci/locks.py`,
audit all platforms and rerun the affected checks. Do not use global unpatched uv,
blind full upgrades, `npm audit fix --force`, legacy peer flags or `uv sync` against
the retained workstation `.venv`. See the
[official uv locking/sync guidance](https://docs.astral.sh/uv/concepts/projects/sync/)
and [Docker guidance](https://docs.astral.sh/uv/guides/integration/docker/).

## CI design and security review

Triggers: pull requests and pushes to `main` / `feature/v7-development`.
Permissions are `contents: read`, with cancellation groups and bounded job times.
There is no pull_request_target/workflow_run execution, self-hosted runner,
production environment/secrets, writable token, deployment/publish step,
artifact upload or persistent cross-PR dependency cache. Checkout credentials
do not persist. Fork PR code runs only in fresh GitHub-hosted job contexts;
repository branch protection/approval settings were not changed or verified.

All action refs were resolved through official GitHub metadata and pinned to
full commits. Their action.yml files explicitly use Node 24:

| Action | Verified v6 commit |
|---|---|
| checkout | `d23441a48e516b6c34aea4fa41551a30e30af803` |
| setup-python | `ece7cb06caefa5fff74198d8649806c4678c61a1` |
| setup-node | `249970729cb0ef3589644e2896645e5dc5ba9c38` |

Older tags were replaced after checking GitHub's
[Node 20 removal notice](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/).
Automatic setup-node package caching is explicitly disabled. Current GitHub-
hosted runners with Node 24 action support are required; remote compatibility
has not been exercised. Actionlint **1.7.12** downloads are SHA256 checked against
official release metadata; only the named binary is read from its archive.

Four job responsibilities:

1. **Policy/locks/audit:** fresh isolated hash-locked tools, offline lock/export
   verification, npm registry/SRI checks, workflow policy, actionlint and an
   unsuppressed all-platform dependency audit.
2. **Backend:** the same `scripts/ci/synthetic.py` used locally builds a curated
   source-only context, creates new PG16/pgvector + authenticated Redis, an
   Internal=true network and new volumes, with no published ports/restart=no.
   Test-only random secrets are generated privately and never printed.
3. **Compose:** retains the startup/readiness/restart/persistence rehearsal,
   now requiring explicit synthetic mode, a UUID project, fresh secret files,
   internal-network/restart=no overlay and rendered-plan validation before up.
   Host environment values cannot select an old secret directory or app mode.
   This job is configured/static-checked, not locally executed as a full stack.
4. **Frontend:** Windows 2025 / Ubuntu 24.04 install the npm lock without
   dependency scripts; explicit typecheck, lint, unit tests and production build
   fail independently through a fail-fast launcher. Audit runs separately.
   Linux additionally requires fixture-only real Chromium flows; no silent skip
   is accepted by that CI entry point.

### Synthetic runner behavior

The source allowlist excludes Git, environment files, uploads, old evidence and
data. Root Docker ignores also exclude nested env/private-key/dump/data-export
files. Docker access is limited to a local Unix/named-pipe endpoint. Before
signaling a created container, the runner rechecks its immutable ID, per-run
label, restart policy and mount boundaries. No Docker socket is mounted.

Only the new PG owns the private network endpoint; Redis and test runners share
that new namespace so existing strict localhost fixture checks remain intact.
Localhost never reaches native PostgreSQL or a legacy service. The test runner
is non-root/read-only/cap-drop/no-new-privileges, with bounded memory/tmpfs and a
private results bind. Python DNS/TCP outside that namespace is denied, including
in the mocked ARQ child. Disabled provider adapters and existing tenant/payment/
stock/policy/session checks remain unchanged. No live provider/model call ran.

The server identity and zero user objects are checked before current guarded
Alembic bootstrap. Head **20261109_0006 / 18 model tables** is verified; all model
tables are initially empty. That new migrated database is renamed to
`tokoai_fixture_test`, with two generated AI-paused owners/one shop each.
A second empty `tokoai_payment_test` on the same new server preserves migration
fixtures' empty public schema. No database is overwritten/stamped/deleted.
UUID schemas and disposable synthetic restore databases remain retained.

Fresh Redis DB15 starts empty; application DB0 and fixture queues are independent
of all old Redis data. All external services are mocked/disabled. Normal Redis
SIGTERM and PG SIGINT shutdown follow tests; no automatic SIGKILL fallback or
global cleanup/prune is used. Local artifacts/volumes are retained, stopped.

### Browser reliability and isolation

The launcher sanitizes inherited configuration, refuses frontend `.env*` files,
enforces pinned Node/npm and places that Node first for child commands. Test/build
Normal Node TCP/DNS-lookup APIs are limited to loopback; Chromium intercepts API traffic with
fixtures and rejects foreign requests. The standalone server must announce its
own readiness; another process on port 3100 cannot masquerade as this server.
Per-run artifacts preserve earlier screenshots and profiles.

Full-page navigation now waits for DOMContentLoaded for the exact loader;
predicates do not evaluate a missing/loading document body. Chrome's expired
Fetch handle is accepted only with matching Network cancellation or confirmed
replacement of that frame's document loader. Missing/unrelated evidence and
ordinary assertion/protocol errors still fail; six new negative/ordering unit
cases cover this distinction. No product page, auth behavior or design changed.

## Local verification

All results below are **local**, not a successful GitHub Actions run.

| Check | Result |
|---|---|
| Final complete fresh Linux/container backend suite | **354 passed, zero failures/errors/skips**, including 22 CI security regressions; head 0006 |
| Earlier full fresh runs during implementation | 348 and 353 passes/no skips; retained separately, not added to final total |
| Migration/fixtures | Real empty bootstrap, base/head/incremental/negative Alembic paths, two generated owners/shops, AI paused |
| PostgreSQL/Redis/worker | Concurrent checkout/cancellation/settlement, tenant/session/CSRF, inbound/outbox idempotency, real Redis limits/debounce and mock-backed actual ARQ crash recovery |
| Synthetic recovery test | Real PG16 pg_dump/pg_restore of generated fixtures only, tenant constraints and uncertain outcomes preserved; no original backup |
| Installed dependencies/syntax | Linux runtime pip check/AST passes; separate fresh Windows Python 3.12 hash install and pip check pass |
| Frontend clean install | Pinned Node/npm npm ci with ignore-scripts passes; existing peer warnings visible |
| Frontend type/lint/build | TypeScript, zero-warning source lint and production standalone build pass |
| Frontend unit suite | **28 passed**, zero failures/skips, including six cancellation/document-disposal negative/ordering cases |
| Real Chromium fixture flows | **Nine passed twice consecutively**, zero failures/skips, after document lifecycle/cancellation fixes; no backend/provider connection; counts are not summed |
| Full npm audit | Zero vulnerabilities at every severity |
| All-platform Python/tool audit | 100 locked distributions, zero advisories after uv fix |
| Workflow validation | Security policy + SHA-verified actionlint pass; shellcheck is not enabled/claimed |
| Compose static validation | Five rendered services; fresh project/volumes, internal network, no data host ports; POSIX sh syntax passes; no services started by this check |
| Git/data preservation | Original and Step 2H metadata comparisons pass; final details below |

Initial failures were not hidden: universal requirements compilation first tried
unsupported future Python versions, so explicit project metadata/uv.lock replaced
that draft approach. The old system Node/npm were rejected by engine-strict; the
launcher was corrected to use the pinned runtime. Windows preload backslashes
needed normalized paths. One sequential pip build was canceled by its uniquely
verified client PID before data resources existed, then replaced by the pinned
uv build. The uv audit failure was fixed without exclusions; one PyPI timeout
was retried. A browser start overlapped an unfinished build and failed on an
incomplete standalone module; subsequent runs were sequential. Repeated browser
checks exposed the canceled-interception and document-readiness races addressed
above. One direct unit invocation used repository root instead of frontend cwd;
it was corrected without changing product code or its tests' assertions.

Unverified: actual GitHub-hosted runners/permissions enforcement, Linux frontend
execution in this batch, full Compose/Alpine application startup and persistence,
image/OS vulnerability scanning, live providers, production TLS/monitoring/load,
encrypted original/off-site backup or any merchant cutover. These remain release
gates; static configuration and local backend containers do not prove them.

## Final preservation and retained evidence

Final metadata verification: `2026-11-11T05:41:17.714912Z` / **12:41:17 Bangkok**.
All **21 pre-existing container records** match this batch's preflight, including
the five originals stopped/restart=no. Original volume metadata/mount references
and `tokoai_default` identity/zero endpoints are unchanged. Step 2H's new volumes
retain their creation timestamps/run labels; its Internal=true network has no
active endpoints. No old volume was mounted/accessed, so byte-level database
integrity is not inferred from metadata. Native services were never controlled
or queried for business data. No claim is made that native port 5432 is closed.

All nine newly created data/test containers (three full test runs) are now exited
0, no OOM, restart=no, with zero published ports. Their six new volumes and three
Internal=true networks are retained; networks have no active endpoints. No
container is left running. The first canceled build created no data resources.
Final free capacity is approximately **20.06 GiB**; the runner required at least
10 GiB free before each setup. This does not satisfy the old encrypted-backup
storage gate or authorize an original copy.

Final run identities:

```text
Project: tokoai-ci-d95c6142ffc3
PostgreSQL: daa3c6c0c75d1b8bde9ccee31228ff116e5542f332649830cc8e1432458c87c6
Redis: 5e2710efe896d93d6d400fceecf5d71aecfb54ee1274ae903a6c60465ef9fda5
Runner: 7efa2615f0a15d9ad29f6ed43c159597c8e28fff4ee6429649174b8317ffcd1a
Network: e61963e63535013e6ac3ff8ab43fac5b78ba0333887436a24c2df48fc8289d15
Volumes: tokoai-ci-d95c6142ffc3-pgdata, tokoai-ci-d95c6142ffc3-redisdata
Runner image: sha256:9137752f684d9fc5d0bf6c89662a96adb0f23db30abfa42cb071e69752e02f32
Private evidence: .venv/tokoai-ci-u9re0lyx/
```

Earlier retained successful runs: `tokoai-ci-5dd0fe7c9c88` under
`.venv/tokoai-ci-tkp3h_k8/` (348 tests) and `tokoai-ci-98e8e7b84809` under
`.venv/tokoai-ci-w_nw22de/` (353). No counts are added together. The final run's
private JUnit/source manifest/aggregate summary prove the 354-test tree; its
113 app/migration/test/CI Python files parse and installed pip check passes.
106 files from the original source manifest still match byte-for-byte, excluding
only intentionally changed requirements. Product app/model/migration/UI source
diffs remain empty. Branch/HEAD and earlier recovery edits are preserved.

Sanitized `.venv/batch7a-{before,after,final-verification}.json` records all exact
IDs and preservation checks. Private per-run logs, fake backups/restore data,
new Windows/tool environments and `.venv/ci-browser-*` evidence remain ignored;
none is uploaded or added to Git. Original Step 2H evidence was not overwritten.
Only new private-directory ACLs were set; no host-wide policy/service change ran.

## Exact implementation files

- `.dockerignore`, `.github/workflows/ci.yml`
- `pyproject.toml`, `uv.lock`, `requirements.txt`, `requirements-tools.txt`, `requirements-bootstrap.txt`
- `Dockerfile`, `Dockerfile.backend`, `Dockerfile.ci`, `Dockerfile.frontend`, `compose.ci.yml`
- `scripts/compose_rehearsal.sh`
- `scripts/ci/pins.json`, `scripts/ci/locks.py`, `scripts/ci/audit.py`, `scripts/ci/actionlint.py`
- `scripts/ci/workflow_policy.py`, `scripts/ci/compose_policy.py`
- `scripts/ci/synthetic.py`, `scripts/ci/inside.py`, `scripts/ci/sitecustomize.py`
- `scripts/ci/frontend.mjs`, `scripts/ci/node-network.cjs`
- `tests/test_ci_security.py`
- `frontend/.npmrc`, `frontend/package.json`, `frontend/package-lock.json`
- `frontend/tests/browser-smoke.cjs`, `frontend/tests/browser-interception.cjs`, `frontend/tests/browser-interception.test.cjs`
- `AGENTS.md`
- `docs/project-context/BATCH_7A_REPORT.md`, `CURRENT_STATE.md`, `CONTEXT_INDEX.md`
- `docs/project-context/DEVELOPMENT_GUIDELINES.md`, `OPERATIONS_RUNBOOK.md`, `TECHNICAL_AUDIT.md`
- `docs/project-context/SECURITY_RECOVERY_PLAN.md`, `CODEBASE_MAP.md`, `ARCHITECTURE.md`

No app handler/service/model, reviewed migration or frontend product component
was edited. Prior simulator/recovery modifications are not attributed to 7A.
All local configuration/results, fake dumps and generated data remain ignored
under new private `.venv/tokoai-ci-*` roots, not tracked or uploaded.

## Remaining risks and exact next batch

Python/npm versions and artifacts are reproducible; apt packages, complete OS
images and hosted-runner image contents are not a bit-for-bit locked operating
system. Other architectures are unverified. The older global workstation uv,
retained legacy images/credentials, Node security-release follow-up and prior
provider/operations/legacy reconciliation risks remain outside this approval.
Use the patched project tools; do not mistake zero package advisories for release
approval or incident closure. No new migration is required: head remains 0006.

**Recommended Batch 7B:** after owner review/authorized Git operations, verify
this workflow on GitHub-hosted runners and run the private Compose/Alpine/image
security rehearsal on disposable infrastructure. Verify the officially published
Node 24 security patch and remediate runtime/image findings before release.
Keep original recovery and provider contract/sandbox work separate; no Batch 7B
implementation or live integration is authorized by this report.

The Node preload is a test guard, not an OS firewall for arbitrary native addons
or subprocesses. It supplements source review, locked installs/no dependency
scripts, absent provider credentials and fixture interception. Backend Python
guards are additionally enclosed by the internal Docker network. Neither guard
is represented as a sandbox against a malicious host/Docker administrator.

**Stopped after reporting.** No production provider credentials, legacy data or
real account/session state was changed. No deployment, Git write or 7B started.
