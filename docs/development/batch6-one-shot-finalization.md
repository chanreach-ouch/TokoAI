# Batch 6 one-shot finalization - 2026-11-19

## Latest overnight execution - 2026-11-19

**PARTIAL:13 PASS /0 FAIL /14 BLOCKED /0 NOT_TESTED**, unchanged27 gates. New exact PostgreSQL16.16/vector0.8.7, patchedRedis8.4.8/zlib1.4 and current Alpine backend all scan clean across every severity and secrets. Fresh head0006/18-table initialization/HNSW, 655 application +2 native-client tests, worker/AOF recovery and complete synthetic restore pass;126 focused checks and scoped lint pass. Four hashed adoption/paired native CI patches remain unapplied.

The [overnight report](batch6-overnight-report.md) is the current detailed execution record; [verification](batch6-verification.json) separates fresh from retained evidence and [acceptance](batch6-acceptance.json) records all27 gates. Original5/volumes/network remain unchanged and off/restart=no. Final observed free46.96GiB; no cleanup, original access, Git publication/deployment or Batch7. Licensing, original encrypted recovery/rotations/containment, real operations/load, hosted CI and adoption remain blocked at explicit external/approval boundaries. Historical sections below retain their dates and are superseded for current status.

## Latest execution — 2026-11-16 (supersedes earlier scope below)

**PARTIAL:11 PASS /1 FAIL /15 BLOCKED /0 NOT_TESTED.** All27 requirements/statuses were reviewed without changing criteria. B6-11 stays **FAIL**: PostgreSQL16.16 with pgvector0.8.7 passes functional acceptance, but its exact image fails the unchanged security gate with **4 CRITICAL/140 HIGH/234 MEDIUM/192 LOW/11 UNKNOWN;0 secrets**. The candidate is rejected; canonical PG16.15 pins and production services remain unchanged. [Current evidence](batch6-verification.json), [machine checklist](batch6-acceptance.json).

- Implemented immutable PG selection/resume identity guards and a focused PG test group; added actual tenant-filtered HNSW ranking/rebuild checks. New isolated migrations reached head0006/18 tables,126 database tests plus2 real glibc-client backup tests passed with0 skips. Native16.16 service dump/restore, catalog/count/tenant/one-shop checks, current worker/HTTP readiness, pending-job recovery and restored-worker readiness pass. No original database or Redis volume was mounted/accessed.
- Two worker attempts failed and remain recorded. The harness now imports the API before worker startup, uses production heartbeat timing and waits boundedly for actual ARQ health/counter publication. Final strict worker/recovery/restore checks pass. No production worker behavior or failing assertion was removed. Optional nonexistent unit-test filenames failed collection twice; final confirmed files pass, and neither failed command is counted.
- Removed the mock Gemini source default and reject missing/whitespace configuration before SDK construction, including ambient Google credential fallback. Startup now requires an explicit GEMINI_API_KEY.38 focused host tests and9 current-source Alpine tests pass;9 proposal tests and scoped lint pass. Cached compiled app source is now stale in2 files; source-overlay tests are not a new production image/scan.
- Prepared an **unapplied/rejected** [pin review patch](postgres16-pin-review.patch), excluded from the adoption set. No unsafe image pin was adopted to improve the score. Redis8.4.8 replay evidence is retained; no newer8.4 patch/rebuild was verified and its MEDIUM remedy remains unbuilt. Existing recovery/network/TLS/monitoring/DR procedures were reviewed and reused, not recreated. Public firewall Docker Allow/native5432 observations remain; WSL query succeeds; no live containment occurred.
- Original5 container/mount/network/restart and original-volume metadata match; all7 new owned containers are inactive/restart=no and retained, as are test volumes/archives. Aggregate inventory124 containers/66 images/71 volumes/27 networks. Global initial container IDs changed concurrently, so unrelated preservation is not certified; Docera was not individually inspected or operated on. Final observation 2026-11-16T10:03:22.539410+00:00: **31.09GiB free**, above30GiB; the10GiB full-build forecast leaves21.09GiB and is blocked. No cleanup, credential rotation, host-network change, commit/push/history rewrite, deployment or roadmap Batch7.

New critical findings: SQLite CVE-2025-7458, libxml2 CVE-2026-6653, zlib CVE-2023-45853 and embedded Go stdlib CVE-2025-68121. Vendor-unfixed/deferred/inventory findings remain visible; none was suppressed or removed. Detailed package versions/statuses and private evidence identities are in the verification JSON. The source-only pin proposal requires coordinated CI/Compose review and a passing replacement image before use.

