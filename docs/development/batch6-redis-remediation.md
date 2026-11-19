# Batch 6 Redis remediation and completion readiness — 2026-11-13

**B6-REDIS-REPLAY: resolved for the verified Redis 8.4.8 synthetic/CI profile. Batch 6: PARTIAL.** Production Redis and Python image adoption remain unapplied. No original data, credentials, networking, application containers or Git commits were changed. This report supersedes the Redis blocker in the earlier [integration assessment](batch6-integration-adoption.md), without converting historical checks into new results.

## Scope and baseline

Branch `feature/v7-development`, HEAD `2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`, preserved. Existing uncommitted work was inventoried before edits. Only fresh, labeled synthetic resources were used, with generated credentials, private networking, no data-service host ports, no Docker socket and disabled/mocked providers. No old queue was replayed. Application source, business behavior, schema/head0006, Python/npm locks, Node24.22.3 pins and production Compose were preserved.

Docker Engine29.9.3 was responsive. Initial inventory:83 containers,62 image IDs,56 volumes,24 networks. C: free space was45,817,262,080 bytes (42.67GiB). A conservative10GiB aggregate pull/scan/fixture/evidence budget projected32.67GiB remaining, above the required30GiB reserve. Only one new official Redis image was pulled; no application images were rebuilt and no dependencies installed. Final free space was42,329,427,968 bytes (39.42GiB), a net reduction of about3.25GiB across a host with concurrent unrelated activity; this is not a measured per-test peak.

## Root cause and official release evidence

The exact affected synthetic pin is Redis7.4.12, image `sha256:7b1753b4c5ad8458906c272a8132b8c15f5557b000379eb115fb239706a384b7`. With AOF enabled and the default user disabled/no permissions, a fresh transaction `MULTI → PSETEX → ZADD → EXEC` and pending ARQ job existed before normal shutdown, but disappeared after replay. Standalone SET/ZADD controls survived. Long job TTL was already86400 seconds; expiration does not explain the loss.

The AOF loader's transaction EXEC applies default-client ACL checks in the affected source. The official fix exempts **only the AOF-loading client while the server is loading**, preserving ordinary-client ACL checks. This matches the independently reproduced failure and the successful fixed-release experiment. Primary evidence:

- [Issue14156](https://github.com/redis/redis/issues/14156) and [PR14545](https://github.com/redis/redis/pull/14545), merged commit `0288d70820095491c0cf7d9d89a7e6062a6418f2`.
- [Official8.4 release notes](https://raw.githubusercontent.com/redis/redis/8.4.8/00-RELEASENOTES):8.4.4 explicitly lists14545;8.4.8 is a published subsequent security release, rather than an assumed version.
- [Released8.4.8 multi.c](https://raw.githubusercontent.com/redis/redis/8.4.8/src/multi.c) contains `server.loading && c->id == CLIENT_ID_AOF`; [7.4.12 source](https://raw.githubusercontent.com/redis/redis/7.4.12/src/multi.c) lacks that exemption.8.4.8 source tag resolves to `03fb1dc35de324f2b062bfa46ab58b95af779809`.
- [Supported-version policy](https://github.com/redis/redis/security), [8.4.8 release](https://github.com/redis/redis/releases/tag/8.4.8) and [official image registry recipe](https://raw.githubusercontent.com/docker-library/official-images/master/library/redis).

Selected image: `redis:8.4.8-alpine@sha256:35b3979c49e47dd206645bf8416fad4f93dd7527f925a6426a2594cf16bf6e63`. This is the verified **Linux/amd64 manifest and actual image ID**,132,764,181 bytes locally; compressed layers34,094,399 bytes. Other architectures were not validated. Official recipe commit `e94aa08a9e3b50a1bd7fd44768dbac9c79a56ead`, Alpine3.22, [Dockerfile](https://raw.githubusercontent.com/redis/docker-library-redis/e94aa08a9e3b50a1bd7fd44768dbac9c79a56ead/alpine/Dockerfile), source archive SHA256 `540ea095ead87cf9eb1cfd3788287a16c180e95997bdda7cfebca106d9f5284d`.

An officially fixed supported release was available, so no custom/backport image or unsafe ACL/AOF workaround was selected. No nonexistent7.4.13 release was assumed. Redis8 license options are RSALv2/SSPLv1/AGPLv3; deployment requires owner license review. This report makes no legal determination.

## Least-privilege profile and module review

The default user is reset, disabled, passwordless and permissionless. The generated named application user uses a hashed credential, explicit required commands and `-@all`; no administrative category, ACL/CONFIG/FLUSH/SHUTDOWN/MODULE/DEBUG access or Pub/Sub channels are granted. Application key access spans its dedicated service instance; it is not a per-merchant Redis credential boundary. Merchant tenancy remains enforced in authoritative application/PostgreSQL services. Lua and transaction permissions remain necessary for existing atomic rate-limit/ARQ operations.

The official Redis8 entrypoint automatically loads optional modules. The verified profile bypasses it with explicit `redis-server`, UID999:GID1000, read-only root, dropped capabilities, no-new-privileges, no published ports, AOF/everysec, noeviction and bounded test memory. No external modules load. Official Redis8.4.8 still registers **built-in vectorset** from its binary; the gate explicitly reports it and rejects other modules. The application ACL denies VectorSets commands, including tested VCARD. No module files were arbitrarily removed, no scanner findings excluded, and PostgreSQL/pgvector remains TokoAI's retrieval store.

A separate generated test-only inspection identity can inspect ACL policy and run ACL DRYRUN, but cannot mutate configuration or data. Tests prove anonymous PING rejected, disabled-default AUTH rejected, application CONFIG GET/ACL LIST denied, plus positive DRYRUN control and negative administrative/VectorSets DRYRUN results. No default-user privileges were added.

## Reproduction and verification

| Check | Result / retained private evidence |
|---|---|
|7.4.12 baseline, fresh isolated volume | Expected failure, gate exit1. Standalone controls survive; transaction and pending job absent; transaction TTL-2. `.venv/tokoai-ci-6a7ydv20` |
|Final8.4.8 raw gate, fresh volume | PASS, exit0. AOF enabled; transaction/sorted-set membership survives; remaining TTL3592; pending job/queue metadata survives before worker. `.venv/tokoai-ci-3o4fdy4c` |
|Harmless ARQ execution | Pending fixture executes once under tested conditions; duplicate job ID rejected; retry-once verified; two completed jobs, one retry, no job failure in raw gate |
|Final core-only application integration | PASS, all seven phases exit0. `.venv/tokoai-ci-hy4iqs2r` |
|Alpine application regression subset | **93 passed, zero failed/errors/skipped**, explicitly labeled Redis integration selection |
|PostgreSQL executable/client tests | **2 passed**, reviewed existing glibc runner; not an Alpine pg_dump binary substitution |
|Host policy/security regression selection | **157 passed, zero failed/errors/skipped**. `.venv/tokoai-ci-fhsq89mx` |
|Syntax/dependency/workflow |11 changed Python files parse; scoped Ruff, host pip check, offline uv0.13.4 lock/hashed export/npm-SRI check and workflow policy pass |
|Compose policy | Actual installed Compose renders base+CI+fixed-image override; nonroot/core-only/read-only/dropALL/no-port/new-volume/internal-network validation passes. `.venv/tokoai-ci-9h1wh_bd` |
|Production proposal | `git apply --check docs/development/redis-production-adoption.patch` passes; **not applied** |

The exact Alpine application image remains `sha256:029f88e1a2d44f5c5f9c4e14688dfbd21483267a5444116ccc430a93dfbbb4c1`; reviewed client image `sha256:3f5a7890973ad07b0034c3f10202a9ba35549f351dacbb62c7439341819d146a`. Candidate ownership and app/migration bytes are rechecked before reuse. Redis-py5.3.1 and ARQ0.28.0 require no dependency upgrade.

Fresh empty synthetic PostgreSQL16/pgvector migrated through **20261109_0006 /18 tables**. Targeted checks cover database-authoritative authentication, tenant identities, automation locks, durable inbound/outbox, webhook authorization, rate limiting, monitoring and worker recovery. Actual WorkerSettings startup, private HTTP readiness, pending-job Redis restart recovery, duplicate/retry/expected-failure handling, DB/Redis/media markers and heartbeat checks pass. Synthetic fixture owners remain AI-paused; checkout reserves stock5→4 without unauthorized settlement.

The same final integration run creates a complete custom-format synthetic database archive and disposable restore, validates extensions/table counts/catalog constraints/indexes including HNSW, negative composite tenant/one-owner behavior and restored worker/HTTP readiness. Existing restore-client tests preserve manual receipt and ambiguous outbox handling. This is not a backup of original data, off-site/PITR rehearsal or permission to replay old jobs.

**Scope limits:**93 application and157 host checks overlap; do not add them into a unique-suite total. The earlier509 Alpine/519 unique results remain historical. No unchanged full backend or frontend suite/build/browser run was repeated in this session. Prior patched Node24.22.3/28 frontend/nine Chromium evidence remains historical. No GitHub-hosted CI run occurred. Normal Redis restart and controlled worker-failure tests do not establish Redis host-power-loss durability or universal exactly-once business effects; AOF everysec retains its normal durability window. PostgreSQL ledgers and ambiguous-effect review remain authority.

Intermediate failures are retained: Redis-py's normalized ACL response needed categories rather than raw rule parsing; ACL DRYRUN returns denial text as well as errors; a file-spec import test required a lazy helper import after test-mode guards; the zero-module assumption needed correction for Redis's built-in VectorSets. Corrected tests preserve denial/externally-loaded-module assertions. Earlier successful default-entrypoint experiments are superseded by the final core-only runs, not counted as extra final passes.

## Image security

Checksum-pinned Trivy0.76.2 scanned the exact new Redis image with vulnerability and secret scanning, all severities, no ignores/downgrades. Evidence `.venv/tokoai-ci-vilo7x8y`: **0 CRITICAL,0 HIGH,1 MEDIUM,0 secrets**. The unchanged HIGH/CRITICAL/secret gate passes for this image.

Remaining finding: **CVE-2026-4738**, zlib **1.3.2-r1**, fixed **1.4-r0**, MEDIUM ([advisory](https://avd.aquasec.com/nvd/cve-2026-4738)). A fixed package is reported, but the selected official image still contains the old package. No arbitrary derived Redis image was built; use a reviewed official rebuild or separately authorized minimal package update/revalidation. The unchanged Alpine backend/frontend exact-image zero-finding evidence remains retained, not newly rescanned here. Scanner results are point-in-time evidence, not proof of absence of all vulnerabilities.

## Exact source changes in this session

- `scripts/ci/redis_policy.py`: reviewed baseline/fixed pins and shared least-privilege application/test-inspection ACLs.
- `scripts/ci/redis_replay.py`, `scripts/ci/redis_replay_inside.py`: owned fresh no-network raw/AOF/ARQ recovery and security gate, preserved evidence and normal owned-resource stop.
- `scripts/ci/pins.json`: only Redis pin changed to verified8.4.8.
- `scripts/ci/synthetic.py`: shared ACL/core-only startup,10GiB incremental budget plus30GiB reserve, mandatory replay gate using its just-built owned backend image before initialization.
- `scripts/ci/infra_only.py`, `scripts/prepare_infra_test.py`: same synthetic ACL policy; lazy import preserves early production-mode refusal.
- `scripts/ci/integration.py`, `scripts/ci/integration_inside.py`: reviewed image identity persisted per fixture, no image change on resume, explicit targeted/full selection, shared ACL/core-only startup. Full remains default.
- `compose.ci.yml`, `scripts/ci/compose_policy.py`: enforce nonroot core-only read-only Redis with all capabilities dropped.
- `tests/test_ci_security.py`, `tests/test_redis_policy.py`: negative startup/ACL/principal/pin/image-ownership regressions.
- `docs/development/redis-production-adoption.patch`: unapplied exact production proposal, described below.
- This report, `docs/development/batch6-redis-resources.json`, `docs/development/batch6-integration-adoption.md`, `docs/development/batch6-finalization.md`, and `docs/project-context/{CURRENT_STATE,TECHNICAL_AUDIT,OPERATIONS_RUNBOOK,CONTEXT_INDEX,DEVELOPMENT_GUIDELINES,FEATURES_AND_STATUS,ARCHITECTURE,CODEBASE_MAP}.md`: evidence, current scope and operator handoff updates.

The replay CLI now uses Docker's host default context unless an explicit context is supplied; two regression cases protect Linux-hosted CI from a Windows-only `desktop-linux` default. The final157 host checks include this portability correction. The entire build-first canonical harness was not rerun; its constituent replay/application gates were executed separately on reviewed cached images.

`.github/workflows/ci.yml` itself is unchanged: its canonical synthetic harness now includes the mandatory replay test. Existing least-privilege token, pinned Actions, provider mocks/egress guards, no sensitive upload/deployment and unsuppressed image gates remain. Production `docker-compose.yml`, `ops/redis.conf`, application routes/services/workers and migrations remain unchanged. Other dirty files predate this session.

## Resource preservation and concurrent activity

[Sanitized exact resource inventory](batch6-redis-resources.json) records immutable IDs, image identities, state/restart and mount references without Env, password hashes, credentials or records. Before/after snapshots at07:29:55Z and09:19:20Z retain identical five original container records, original volume identities and network ID. Original backend/worker/frontend remain stopped/restart=no. **Original PostgreSQL and Redis were already running/restart=no after earlier owner recovery and remain so**; do not report that all five are stopped. Their volumes were never accessed, mounted into test containers, copied or queried in this task.

This session created29 owned containers,12 volumes and two private integration networks; all29 containers are stopped/restart=no. Eight raw fixture volumes include failed/reproduced controls; four integration volumes cover two independent application experiments. All are retained, including failed-helper evidence. No original/retained resource was deleted or pruned.

Final inventory:112 containers,63 image IDs,68 volumes,26 networks. An unrelated `/docera-web` container `1d9c3454dc825ab3b81a5758e1c3f4d25b6c4c84eaec91f6f729c5a21fd59961` disappeared and a new `/docera-web` `3a37b13da95bb281f376fb6655a3f37621023553b0e98cc49eaa6e6c6db40bbb` appeared; two prior unrelated image IDs are absent. No task command targeted these. Attribution to another operator is unverified, so **global unrelated-resource preservation cannot be claimed**. All other prior container records, every prior volume and network remain present/unchanged under the recorded comparison.

Private `.venv` evidence and synthetic credentials remain Git-ignored/access-restricted; no credentials/hashes/customer records are copied into reports. Retention is indefinite pending exact owned-resource cleanup approval. Do not prune, archive private configuration into public artifacts or reuse fixture credentials in deployments.

## Remaining acceptance gates and next approvals

1. **Production adoption proposal only:** [redis-production-adoption.patch](redis-production-adoption.patch) proposes verified amd64 Redis8.4.8/core-only nonroot/read-only/cap-drop/no-new-privileges plus the tested64MiB noeviction/128MiB container bounds. Apply nowhere automatically. Review license, deployment architecture, actual queue capacity/load and alert thresholds, UID999:GID1000 permissions and secrets/config ownership before approval. Do not change ownership of existing data to fit this proposal without separate review.
2. Redis7.4.12 and8.4.8 both declare RDB format12, but that alone establishes neither upgrade nor downgrade safety. Before any real adoption, require protected original backup/restore, exact module/AOF/RDB compatibility review and fresh credential/configuration preparation. **Do not attach old volumes, upgrade in place, downgrade a rewritten volume or replay uncertain old jobs.** Roll back source proposal by leaving it unapplied; runtime rollback requires an independently verified backup/new environment, not a version swap on modified data.
3. Alpine Python production Dockerfile remains unadopted. Existing exact-image native/linker/codecs/vector/application/restore evidence supports a separate recipe review, while the glibc PG-client test tooling must remain separate. No new build is warranted solely to repeat unchanged tests.
4. Original sensitive data still needs approved encrypted storage, exclusive maintenance control, protected backup/restore, account/session/JWT/webhook/database/provider credential assessment/rotation and schema reconciliation. None was executed. Current legacy exposure remains unresolved.
5. Read-only host listeners still show native PostgreSQL IPv4 wildcard5432, Docker backend IPv6 wildcard5432/6379 and WSL relay loopback6379. Earlier Public-profile Docker Allow evidence remains historical; no fresh full firewall/forwarding proof or external reachability test occurred. No network rule changed. Separate scoped containment approval is required.
6. Real TLS termination, monitoring/alert receiver provisioning and delivery, off-site encrypted retention/PITR and production-like load/capacity testing remain unavailable/unverified. Local policy/secret-redaction/backup guards pass; that is not live monitoring acceptance.
7. GitHub-hosted CI is unverified; branch push/history contains previously documented credential exposure and requires a separately approved safe Git plan. No commit/push/publishing/deployment occurred.
8. Verified provider contracts/sandbox credentials and merchant pilot approval remain absent. Providers stay disabled/manual; never settle from receipt OCR or treat accepted outbox work as delivery. Roadmap Batch7 was not started.

All authorized independent local tasks are complete. Recommended next action: review the unapplied Redis/Alpine adoption proposals and legacy containment/storage plan, then authorize only a concrete isolated adoption/hosted-CI verification batch. **Batch6 remains PARTIAL and production release remains blocked.**
