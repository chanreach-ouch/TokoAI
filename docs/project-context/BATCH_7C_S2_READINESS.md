# Batch 7C-S2: Docker recovery verification and resume readiness

2026-11-12, Asia/Bangkok. Checks approximately 23:40-23:44 Bangkok
(16:40-16:44 UTC). Branch `feature/v7-development`; HEAD remains
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`.

**Decision: NOT READY to resume Batch 7C. Storage passes; Docker responsiveness
and current resource preservation remain blocked.** No builds, application
starts, cleanup, daemon restart, volume access or credential changes occurred.

## Storage verification

The owner reports uninstalling a game to free approximately 50 GB and manually
starting Docker Desktop. This clarifies the reported cleanup; this task did not
inspect the game or attribute an exact byte count to its removal.

| Measurement | Result |
|---|---|
| C: total | 510,530,678,784 bytes / 475.469 GiB |
| C: free at first check | 69,442,203,648 bytes / about 64.7 GiB |
| C: free at 16:43:49 UTC | 69,462,085,632 bytes / about 64.7 GiB |
| Required full-build headroom | At least 32,212,254,720 bytes / 30 GiB: **PASS** |
| Docker data VHDX apparent/allocated bytes | 71,303,168,000 / 71,303,168,000 (66.406 GiB) |
| Docker engine VHDX apparent/allocated bytes | 100,663,296 / 100,663,296 (96 MiB) |

Exact files, inspected through read-attributes-only Windows handles:

- `C:\Users\Chanreach\AppData\Local\Docker\wsl\disk\docker_data.vhdx`
- `C:\Users\Chanreach\AppData\Local\Docker\wsl\main\ext4.vhdx`

Both are on C:, so its free capacity is the relevant host headroom. These are
host file lengths/allocations, **not** guest filesystem free space, virtual disk
maximum size or Docker-reclaimable capacity. No VHD was mounted or parsed.
Guest available space cannot be established through the unresponsive engine.

Compared with S1, data-VHD file length is 2 MiB smaller; its creation timestamp
is still 2025-12-14. The engine VHD has the same length but now reports creation
at 2026-11-12 16:36:42 UTC, whereas S1 recorded November 11. These metadata
differences are recorded, not interpreted as proof of either data loss or
successful recovery. No guest/resource integrity conclusion follows from them.

## Bounded Docker health checks

Initial sandboxed CLI checks failed to read the operator's Docker configuration.
The authorized read-only checks were then run outside that sandbox restriction;
the results below are **not** sandbox access failures.

| Read-only query | Result |
|---|---|
| Context endpoint inspection | Success in 0.203 seconds; local `desktop-linux`, `npipe:////./pipe/dockerDesktopLinuxEngine` |
| Server version | Timed out after 15 seconds |
| Selected `docker info` fields | Timed out after 15 seconds |
| All-container ID/name/state listing | Timed out after 15 seconds |
| Server-version retry | Timed out after 15 seconds |
| Inspection of the five exact original IDs | Timed out after 15 seconds |
| Original PostgreSQL/Redis volume metadata | Timed out after 15 seconds |
| Volume, network and image inventories | Each timed out after 15 seconds |

Every query had a subprocess timeout; only the corresponding read-only CLI
process was ended when its deadline expired. No daemon or container was stopped.
Docker Desktop/backend and `vmmemWSL` processes are present, but process/UI
presence does not establish a responding engine. No successful server version,
image inventory, resource comparison or Docker health result is claimed.

## Original data protection: historical identities, current state unknown

The last independently verified snapshot is `.venv/batch7c-before.json`, observed
**2026-11-11 09:04:35 UTC**. It records all five below exited with restart `no`.
This is historical evidence, not a substitute for today's failed inspections.

| Original container | Immutable ID |
|---|---|
| `tokoai_backend` | `e3dbd5d7f858ed498609293776d461eb2a40dd930d200ee9b49411f226862b8b` |
| `tokoai_worker` | `302cc1ecc1bd43fc942d8f6cef8fee17c0ff1bdefe3b9a7d91f22f299252be54` |
| `tokoai_frontend` | `c54a059520113d69bdda781645ce2fd09b13c66315d2478122cc31f4e53a8871` |
| `tokoai_db` | `3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857` |
| `tokoai_redis` | `fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95` |

Expected original volumes are local-driver `tokoai_postgres_data` and
`tokoai_redis_data`, both created `2026-09-29T13:18:15Z`, labeled for Compose
project `tokoai`. Historical references are respectively `/var/lib/postgresql/data`
on the exact database ID and `/data` on the exact Redis ID; the three original
application containers have no mounts. Expected network `tokoai_default` has ID
`1d443d45adb642f8491f57b98e7fdc0161029c9dddae0e38d93ede3a846da0c5`.

**Current stopped/restart=no status, volume identities/mount references, absence
of running volume consumers and original network preservation are unverified.**
The task issued no startup, mount, database, filesystem-content or mutation
operation against originals. Windows PostgreSQL 17 and pgAgent are still
Running/Automatic at inspection; neither native service was changed.