Remaining technical work: supported patched PG/app/Redis candidate builds/scans on adequate isolated storage; measured capacity/load. Remaining owner/external gates: Redis licensing, protected encrypted original-data roles/media/restore and rotations, effective target containment, actual domain/TLS/renewal/collectors/alert delivery/off-site keys/retention/PITR/DR, safe Git publication/hosted CI and environment-specific adoption/rollback. No approved safe hosted runner/publication path exists here. No original operations are bundled into technical validation.

**Smallest next action:** provision approved isolated build capacity with at least forecast+30GiB reserve (>=40GiB available for the existing10GiB envelope), then evaluate a supported patched PG16.16/pgvector candidate against the same strict image/runtime/restore gates. Do not apply the rejected pin patch or start Batch7.

Current session files: `app/agent/rag.py`, `app/config.py`, `docs/development/batch6-acceptance.json`, `docs/development/batch6-adoption-manifest.json`, `docs/development/batch6-credential-git-plan.md`, `docs/development/batch6-one-shot-finalization.md`, `docs/development/batch6-release-procedure.md`, `docs/development/batch6-verification.json`, `docs/development/postgres16-pin-review.patch`, `docs/project-context/CODEBASE_MAP.md`, `docs/project-context/CURRENT_STATE.md`, `docs/project-context/TECHNICAL_AUDIT.md`, `scripts/ci/integration.py`, `scripts/ci/integration_inside.py`, `tests/test_integration_evaluation.py`, `tests/test_model_credentials.py`.

## Previous verification record (retained; superseded where noted above)

**Batch6 remains PARTIAL:11 PASS,1 FAIL,15 BLOCKED mandatory gates.** Safe source/adoption preparation is complete for the scope below; production acceptance is not. No roadmap Batch7, deployment, original-data operation, real credential rotation, migration, commit, push or history rewrite occurred. The [machine checklist](batch6-acceptance.json) and [sanitized current evidence](batch6-verification.json) distinguish current checks from retained tests. A valid checklist is not independent operational attestation or authorization.

## Recovered state and preservation

Branch `feature/v7-development`, HEAD `2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab` are unchanged. Substantial existing uncommitted work was preserved. Today's snapshot finds **all five original containers stopped/restart=no**, superseding November13's running PG/Redis observation. Who changed their state between sessions is unverified; this task did not stop/restart them. At the final08:49UTC snapshot, all112 prior container metadata records and original volume/network metadata match; all68 prior volumes/26 networks remain. Metadata preservation does not certify source data bytes.

Final inventory:117 containers,65 image identities,69 volumes,26 networks. Five new validator containers are inactive/restart=no (four exited0, one never started); two official parser images and one unexpected anonymous Prometheus volume are retained. Two older unrelated Docera image IDs became uninspectable after the earlier08:31 snapshot; replacement `docera-web`/`docera-api` images were created08:42/08:44UTC. Their retained container records are unchanged, but **whole-host image preservation cannot be claimed**. Initiating operator/process is unknown; this task issued no image/tag deletion, build or repair of Docera. No deletion/prune/global cleanup, original mount, database/queue authentication, records, media read, live provider call or firewall/WSL/native-service change occurred.

C: free43,687,608,320→39,662,927,872 bytes (**40.69→36.94GiB**). Validator forecast3GiB left37.69GiB from its preflight, above30GiB; all observed checkpoints remained above the reserve. Storage growth includes retained tool images/volume/evidence and Docker allocation; no exclusive host-attribution claim. Current existing10GiB full-build envelope would leave26.94GiB and **fails** the30GiB projected reserve. No new application image build, broad migration/integration rerun or cleanup was attempted. New paired CI needs fresh build/scan execution on adequately provisioned isolated storage.

## Engineering delivered by phase

