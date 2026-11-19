# Batch 6 overnight execution - 2026-11-19

**PARTIAL: 13 PASS / 0 FAIL / 14 BLOCKED / 0 NOT_TESTED across the unchanged 27 mandatory gates.** No deployment, publication, original-data operation or Batch7 start is authorized or performed. [Acceptance](batch6-acceptance.json) records every gate, evidence, blocker, approval and exact next action. [Verification](batch6-verification.json) separates this execution from retained prior evidence.

## Verified results

|Candidate|Immutable local Docker image ID (not a published registry digest)|Fresh Trivy0.76.2 result|
|---|---|---|
|postgres|`sha256:ca09e8f9d64114c2eb0a454b6946849f85aacd7abba12849924a698c00fff597`|0 at every severity;0 secrets|
|redis|`sha256:cadcd1bab92fad78c8303b8301bdce1452c73ae1f0af9cd9794c253d85957b10`|0 at every severity;0 secrets|
|backend|`sha256:3bb3fa47cd1adb17138e06b7fce6789653773975dfa150379d16c90de89fa009`|0 at every severity;0 secrets|

PostgreSQL uses official 16.16 Alpine 3.24 pinned by digest and pgvector 0.8.7 source pinned by commit/checksum. Signed runtime packages are upgraded. UID70-only startup removes unused root-switch executables, while inventories/licenses remain; root startup is unsupported. No SBOM/finding suppression or inventory deletion occurred. PostgreSQL actually initializes a fresh owned volume, migrates to head0006/18 tables, installs vector0.8.7, executes tenant-filtered HNSW ranking/reindex and restores the complete synthetic schema/catalog/counts. The previously rejected Debian image remains rejected with its4 CRITICAL/140 HIGH findings; it is neither promoted nor relabeled as safe.

Redis retains the official 8.4.8 base and installed modules/licenses; signed OS updates plus zlib 1.4-r0 eliminate the retained MEDIUM. Core-only UID999/read-only startup, disabled/default permissionless user and named restrictive ACL remain. Raw transaction and pending ARQ survive AOF reload; duplicate and retry checks pass. Original7.4.7 compatibility and SaaS licensing remain unverified.

The backend is rebuilt with the current explicit Gemini-key guard; fresh scans have no findings. Git and 16.16 native dump/restore clients are CI-only layers over the exact application image; production gains neither tool. The local CI build substitutes bounded host transport of exact public Git APKs for the slow online Git install; normal official signature checks inside the image remain mandatory. Both proposed/executed recipe hashes and package receipts are retained. This validates the local tools/runtime layout, not the proposed online package transport or hosted CI. All four production/paired-CI patches remain unapplied. Current/proposed Compose renders and isolation policy pass; absent production Redis bounds fail before startup.

## Checks and evidence

- Current Alpine application group: **655 passed**, 0 failures/errors/skips. Native client group: **2 passed**, 0 failures/errors/skips. These are separate groups, not added to overlapping historical counts.
- Focused safety/proposal run: 126 passed,0 failures/errors/skips; scoped Ruff passes. Full native imports/linking, HTTP/worker health, actual AOF restart/recovery and checksum-verified full-schema restore pass. Raw replay is independently verified.
- New CI client/tool image scan: 0 vulnerabilities at every severity, 0 secrets. No scanner suppression flags, ignore lists or security exceptions.
- Existing 28 frontend unit/nine browser fixtures, frontend gates, dependency locks/audits and actionlint are retained dated evidence; they were not rerun or called fresh. No hosted Actions result exists.
- Private evidence: `.venv/tokoai-ci-nu6hgpmd`, `.venv/tokoai-ci-3nn91tyr`, `.venv/tokoai-ci-fxy0smic` and the three candidate directories in verification. Schemas, archives, volumes, logs and failed attempts remain retained. Initial invalid standalone extension ldd probe, wrong host interpreter run and raw-ID FROM failure are recorded separately; successful corrections do not erase them. The rejected duplicate-guard edit was restored; all Git isolation guards remain.

## Remaining approvals and external dependencies