## Retained synthetic and unrelated resource inventory

The pre-7C snapshot contains 41 containers: five legacy, 13 unrelated, three
Step 2H, nine Batch 7A and 11 Batch 7B. The following is the **expected retained
inventory reconstructed from snapshots**, not a current Docker inventory.

| Batch | Expected group | Containers / named volumes |
|---|---|---|
| Step 2H | `tokoai-syn-2h-ffc8fb8016a3` | PG, Redis, runner; `-pgdata`, `-redisdata` |
| 7A | `tokoai-ci-5dd0fe7c9c88` | PG, Redis, runner; `-pgdata`, `-redisdata` |
| 7A | `tokoai-ci-98e8e7b84809` | PG, Redis, runner; `-pgdata`, `-redisdata` |
| 7A | `tokoai-ci-d95c6142ffc3` | PG, Redis, runner; `-pgdata`, `-redisdata` |
| 7B | `tokoai-ci-c58b4a9d50ec` | PG, Redis, initial runner; `-pgdata`, `-redisdata` |
| 7B | `tokoai-ci-382b0504e0b1` | PG, Redis, final runner; `-pgdata`, `-redisdata` |
| 7B | `tokoai-ci-compose-9268a74fab454f649137c8d005a8d76e` | Five services; `_postgres_data`, `_redis_data`, `_private_media` |

Volume suffixes in the table append to that row's full group name. Snapshot
mount records and image IDs for every container are retained in the ignored
`.venv/storage-s2-expected-inventory.json`. Exact final application image IDs
remain documented in [BATCH_7B_REPORT.md](BATCH_7B_REPORT.md). The canceled 7C
candidate produced no validated final image; no candidate is adopted here.

Read-only existence/immediate-directory-metadata checks found all ten named
host evidence roots present:

- Step 2H: `.venv/tokoai-syn-2h-ffc8fb8016a3`.
- 7A: `.venv/tokoai-ci-tkp3h_k8`, `tokoai-ci-w_nw22de`, `tokoai-ci-u9re0lyx`.
- 7B: `.venv/tokoai-ci-il2rffe2`, `tokoai-ci-bivy7vd5`, `tokoai-ci-0h4cexul`,
  `tokoai-ci-xc3b6s11`.
- 7C: `.venv/tokoai-ci-zb0gt3nm`, `tokoai-ci-b_v3lzx6`.

All shortened names in these lists are under `.venv/`. No evidence configuration,
secret, customer record or database file was opened. Directory presence/counts
are not full artifact integrity verification. No retained evidence was changed
or removed by this task.

Current containers/volumes/images/networks, including unrelated projects,
cannot be compared while Docker queries time out. Unexpected resources or
missing resources therefore cannot be detected or ruled out. Prior snapshots
remain available for comparison; no reset, recreation or deletion is justified.

## Readiness gates and exact next action

| Gate | Decision |
|---|---|
| Correct branch and commit baseline | Pass |
| At least 30 GiB C: free for a full build | Pass now; remeasure before future allocation |
| Responsive Docker server and inventories | **Blocked** |
| Five originals stopped/restart=no, exact volumes/no running consumers | **Unverified; blocks resume** |
| Retained synthetic/unrelated Docker resource comparison | **Unverified; blocks resume** |
| Host evidence roots present | Pass for metadata existence only |

**Next recommended action:** diagnose the unresponsive Docker engine using
bounded, read-only Docker Desktop/WSL health and sanitized error evidence first.
Do not reset Docker, prune, recreate resources, restart WSL or start containers.
Any proposed daemon/service recovery action needs separately reviewed scope
because unrelated containers may have restart policies and current state is
unknown. Once the engine responds, rerun the exact-ID, mount-consumer,
volume/network/image and prior-snapshot comparisons, plus the 30 GiB gate.
Only after all gates pass should Batch 7C build/scan/regression work resume under
its authorized synthetic-only scope. This report does not authorize or perform
that resumption.

Historical image HIGH findings, unverified hosted CI/provider integrations and
legacy encrypted-backup/credential-recovery requirements remain separate release
blockers. No security scan was rerun and no vulnerability reduction is claimed.

## Evidence, files and stop condition

New ignored metadata only: `.venv/storage-s2-{preflight,vhd,docker,preservation-queries,
evidence-metadata,expected-inventory}.json` and `storage-s2-git-before.txt`.
The preflight records the initial sandbox failure; the later Docker records
and this report distinguish the elevated-query timeouts. No private evidence
is staged or uploaded.

Repository documentation changed: this report, `CURRENT_STATE.md`,
`CONTEXT_INDEX.md` and `OPERATIONS_RUNBOOK.md`. No application, dependency,
Dockerfile, CI, credentials or existing report was modified. No test/build was
run in this readiness-only task. Documentation whitespace and relative-link
checks pass (existing Git CRLF conversion notices only). A final capacity
recheck still exceeds 64 GiB free. No commit, push, deployment, publication or cleanup.

**Stopped after reporting; Batch 7C remains paused.**