|Phase|Completed/reviewable result|Acceptance limit|
|---|---|---|
|A Redis|Rechecked public official8.4.8 manifest/digest; reviewed existing strict/core/nonroot/read-only/AOF proposal and capacity/recovery/license requirements|Production/license/capacity/old-data compatibility approvals pending; retained one MEDIUM remains|
|B Alpine|75 current app/migration files, requirements and recipe match exact cached candidate; coordinated musl application/glibc client/native-probe CI patch prepared|New recipe graph is not built/hosted or adopted; production Python base unchanged|
|C Original recovery|Complete existing RO/clone-only/encrypted roles/extensions/media/restore/RPO/RTO procedure reviewed and linked into rollout/DR sequence|No original backup/access/restore; protected storage/control/approval unresolved|
|D Network|Fresh listener/firewall/WSL metadata and precise scoped conditional commands/rollback prepared|Local observations do not prove external exposure or effective containment|
|E Git/credentials|Path/category-only current/history audit; environment/account/session/provider/Git remediation/publication sequence|No real rotation, remote access, publication or history rewrite|
|F TLS/monitoring/DR|Host proxy, private authenticated Prometheus configuration, executable alert fixtures, missing-scrape alert, operations/load/DR/rollback procedures|Only parsers/fixtures verified; no real HTTPS/certificate renewal/exporter/receiver/off-site/PITR|
|G CI/security|Fixed source allowlist omissions; retained operations/proposal inputs in CI; locks/audits/policy/actionlint and current/proposed Compose checks|No hosted CI; unadopted production runtime security and PG patch gates remain|
|H–I Package/validation|Three hashed unapplied adoption patches, source-only materializer,27-gate fail-closed checklist/validator and focused regressions|All mandatory operational gates still required; plans cannot substitute for deployment|

The CI source-copy fix includes scripts/ops, the exact reviewed template/fixture files and proposal inputs; it excludes environment files, media, Git metadata and installed dependencies. CI-only recipes now include the Git executable required by local patch-review tests; production runtimes do not gain it. The paired proposal preserves both actual pg_dump/restore tests in an independent pinned glibc runner, runs native checks plus all other tests on Alpine and supplies explicit **test-only** Redis64/128MiB bounds. Those values are not production defaults. Production Redis limit omission fails interpolation before any service starts. Canonical application/business/migration/frontend/lock bytes, provider-disabled adapters, tenant/payment/stock/session/policy/outbox/manual fulfillment and one-shop-per-owner rules remain unchanged.

## Exact verification and retained evidence

|Check|Result and scope|
|---|---|
|Current focused pytest|**165 passed,0 failed/errors/skipped**; private `checks-6.json`/JUnit; final nine proposal checks overlap this selection|
|Nginx parser|`nginx -t` exits0, UID101, read-only/cap-drop/no-new-privileges/networknone; generated .invalid hostname and synthetic certificate only|
|Prometheus|Configuration check, rule parse and three synthetic outage/missing/healthy fixture groups exit0, UID65534, no network/server/receiver|
|Compose|Current and isolated proposed render/isolation pass; missing required production memory setting refused; **no services started**|
|Security/tooling|Scoped Ruff/seven Python parses, pip check, offline uv0.13.4/hash/SRI lock checks, workflow policy and checksum-pinned actionlint pass|
|Current audits|All100 locked Python distributions and full npm audit:zero advisories; Node24.22.3/npm11.19.1 remain latest verified required24 metadata|
|Retained app/Redis tests|November13:509 Alpine application cases,519 unique cases across environments,93 Redis-targeted/157 overlapping host,18-table head0006 full synthetic restore; **not rerun today**|
|Retained frontend|November13:patched Node24.22.3 type/lint/28 units/build/nine fixture Chromium flows; frontend unchanged today; **not rerun**|
|Retained image scans|Alpine/backend and frontend zero vulnerabilities/secrets; Redis0 HIGH/CRITICAL/secrets,1 MEDIUM; **no fresh application/data-image scan**|

The immutable evaluated Alpine backend is `sha256:029f88e1a2d44f5c5f9c4e14688dfbd21483267a5444116ccc430a93dfbbb4c1`, frontend `sha256:299fcd0713dc389a8cf8b7170bdeb90ebd8245e85fe6cc81aaef9d5e1202bc38`, Redis amd64 manifest `sha256:35b3979c49e47dd206645bf8416fad4f93dd7527f925a6426a2594cf16bf6e63`. Registry manifest and config IDs are distinct and recorded separately. Tool-parser identities are in the evidence JSON; they are not production application candidates.

Failed intermediate attempts are retained: private-directory ACL creation was denied in the sandbox before secrets were written, then succeeded with scoped elevation; the initial proposal test run timed out after setup errors; missing copy inputs and Windows CRLF handling were corrected; final165 passes supersede those attempts. The first Prometheus container declared an unexpected anonymous volume, so ownership checks refused startup; a fresh tmpfs-backed attempt passes and the failed resource remains. First Compose assertion expected an integer but Compose emits a numeric string; typed normalization was corrected and fresh validation passes. No failure was counted as a pass, guard relaxed, test removed or evidence deleted.

## Security findings and release blockers

