# Batch 7B: Docker runtime and CI readiness

2026-11-11, Asia/Bangkok. Branch `feature/v7-development`, unchanged HEAD
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`. Batch 7A/recovery changes were already
uncommitted when this batch began; they remain preserved. No commit, push,
deployment, registry publication, real credential rotation, original-data access,
history rewrite or Batch 7C occurred.

**The isolated application stack and regression checks pass. Release is blocked
by backend/worker image findings, the pending official Node security patch,
legacy credential recovery and unverified hosted CI/providers/production operations.**

## Implementation

- Added `scripts/ci/runtime.py` and `runtime_probe.py`: one shared local/hosted
  Compose rehearsal using a unique project, curated build context, generated
  test-only secrets, fresh volumes, an internal network and **no host ports**.
  Reviewed empty-database migration, actual API authentication/tenant/commerce/
  messaging probes, normal shutdown and persistence recovery share one path.
  Resume never reinitializes a populated database. Only the owned project can
  be stopped; failures retain private diagnostics and resources.
- `scripts/compose_rehearsal.sh` invokes that harness. GitHub CI requires its
  `--scan` gate, allows 45 minutes, retains full-SHA Actions, contents-read only,
  no stored checkout credentials, secrets, uploads, deployment or registry login.
- Added checksum-pinned Trivy 0.76.2 for Windows/Linux and `image_scan.py`.
  It scans exact local runtime image IDs through binary-safe Docker archives,
  never uploads images, prints counts only, protects raw reports, and fails for
  **any HIGH/CRITICAL or embedded-secret finding**, including unfixed findings.
  Temporary scanner archives are removed; no advisory exclusions were added.
- Pinned all Node image stages to the verified 24.22.2 Alpine digest. Removed
  npm/yarn installers from the standalone runtime, eliminating its six HIGH
  findings and other unused installer dependencies. Build-stage npm remains
  locked; a BuildKit package cache retains npm integrity verification.
- Updated runtime zlib1g in both backend Dockerfiles, fixing two HIGH Debian
  findings. Removed unused global pip/setuptools/wheel and ensurepip bundles;
  the locked `/opt/venv` and pip 26.3 remain, with pip check required.
- API and worker startup reject active synthetic/test/crash controls outside
  explicit APP_ENV=test. Test bootstrap also requires TOKOAI_SYNTHETIC_ONLY=1,
  the expected private hostname/database, and an empty database before migration.
  The fixture-secret generator requires the same explicit test mode. Removed
  the unused static Alembic credential URL; actual env.py uses settings.
- Compose CI removes app ports as well as data ports and supplies an independently
  generated fixture webhook secret. Strengthened policy/regression tests reject
  published app ports and missing synthetic controls. The Python health-check
  timeout is now 15 seconds: it previously could kill the worker probe after
  five seconds despite the probe's existing nine-second I/O budget.
- Fixture browser startup failures now retain stderr in local test evidence;
  product UI, authorization, CSRF, payments, stock, outbox and providers are unchanged.

## Safety and preservation

Before operations, recorded all **30 pre-existing containers** and the two
original volume identities. Final whitelisted metadata matches all 30 exactly,
including Step 2H and Batch 7A resources. Original five TokoAI services remain
stopped/restart=no. Original PostgreSQL/Redis volume metadata and original
network identity are unchanged, with no active original-network endpoints or
source-volume consumers. No original volume was mounted/opened/copied/queried.
Native services, WSL, global Docker/firewall configuration were not changed.

Final inventory has 41 stopped containers; all new and five legacy TokoAI
containers have restart=no. Unrelated projects retain their prior restart
policies. New data/API/worker services exit 0; the Node server exits 143 on the
requested SIGTERM (no forced kill). The retained initial failing test runner
exits 1; the final runner exits 0. No new OOM, SIGKILL/137 or exit-255 event occurred.

Only newly created private directories under ignored `.venv` hold generated
secrets, fixtures and diagnostics. Windows inheritance is disabled there, allowing
operator/SYSTEM/Administrators only. This is access protection, **not encryption**;
these are synthetic resources only. Legacy encrypted-backup gates remain intact.
Initial free space was 19.51 GiB; 11.93 GiB remained before the final test build.
No host data port was published. All provider secrets are absent or deliberately
invalid fixture values; provider adapters remain disabled and AI is paused before
jobs are enqueued. The full-stack network has Internal=true; regression Python/
frontend runners additionally deny external network I/O. These checks are not
live provider evidence or a packet-capture audit.

### Step 2H exit 255

Compared only existing sanitized snapshots: PG/Redis finished at
`2026-11-11T03:52:26.317/318Z`, about 0.6 ms apart, with OOM=false,
restart_count=0 and restart=no. Their start times and later stopped metadata are
unchanged. A shared runtime interruption is plausible; the cause is **unknown**.
No Step 2H container was started, repaired or queried and no data/log inspection
was used to infer a cause.

## Executed verification

| Check | Final result |
|---|---|
| Linux Docker builds | Backend, worker and Alpine standalone frontend built successfully |
| New PG16/pgvector + authenticated Redis + FastAPI + ARQ + Next | All five healthy on private network, zero published ports |
| Migration/fixtures | Empty new database to 20261109_0006, 18 model tables; synthetic independent owners/shops; no stamping |
| Actual runtime/API probe | Login; HttpOnly cookie/CSRF/logout/revocation; foreign tenant denied; checkout replay; cancellation restores exact stock once; direct PAID rejected; owner attestation only; paid cancellation rejected |
| Messaging | Signed duplicate input becomes one durable event; repeated manual reply one outbox; delivery disabled; AI generation not started |
| Graceful recovery | Database receipt/stock, Redis AOF marker, private-media fixture and all application readiness preserved |
| Complete backend pytest | **378 passed, zero failures/errors/skips**, on a second entirely fresh synthetic stack |
| Real infrastructure regressions | PostgreSQL concurrency/schema reconciliation/tenancy/payment/outbox; Redis rate limits/debounce and mock-backed actual ARQ crash recovery; synthetic backup/restore tests |
| Dependency/syntax | Linux pip check passes; 118 Python files parsed in runner; final current source AST check 119 files passes |
| Native Windows frontend | Pinned Node 24.22.2/npm 11.19.1; typecheck, lint, **28 units**, production build pass with external Node I/O denied |
| Alpine frontend build gates | Typecheck/lint/28 units/full audit/build pass inside actual Linux image builder |
| Chromium fixtures | **9 passed**, zero skips; isolated mock APIs only, after completed standalone build |
| Dependency integrity/audits | Universal lock/hashed exports/npm SRI agree; all 100 Python distributions audit zero; full npm audit zero |
| Workflow | Least-privilege policy and checksum-verified actionlint pass; separate shellcheck is not enabled |
| Image gate | **Fails correctly** on remaining backend/worker HIGH findings; frontend HIGH/CRITICAL zero |
| Source/history scanning | Redacted Gitleaks 8.30.1 scan described below; historical weak-default exposure remains open |
| GitHub-hosted Actions | **Not executed**: no push or hosted result is claimed |

Observed failures were retained: npm download ECONNRESET recovered on a clean
retry without force flags; initial commerce fixture lacked qualified Customer
identity and was rejected (fixed fixtures, no weakened guard); first recovery
worker health probe exceeded five seconds (timeout corrected and recovery passed);
initial pytest had one outdated Compose-policy fixture (373 tests/one failure,
then updated fixture + image-gate tests yielded 378/0). The workstation's global
Node 24.12.0 was refused, then the approved pinned runtime passed. One browser
launch failed to open its debug endpoint (all nine hook failures); a sequential
post-build rerun passes all nine. An initial image scan attempt failed during
recovery; the complete final scan targets the final recorded immutable IDs.

## Image security

Full sanitized package/advisory/version/remediation inventory:
[BATCH_7B_IMAGE_FINDINGS.json](BATCH_7B_IMAGE_FINDINGS.json).
Counts below are package/advisory occurrences, not distinct CVEs.

| Final application image | Critical | High | Medium | Low | Unknown | Secrets |
|---|---:|---:|---:|---:|---:|---:|
| Backend | 0 | 104 | 97 | 87 | 15 | 0 |
| Worker | 0 | 104 | 97 | 87 | 15 | 0 |
| Frontend | 0 | 0 | 1 | 0 | 0 | 0 |

Backend/worker share 121 distinct reported advisories and 23 HIGH package names;
most HIGH entries have no fixed Debian version in the scan. Examples include
util-linux/bsdutils/mount/login/libblkid/libuuid, Kerberos libraries, libacl,
ncurses and Perl. Do not equate a clean pip audit with a clean OS image. The
fixed zlib findings were CVE-2026-76844/CVE-2026-85091, upgraded to
`1:1.3.dfsg+really1.3.1-1+deb13u1`.

The HIGH setuptools CVE-2025-47273 is still reported from a pip embedded SBOM
(`AnalyzedBy=sbom`, version70.3.0), despite no importable setuptools or installed
setuptools dist-info in the image. A volume-free/network=none verification found
that version in locked pip's bom.cdx.json. This requires upstream inventory
resolution; it is **retained, not suppressed or subtracted** from the gate.
See the [upstream Trivy discussion](https://github.com/aquasecurity/trivy/discussions/11031).

Frontend's remaining MEDIUM is zlib CVE-2026-4738, installed1.3.2-r1,
reported fixed1.4-r0. No Alpine distribution/base migration was forced.
PG/Redis images were digest-pinned and operationally tested; they were **not
included in this application-image vulnerability scan**.

Official Node index was checked again at **2026-11-11 08:12:30 UTC**:
latest24 is **24.22.2**, npm11.19.1. The announced November11 HIGH security patch
was not published at that check. No unreleased version was invented.
[Official release index](https://nodejs.org/dist/index.json),
[official announcement source](https://github.com/nodejs/nodejs.org/blob/main/apps/site/pages/en/blog/vulnerability/november-2026-security-releases.md).
Patch all runtime/CI/container pins and revalidate once the release is verified.

### Exact final runtime images

- Backend: `sha256:b4be42c2bde10f9629065f01bbf2d3ac062bef06eef93adb2bd882dc869835b7`
- Worker: `sha256:2eccb849020ac7473afb6cc6df3d07d62ef004f63b3ef6eaf7b51039b97117ae`
- Frontend: `sha256:e69ba9901d3dfcd6a03bf3c59d41be0ff5225bc4f205ca7c132129c23f8973c2`

Backend/worker run UID10001, frontend UID1000. All three have read-only root,
cap_drop=ALL, no-new-privileges and writable private media/tmp/cache only. Actual
runtime SQLAlchemy2.0.54/FastAPI0.141.1/ARQ0.28.0/pip26.3 and
Node24.22.2/Next16.4.6/React19.3.1 match the reviewed inputs. Official data-image
entrypoints retain their required initialization behavior; Config.User is blank,
so the application non-root statement must not be generalized to data images.

## Git review and next action

Source scan includes tracked and nonignored untracked candidates, excluding
ignored private evidence; redacted current-source and reachable-history Gitleaks
scans found no detector matches. Known historical low-entropy administrator,
JWT, webhook/database defaults remain incident findings: scanner zero does not
prove absence, revoke exposure or remove ancestors. Rotation/recovery is still
required where active use cannot be ruled out. A new push makes that ancestry
available to remote readers; do not declare it safe solely from scanner output.
The final scan covers all 284 tracked/nonignored source candidates. A transient automatic-approval service Bad Request prevented one scan invocation; the identical scoped retry proceeded through normal review. No private keys/dumps/customer exports/new credential files were identified in
the proposed source inputs. Removed static Alembic URL was a development default,
not a real credential rotation.

[BATCH_7B_REVIEW_MANIFEST.md](BATCH_7B_REVIEW_MANIFEST.md) lists every Batch7B
changed path and every pending path versus HEAD, distinguishing prior work.
Before approval, review code diffs, source inputs and operational-document privacy.
Keep all .venv/env/secrets/scanner raw reports/tars/databases out of Git; selectively
stage reviewed paths rather than `git add .`. Then inspect cached diff/whitespace,
rescan staged content and recheck branch. No upstream is currently configured
for feature/v7-development. After **separate explicit approval** only: create
reviewed commit(s), then `git push --set-upstream origin feature/v7-development`.
No remote-history rewrite is proposed. A hosted run must actually complete;
its required image gate is currently expected to fail and must not be weakened.

Next recommended work is a separately approved image/base remediation and
published-Node-patch verification pass, plus review of the explicit Git manifest
and incident exposure before any push. Hosted CI verification follows approved
Git operations. Provider contracts/sandboxes, TLS/monitoring/off-site recovery and
protected legacy backup/credential recovery remain release blockers. No automatic
legacy cleanup or Batch7C is authorized.

## Private evidence and retention

Full stack: `.venv/tokoai-ci-il2rffe2` (runtime state, private build/probe/recovery
logs, aggregate scan/runtime summaries). Final backend: `.venv/tokoai-ci-bivy7vd5`
(378-test JUnit, migration/pip/restore evidence). Initial failed fixture suite:
`.venv/tokoai-ci-0h4cexul`. Scanner verification/baselines:
`.venv/tokoai-ci-xc3b6s11`. Preservation/source/upstream metadata:
`.venv/batch7b-*.json`; frontend/browser logs: `.venv/batch7b-*.log`.
Do not upload these directories. Retain until owner review; subsequent cleanup
may target only exact owned synthetic IDs/files with scope verification. Keep
original incident evidence and earlier Step2H/7A resources. This batch deleted
only its ephemeral helpers and newly generated scanner archives, not databases,
volumes or original containers/images.
