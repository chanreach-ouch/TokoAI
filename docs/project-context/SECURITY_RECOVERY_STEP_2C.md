# Security recovery Step 2C: controlled data-service shutdown completed

2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`. Final operational verification:
**21:37:00 Bangkok / 14:37:00 UTC**.

**The two explicitly approved TokoAI data containers are cleanly stopped and
restart-disabled.** Redis completed its final RDB save; PostgreSQL completed a
normal fast-shutdown checkpoint. Original containers, images, named volumes and
network were retained. Legacy applications remain stopped/restart=no. Native
PostgreSQL 17, pgAgent, WSL distributions and all unrelated containers were
preserved.

No backup, new volume mount, volume-file inspection, restart, network/firewall
change, credential/account reset, schema migration, deployment, commit/push or
Batch 7 work was performed. Normal server checkpoint/RDB persistence writes were
part of the approved shutdown; no business/account/schema mutation was issued.

## Exact targets and preflight

| Field | PostgreSQL | Redis |
|---|---|---|
| Name / Compose service | `tokoai_db` / postgres | `tokoai_redis` / redis |
| Full approved ID | `3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857` | `fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95` |
| Project | tokoai | tokoai |
| Existing image | `pgvector/pgvector:pg16`, PostgreSQL 16.15 | `redis:7-alpine`, Redis 7.4.7 |
| Volume | `tokoai_postgres_data` | `tokoai_redis_data` |
| Original mount | `/var/lib/postgresql/data`, RW | `/data`, RW |
| Before | Running, restart=always | Running, restart=always |
| Final | Exited, code 0, PID 0, restart=no | Exited, code 0, PID 0, restart=no |

The image IDs match Step 2B exactly and remain unchanged:

```text
PostgreSQL: sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b
Redis:      sha256:02f2cc4882f8bf87c79a220ac958f58c700bdec0dfb9b9ea61b62fb0e8f1bfcf
```

Before mutation, local Docker context `desktop-linux`, full IDs, names,
project/service/workspace labels, images, volume ownership/mounts, running state,
restart policies and PID 1 process names were reverified. The three legacy apps
were exited/restart=no. All 18 containers were inventoried for preservation and
consumers. Only the two data containers had active `tokoai_default` endpoints;
no new consumer, target-volume user or unrelated dependency was identified.

Bounded container-local read-only PostgreSQL catalog queries reported zero other
client sessions, active/open/idle transactions, prepared transactions, waiting
locks, replication senders or slots. No business/account rows, SQL text, password
hashes or client identities were queried. The quiet-state check was repeated
immediately before the PostgreSQL shutdown signal and again returned zero.

Container-local Redis metadata reported no loading/background save/AOF rewrite,
last RDB save status ok, zero unsaved changes and AOF disabled. Its existing RDB
save configuration was unchanged; the only connected client reported was the
inspector, with no blocked client or replica. Persistence and consumer checks
were repeated before the authorized actions. These were point-in-time checks,
not proof that an unknown future client could never attempt a connection.

## Exact actions and completion evidence

All times below are Bangkok time on November 10. Action records also retain UTC.

| Action | Time / result |
|---|---|
| Final pre-mutation activity/persistence gate | 21:34:07, passed |
| Only the two approved IDs updated to restart=no | Requested 21:34:07; both verified 21:34:08 |
| Redis SIGTERM, Docker timeout=-1 | Requested 21:35:01.382; exited 21:35:01.676 |
| Redis final RDB status | Final-save request, successful disk save and normal exit messages verified before proceeding |
| Fresh PostgreSQL quiet-state check | 21:36:22.548, all activity counts zero |
| PostgreSQL SIGINT, Docker timeout=-1 | Requested 21:36:22.550; exited 21:36:22.864 |
| Final container/volume/network snapshot | 21:36:44, passed |
| Full comparison and shutdown-status verification | 21:37:00, passed |

The invoked Docker operations were narrowly scoped:

```text
docker --context desktop-linux update --restart=no 3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857 fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95
docker --context desktop-linux stop --signal=SIGTERM --timeout=-1 fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95
docker --context desktop-linux stop --signal=SIGINT --timeout=-1 3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857
```

The existing **one-second configured stop timeouts were bypassed for these
invocations**, not changed in container configuration. Timeout=-1 prevented an
automatic forced-kill deadline. Each operation had a 300-second observation
window with short polling and progress reporting if needed; both completed in
about 1.2 seconds of observed control time. No SIGKILL, forced termination,
Redis NOSAVE/FORCE or PostgreSQL immediate/crash shutdown was used.

PostgreSQL's normal SIGINT fast shutdown permits rollback of unfinished
transactions under the user's approval; none was observed immediately before
the signal. This is not a claim about all historical business effects.

Only bounded, post-request data-server shutdown logs were read privately for
status classification. Raw log lines were not exported or printed. Recorded
completion evidence consists of boolean classifications:

- Redis: final RDB save requested, RDB disk save completed, normal server exit.
- PostgreSQL: fast shutdown received, shutdown checkpoint started/completed,
  database system shut down normally.

Both containers have exit code 0, Running=false, Status=exited, PID=0,
OOMKilled=false, restart=no and MaximumRetryCount=0. No automatic retry or
subsequent restart was attempted.

## Preservation verification

| Check | Result |
|---|---|
| Same 18 container IDs retained | Passed; none created/deleted/rebuilt/recreated |
| Thirteen unrelated containers | Captured configuration/state unchanged; already stopped and still stopped |
| Backend `e3dbd5d7f858`, worker `302cc1ecc1bd`, frontend `c54a05952011` | Exited/restart=no; captured metadata unchanged |
| Target configuration outside permitted lifecycle/policy/active-port changes | Unchanged, including image, original start time, configured bindings, stop timeout, networks and mounts |
| PostgreSQL volume | Same `tokoai_postgres_data`, local driver, original September 29 creation/ownership metadata and original container mount reference |
| Redis volume | Same `tokoai_redis_data`, local driver, original September 29 creation/ownership metadata and original container mount reference |
| Active users of either target volume | None among current containers; all original mount references retained on stopped containers |
| Existing `tokoai_default` network | Same network ID; zero active endpoints; no network change command issued |
| Native `postgresql-x64-17` | Running/Auto, service PID 5576; unchanged |
| Native `pgagent-pg17` | Running/Auto, PID 6872; unchanged |
| Windows `com.docker.service` | Stopped/Manual, PID 0; unchanged; Docker Desktop's user daemon remains available |
| WSL Ubuntu and docker-desktop | Both Running/version 2 before and after; unchanged |

The volumes remain preserved and referenced by their original containers.
Stopped-container mount metadata is not evidence of a running database process.
No helper mounted, opened, copied, repaired or deleted volume files. The
verification establishes retained infrastructure and normal shutdown persistence,
not byte-for-byte integrity, a row-level data-loss audit or a recoverable archive.

Docker restart=no prevents Docker-native automatic restart; an explicit operator
start, Compose recreation or external controller could still reactivate a
service. Keep all five legacy containers stopped. Do not restore restart=always
or run Compose as an availability rollback.

## Published endpoints and remaining uncertainty

After shutdown, both targets' active NetworkSettings port maps are empty and
neither has an active `tokoai_default` endpoint. Their HostConfig still records
the old wildcard 5432/6379 publications for any future start; that is retained
configuration, not a currently serving data container.

The host listener recheck found:

| Address / port | After shutdown |
|---|---|
| Any relevant listener on 6379 | None observed; prior Docker wildcard and WSL loopback listeners absent |
| `0.0.0.0`:5432 | Native postgres PID 6416 remains |
| `::`:5432 | Native postgres PID 6416 remains |
| Relevant 3000/8000 listeners | None observed |

The pre-shutdown snapshot again attributed `::`:5432 to Docker PID 21824,
whereas Step 2A/2B snapshots had sometimes attributed it to native PID 6416.
After shutdown the current attribution is native. That historical ownership
discrepancy is retained as unresolved; it was not used to target a host rule.
**Port 5432 is not closed. Native PostgreSQL was not stopped or reconfigured.**

These exact stopped Docker server processes no longer accept requests. No
off-host probe, remote database connection or live provider call was made, so
no claim is made that all host/WSL/native/remote exposure is resolved or that
the broad existing Docker firewall Allow rule is safe. Firewall, host bindings,
HNS/WSL and shared network configuration were not changed. Previously exposed
credentials remain unrotated and account/provider/other-environment uncertainty
remains open.

## Failures, checks and evidence

There were **no operational partial failures**, observation timeouts or forced
fallbacks. An initial read-only baseline formatter failed on an absent optional
Docker configuration field in retained containers. The local inspection helper
was corrected, and the full baseline/preflight passed before any mutation.
No runtime action occurred as a result of that failed read.

Completed checks: exact-target/consumer/runtime preflight; both restart-policy
verifications; normal shutdown/persistence classifications; all-container,
volume, network, native-service and WSL comparisons. Local control/snapshot
helpers passed Python syntax checks. Application/backend/frontend tests were
not rerun because no application implementation changed and no application
was restarted; these operational checks are not an end-to-end release test.

Sanitized evidence is retained under ignored `.venv/security-step2c-*`:
preflight, before/after Docker and host snapshots, chronological actions,
Redis persistence classifications and final verification. No secrets, password
hashes, customer records, raw environment values or raw logs were exported.
Previous remediation/source changes and earlier evidence are preserved.

## Recommended next approval: protected offline backup

The live-source exposure obstacle is now contained **for these stopped Docker
services**. Backup execution remains gated by new volume-access/isolation and
storage approval; no archive, offline clone or restore test exists from this step.

Approve a separately reviewed offline preparation/backup scope based on
[Step 2B](SECURITY_RECOVERY_STEP_2B.md):

1. Reverify both originals remain exited/restart=no, with no active volume user
   and exclusive operator control. Stop if anything has restarted or changed.
2. Establish a unique owner-restricted, encrypted destination outside Git/public/
   build paths; verify Windows ACLs, Docker access and capacity before copying.
3. Approve a trusted network=none copy helper with the PostgreSQL source mounted
   **read-only** and a unique private clone mounted RW. Copy the complete clean
   cluster with ownership/permissions/WAL/link checks; never touch unrelated
   paths or mount the original for a second server. Keep Redis offline/preserved.
4. Approve an exact-image PG16/pgvector recovery container using **the clone
   only**, restart=no, network=none, no published ports, private socket, no app/
   worker/provider environment and reviewed initialization/background-job guards.
5. Create and verify a binary-safe transaction-consistent logical archive,
   protected integrity manifest and isolated disposable restoration. Preserve
   all originals/evidence; do not migrate or replay old jobs/effects.

Prior same-target logical-backup approval does not automatically authorize the
new physical copy, volume mounts or recovery container. No further redundant
approval is needed for unchanged logical-backup scope once the new gates are
explicitly approved and verified. Backup success must be established by the
future archive and restoration checks, not inferred from this clean shutdown.

**Stop after reporting.** No credential/account changes, migrations, provider
enablement, deployment, Git commit/push or Batch 7 implementation is authorized
by this completion report.