1. **FAIL B6-11:** fixtures/client source still pin PG16.15. Public pgvector pg16 now advertises16.16 (exact manifest/config IDs in release procedure/evidence), but it was not pulled/executed/scanned/adopted. Official release requires extension and affected-index review. No unsafe original upgrade is implied.
2. Redis's retained MEDIUM zlib finding remains unsuppressed; the signed-package proposal is unbuilt. License selection, measured memory/permissions,7→8 independent-copy compatibility and production adoption remain open. Historical normal-restart proof does not establish every power-loss/business-effect case.
3. Historical Debian source-runtime image findings remain failing; a clean cached Alpine candidate is not a green adopted production/hosted build. Full image/paired-CI validation is capacity-blocked here.
4. Native PostgreSQL owns wildcard5432; no6379 listener observed. Docker/WSL8000 is not attributable to stopped TokoAI backend. Broad Public Docker Allow rules remain; WSL recheck succeeds (Ubuntu stopped, docker-desktop running). External reachability unverified; no broad firewall edit justified.
5. Heuristic audit of18 local reachable/reflog commits/704 blobs finds historical credential categories, current template/test DSNs and a nonstandard Gemini literal of unknown validity. No tracked sensitive file or provider-token/JWT/private-key-shaped match; no active-validity/complete-DLP claim. Exact live rotations/session invalidation/Git publication review are mandatory.
6. Original encrypted backup/roles/media/restore, actual TLS/renewal, commissioned telemetry/alert delivery/on-call, encrypted off-site/key recovery/PITR, measured load/RPO/RTO, hosted CI and environment-specific deployment/rollback remain blocked. Broad Ruff and provider readiness were not re-audited or declared resolved.

## Concrete next actions and approvals

1. Review the [adoption manifest](batch6-adoption-manifest.json) and three unapplied patches. Arrange enough isolated storage for forecast+30GiB, then validate newly built paired CI and exact runtime/data images, including PG16.16/pgvector, Redis finding/ACL/replay and all affected restore/tests. Never attach old volumes or weaken scan policy.
2. Approve exact protected storage/key/access/operator window and original-data RO preservation/clone-only recovery/media checks using the [recovery procedure](batch6-legacy-recovery-procedure.md). Originals currently remain stopped. Separately approve only proven targeted [network containment](batch6-network-containment.md).
3. Approve environment/account/provider-specific [credential/session/Git remediation](batch6-credential-git-plan.md) after protected restore proof; review exact commit/ref set before any publication/hosted run.
4. Approve target domain/topology, TLS/receiver/on-call, encrypted remote retention/WAL/PITR and measured load/DR objectives; execute the [release and rollback procedure](batch6-release-procedure.md). No real provider enablement is part of this package.
5. Re-evaluate every machine gate. `python scripts/ops/batch6_acceptance.py --validate-only` verifies package consistency and exits0; the default acceptance command must exit1 while mandatory gates remain non-PASS. Only verified all-PASS evidence can mark Batch6 COMPLETE. **Do not start roadmap Batch7.**

## Exact session file changes

The list below is computed against the initial session content hashes, preserving earlier uncommitted work. Private logs, generated fixture keys, source review copies and retained Docker evidence remain under ignored `.venv`; they must not be published.

- `Dockerfile.ci`
- `docs/development/batch6-acceptance.json`
- `docs/development/batch6-adoption-manifest.json`
- `docs/development/batch6-credential-git-plan.md`
- `docs/development/batch6-finalization.md`
- `docs/development/batch6-network-containment.md`
- `docs/development/batch6-one-shot-finalization.md`
- `docs/development/batch6-release-procedure.md`
- `docs/development/batch6-verification.json`
- `docs/development/ci-alpine-adoption.patch`
- `docs/project-context/CODEBASE_MAP.md`
- `docs/project-context/CONTEXT_INDEX.md`
- `docs/project-context/CURRENT_STATE.md`
- `docs/project-context/FEATURES_AND_STATUS.md`
- `docs/project-context/OPERATIONS_RUNBOOK.md`
- `docs/project-context/TECHNICAL_AUDIT.md`
- `ops/alerts.test.yml`
- `ops/alerts.yml`
- `ops/prometheus.proposed.yml`
- `ops/tls/nginx.conf.template`
- `scripts/ci/synthetic.py`
- `scripts/ops/adoption_review.py`
- `scripts/ops/batch6_acceptance.py`
- `tests/test_adoption_proposals.py`
- `tests/test_batch6_acceptance.py`
- `tests/test_ci_security.py`
- `tests/test_infrastructure_templates.py`