1. **B6-04/06/10:** owner selects Redis licensing and a named adoption target; review production workload/limits, UID70/999 fresh-volume and secret permissions, original-version independent-copy compatibility, exact image references and rollback. PostgreSQL locale/collation and original-data compatibility also require an approved clone rehearsal. No original volume attachment/chown is implied.
2. **B6-13/14/15/16:** authorize encrypted working storage/keys and scoped original preservation/clone-only restore/media/roles evidence, target containment, environment/account/provider rotations and all-ref/remote Git remediation. Current source fixes do not rotate credentials.
3. **B6-17/18/19/20/26:** supply real DNS/TLS renewal, private collectors/receivers/on-call delivery, encrypted immutable off-site/key recovery, WAL/PITR and agreed RPO/RTO/workload/SLO; commission measured recovery/load/drain acceptance. Parser fixtures and synthetic timings do not prove these controls.
4. **B6-25/27:** after publication review, authorize the exact Git revision/hosted CI and a separate deployment/rollback rehearsal. Verify real results before declaring completion. Provider enablement and Batch7 remain outside scope.

There are no unresolved findings in the three newly scanned runtime candidates. Retained rejected/legacy images and unadopted canonical production references remain unsafe/unverified for release; zero candidate findings is not production readiness. The first clean-data evaluation passed126 PG cases and worker recovery but Docker cp could not export its tmpfs archive. The harness now streams at most64MiB, refuses overwrite and detects size changes; seven added boundary cases pass within the55-case affected-check run. Its failed resources/logs remain retained separately from the successful final run.

## Preservation, disk and Git

The five protected original container records, original PostgreSQL/Redis volume metadata and original network match preflight exactly. Originals remain stopped with restart=no. No original DB/queue/media/credential access or migration occurred. All 13 new owned test containers are inactive/restart=no; Five fresh data volumes, two internal networks and evidence remain. No Docera mutation or whole-host preservation claim, cleanup/prune, firewall/WSL/service change, provider call or deployment occurred.

C: free initially **57,448,288,256 bytes (53.50GiB)**; final observation **50,424,365,056 bytes (46.96GiB)**. Sequential forecasts:PG12.25GiB, backend8.25, Redis4.25, pairedCI6, integration5; each leaves at least30GiB. Build guards retain a34GiB live cancellation buffer. Measured build minima and final observation are recorded; host growth is not attributed exclusively to this task.

Git remains `feature/v7-development` / `2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab` with existing dirty work preserved. No commit, push, ref/history rewrite or index write occurred. There are 149 porcelain entries with untracked files expanded; prior dirty work remains. The branch name predates this work and is not a Batch7 start.

## Exact source paths changed in this execution

- `Dockerfile.ci`
- `docs/development/Dockerfile.redis-zlib.proposed`
- `docs/development/batch6-acceptance.json`
- `docs/development/batch6-adoption-manifest.json`
- `docs/development/batch6-controlled-adoption.md`
- `docs/development/batch6-one-shot-finalization.md`
- `docs/development/batch6-overnight-report.md`
- `docs/development/batch6-verification.json`
- `docs/development/ci-alpine-adoption.patch`
- `docs/development/postgres-production-adoption.patch`
- `docs/development/redis-production-adoption.patch`
- `docs/project-context/CURRENT_STATE.md`
- `scripts/ci/candidate_build.py`
- `scripts/ci/candidate_scan.py`
- `scripts/ci/candidates/Dockerfile.postgres.alpine`
- `scripts/ci/integration.py`
- `scripts/ci/redis_replay.py`
- `scripts/ci/synthetic.py`
- `scripts/ops/adoption_review.py`
- `tests/test_adoption_proposals.py`
- `tests/test_ci_security.py`
- `tests/test_integration_evaluation.py`
- `tests/test_service_candidates.py`

The shortest safe route is owner review of the four concrete hashed patches and the grouped prerequisites above, followed by an approved isolated target, original recovery/rotation proof, hosted CI and real operational acceptance. Batch7 waits until every unchanged mandatory gate passes.
