# Security recovery Step 2B: data-service isolation assessment

Subsequent approved action: [Step 2C](SECURITY_RECOVERY_STEP_2C.md) completed
restart=no and clean shutdown of the two exact data containers, preserving
volumes/native/unrelated services. Running-state observations and the unexecuted
shutdown proposal below are dated Step 2B evidence. No offline copy, new mount,
recovery container or backup has been performed; that scope remains gated.

2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`. Runtime assessment began at 21:01:49
Bangkok; final target preservation check completed at 21:06:19 Bangkok.

**Recommendation: approve a controlled shutdown of only the two identified data
containers next.** On the observed evidence this is a viable, narrower containment
option than changing shared host/WSL firewall policy. No other active Docker
consumer was identified. PostgreSQL had no other client sessions or transactions;
Redis reported healthy RDB persistence. These are snapshots, not a guarantee that
new clients cannot connect before shutdown.

**Assessment only: both data containers are still running with restart=always.**
No stop/restart, restart-policy/network change, volume mount/file read, backup,
credential change or migration was performed. Legacy apps remain stopped with
restart=no. Existing exposure and the backup gate remain unresolved today.

For subsequent backup, prefer **Option B with an offline clone**: after clean
shutdown and exclusive-volume verification, read the original volume only through
an approved read-only copy helper, and run a new network-isolated PostgreSQL
recovery container against the clone. Do not run a second server against the
original or assume PostgreSQL can operate on a read-only data mount.

## 1. Exact targets and current controls

Docker context `desktop-linux` was verified local. Both containers belong to
Compose project `tokoai`; service labels and immutable IDs match Step 2A.

| Field | PostgreSQL | Redis |
|---|---|---|
| Container | `tokoai_db` | `tokoai_redis` |
| Full ID | `3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857` | `fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95` |
| Compose service | postgres | redis |
| State | Running; Docker host PID 699 | Running; Docker host PID 696 |
| Existing restart policy | always, retry count 0 | always, retry count 0 |
| Restart count | 0 | 0 |
| Started UTC | 2026-11-10T11:25:36.870672908Z | 2026-11-10T11:25:36.858582133Z |
| Image reference | `pgvector/pgvector:pg16` | `redis:7-alpine` |
| Runtime version | PostgreSQL 16.15, Debian build | Redis 7.4.7, standalone |
| Image OS/architecture | linux/amd64 | linux/amd64 |
| PID 1 name | postgres | redis-server |
| Configured stop signal | SIGINT | Docker default SIGTERM |
| **Configured stop timeout** | **1 second** | **1 second** |
| AutoRemove | false | false |
| Named volume | `tokoai_postgres_data` | `tokoai_redis_data` |
| Mount destination | `/var/lib/postgresql/data`, RW | `/data`, RW |
| Configured host publication | Wildcard TCP 5432 | Wildcard TCP 6379 |

Both volumes retain their local-driver/project ownership and original creation
time `2026-09-29T13:18:15Z`. No extra mount was found on either data container.
PostgreSQL configuration reports the expected data directory; database identity
is `tokoai`. No connection to native Windows PostgreSQL was made.

Use the **existing immutable image ID**, not a moving tag or a newly pulled
image, for any approved initial recovery:

```text
PostgreSQL image:
sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b
Redis image (preservation reference, not approval to start Redis):
sha256:02f2cc4882f8bf87c79a220ac958f58c700bdec0dfb9b9ea61b62fb0e8f1bfcf
```

Image identity/version matching is a recovery-compatibility measure, not a new
security certification of these old images. Do not upgrade PG major version,
pgvector binaries or on-disk formats as part of backup.

## 2. Consumers, connections and persistence

Metadata for all **18 Docker containers** was checked for target-volume mounts,
shared `tokoai_default` attachment, dependencies and explicit namespace/link
references to the target containers. No other container mounts either named
volume or has an identified target namespace/link dependency.

The only project consumers identified were:

- Backend `e3dbd5d7f858` and worker `302cc1ecc1bd`: declared postgres/redis
  dependencies; both exited, restart=no.
- Frontend `c54a05952011`: depends on backend; exited, restart=no.
- The two data containers themselves. Existing bridge `tokoai_default`
  (`1d443d45adb642f8491f57b98e7fdc0161029c9dddae0e38d93ede3a846da0c5`)
  reports only these two active endpoints; it is not an internal-only network.

This inventory does not rule out host/WSL clients, remote clients, future
connections, external orchestration or applications configured elsewhere. No
unrelated project's environment, files or business data was inspected. An
operator/Compose command can still restart containers despite restart=no.

PostgreSQL metadata was queried through its verified container-local socket,
using `psql -X -w`, bounded startup timeouts, `BEGIN READ ONLY` and `ROLLBACK`.
Only system-catalog aggregates/settings were read; no business/account rows,
password hashes, SQL text or client identities were selected.

| PostgreSQL observation | Result |
|---|---|
| Other client sessions / active clients | 0 / 0, excluding the inspector |
| Other open / idle-in-transaction sessions | 0 / 0 |
| Prepared transactions / waiting locks | 0 / 0 |
| Replication senders / slots | 0 / 0 |
| Non-default tablespaces | 0 |
| fsync / full_page_writes / synchronous_commit | on / on / on |
| Recovery / archiving | Not in recovery; archive_mode=off |

These findings reduce the observed interruption risk. They do not prove disk
health, absence of a subsequent transaction or atomic consistency with Redis.
External WAL/configuration symlinks were **not inspected**; catalog tablespace
counts do not establish a complete physical-copy layout.

Redis was queried only through container-local `redis-cli` for whitelisted
`INFO` sections and `CONFIG GET` persistence settings. No secret was supplied,
no keys/values/queue payloads or client lists were read, and no configuration
was changed. Success locally is not proof of unauthenticated remote access.

| Redis observation | Result |
|---|---|
| Persistence directory / file | `/data` / `dump.rdb`, matching the existing volume |
| RDB save schedule | 3600 s / 1 change; 300 s / 100 changes; 60 s / 10000 changes |
| Changes since last save / last background-save status | 0 / ok |
| Loading / background save / AOF rewrite | None in progress |
| AOF enabled | **No**; appendfsync=everysec has no active AOF to protect |
| Connected / blocked clients | 1 / 0; connected count includes the inspector |
| Replicas | 0 |
| shutdown-on-sigterm / shutdown-timeout | default / 10 seconds |

RDB status is reported runtime metadata, not a file-integrity test. A forced kill
can lose memory changes since the last save. With this save configuration, normal
SIGTERM performs a final synchronous RDB save; persistence failure can make Redis
refuse shutdown. The 10-second setting concerns replication waiting, not a safe
upper bound for writing the RDB. See [Redis signal
handling](https://redis.io/docs/latest/operate/oss_and_stack/reference/signals/)
and [shutdown behavior](https://redis.io/docs/latest/commands/shutdown/).

Queued legacy jobs/effects remain unexamined and must be preserved, not replayed
after recovery. No cross-system transactional snapshot, zero-data-loss guarantee
or completed backup is claimed.

## 3. Proposed shutdown and isolation procedure — NOT EXECUTED

This sequence needs the user's next approval. It is intentionally independent
of Compose and shared firewall/WSL configuration.

1. Reverify the full IDs above, ownership, volumes, image IDs and state; capture
   a fresh metadata baseline and existing native-service/listener identities.
   Keep all three legacy apps exited/restart=no. Recheck consumers, transactions,
   Redis save status and operator ownership of the maintenance window. If these
   assumptions change, stop for review rather than interrupt an unknown consumer.
2. Change **only these two full IDs** from restart=always to restart=no using
   targeted Docker update; verify both changes before sending any shutdown signal.
   Do not edit Compose, restart the daemon or change any other policy.
3. Shut down Redis with normal SIGTERM, allowing its final save. Then shut down
   PostgreSQL with its configured normal SIGINT fast shutdown. Recheck the PG
   client/transaction snapshot just before its signal. PostgreSQL fast shutdown
   rolls back unfinished transactions, disconnects clients and performs normal
   shutdown processing; it is distinct from immediate/crash shutdown. The next
   approval should explicitly cover this normal transaction-rollback behavior.
   [PostgreSQL shutdown modes](https://www.postgresql.org/docs/16/server-shutdown.html).
4. **Override the existing one-second timeout.** A concrete Docker candidate is
   `docker --context desktop-linux stop --signal=SIGTERM --timeout=-1 <full-Redis-ID>`,
   followed by the same command with `--signal=SIGINT` and the full PostgreSQL ID.
   These are proposed commands, not commands run by this assessment. Observe each
   for an initial **300-second review window**, polling in short intervals and
   reporting progress. The daemon timeout remains unlimited: there must be no
   automatic SIGKILL at the observation deadline. If either remains running,
   stop further recovery actions, retain evidence and seek a specific decision.
   Never use FORCE/NOSAVE, immediate shutdown, default bare docker stop or a
   forced-kill fallback. Docker documents timeout=-1 and the forced-kill behavior
   of finite timeouts in [container stop](https://docs.docker.com/reference/cli/docker/container/stop/).
5. Verify exact IDs are exited, Running=false, PID=0, exit code 0, OOMKilled=false
   and restart=no. Privately check bounded shutdown-status messages for normal
   completion without printing raw logs/customer content. An unexpected exit
   status, timeout, persistence error or missing evidence is not clean success.
6. Reinspect both named-volume identities/creation metadata and container mount
   references. Check all running containers for active target-volume consumers;
   stopped containers can retain mount configuration and are not concurrent
   database processes. Do not remove any container, volume, file or evidence.
7. Recheck Docker's **active** published-port state, target network endpoints,
   relevant IPv4/IPv6 listeners/owners and local management metadata. HostConfig
   will retain configured publications on stopped containers; that alone does
   not mean they are serving traffic. Record any remaining Docker/WSL listener
   as unresolved rather than assuming the endpoint disappeared.
8. Verify native PostgreSQL/pgAgent states and native listener ownership, WSL
   distributions and unrelated container states remain unchanged. No Windows
   service control, WSL shutdown, global firewall rule or shared-network change
   is part of this operation. Stop and report before backup or any restart.

Current host reads still show native PostgreSQL PID 6416 at both `0.0.0.0`:5432
and `::`:5432; Docker backend PID 21824 at `::`:6379 and WSL relay PID 23980 at
`::1`:6379. A host connection pair belongs to native pgAgent/PostgreSQL, not an
identified TokoAI consumer. Native services and Ubuntu/docker-desktop remain
running as before. **Do not claim port 5432 closes when Docker PostgreSQL stops.**
Actual beyond-host reachability and other environments remain outside this
assessment. Successful exact-target shutdown can establish that these Docker
servers are not accepting requests, not that all machine/network exposure is
resolved. It is not permission to start an exposed source for backup.

## 4. Backup options

| Consideration | A: restart retained source, isolated | B: new isolated server on original volume | Preferred B variant: offline clone, server on clone |
|---|---|---|---|
| Isolation | Currently unproven; retained networking/publications must be made safe before start | Explicit new network=none, no published ports | Same explicit isolation; original stays stopped |
| Original data writes | Startup/recovery/checkpoints and normal server writes | Same; mounting a server RW changes original | Only approved clean shutdown writes; later source copy is read-only |
| Concurrency | Original is sole server, but may expose old clients | Must prove original stopped and no other active consumer | Source used only by offline copy helper; clone is exclusive to recovery server |
| Version safety | Existing binary matches | Must pin exact PG16/pgvector image and architecture | Same pin; errors affect clone, not source |
| Consistency | Logical dump consistent if isolation verified | Logical dump consistent if complete cluster starts safely | Clean full-cluster copy first; logical dump from isolated clone |
| Access control | Original environment/configuration retained | New minimal environment; copied DB still sensitive | Additional private storage/copy permissions required |
| Rollback | Risks restoring wildcard exposure; source may already have changed | Original may already have changed | Retain original offline; stop/retain failed clone for review |

**A is not ready for execution.** `docker start` retains the existing container
configuration; it does not offer a network=none or publication-removal option.
Revisiting unverified firewall/forwarding changes before restart would recreate
the Step 2A uncertainty. Do not start the original and attempt to isolate it
afterward. [Docker start options](https://docs.docker.com/reference/cli/docker/container/start/).

**B directly on the original volume is technically conditional, not preferred.**
It requires exclusive access after the source stops, the same image, reviewed
configuration and a writable data mount. Starting a server changes physical data
even if clients execute read-only SQL. A read-only source mount is appropriate
for an offline copy, not a running PostgreSQL data directory. If storage cannot
support a clone, report that blocker; do not silently choose original-volume RW
recovery or delete existing data to make room.

For the preferred variant, prepare a separately approved procedure:

1. Establish access-restricted storage outside Git/public/build paths, sufficient
   capacity for the entire physical copy, logical dump and disposable restore,
   and an explicit owner/retention plan. Verify Windows ACLs, Docker daemon
   access and storage encryption; a Linux chmod alone does not protect Windows
   storage or exclude Docker administrators.
2. After verified clean shutdown, confirm all active mounts/consumers again and
   coordinate exclusive operator control. Docker does not provide an automatic
   exclusive database-volume lease. If another operator can start the original
   concurrently, do not proceed until this risk is controlled.
3. Use a trusted, newly identified, network=none copy helper with the original
   mounted **read-only** and a unique new private destination mounted RW. This
   is future volume-access approval, not work performed now. Copy the complete
   cluster including WAL, hidden files, ownership, permissions and symlink
   relationships; verify the copy privately. Resolve external WAL/configuration
   links first. Zero non-default tablespaces was observed, but any newly discovered
   external target requires review, not access to unrelated storage. Do not copy
   live PG files or individual tables as a backup. [PostgreSQL filesystem backup
   requirements](https://www.postgresql.org/docs/16/backup-file.html).
4. Detach the copy helper, retain the original offline and launch a uniquely
   named/labelled recovery server **on the clone only**, pinned to the existing
   PostgreSQL image ID. Verify no other active writer to either data location.
   Set restart=no, network=none, no published ports, no Docker socket/host network
   and no original app/provider environment. Network=none supplies only loopback;
   verify the effective container settings before starting the server.
   [Docker none networking](https://docs.docker.com/engine/network/drivers/none/).
5. Run as the verified PostgreSQL OS user, bypass initialization/seed hooks and
   validate a nonempty PG16 cluster before launch; never let missing/mistyped
   storage initialize a new cluster that masquerades as the source. Use only a
   private Unix socket, disable TCP listening and review copied configuration
   for preload jobs, replication, archive/restore commands and external effects.
   Apply any needed safety overrides to the clone/runtime only. Read-only SQL
   defaults supplement isolation but do not prevent physical server writes.
   No app, ARQ worker, Redis replay, provider/model credential or outbound job
   should be activated. Any required authentication adjustment needs explicit
   clone-only scope; do not rotate or modify the original role as a workaround.
6. Through Docker exec/private socket, verify database/version/extensions and
   use matching PostgreSQL 16 pg_dump in custom format. Capture the full target
   database; document role/ownership/grant dependencies without exporting role
   password hashes to the manifest. A logical pg_dump is transaction-consistent
   for one database; it is not a cluster-global or Redis snapshot.
   [PostgreSQL pg_dump](https://www.postgresql.org/docs/16/app-pgdump.html).
7. Stream binary archive bytes through a binary-safe API/process pipe to an
   exclusive private filename; do not use a Windows PowerShell text pipeline
   for the archive. Require successful exit, a private checksum/UTC/version
   manifest, pg_restore archive-read verification and a trusted isolated
   disposable restore. Compare approved non-sensitive schema/extension/
   constraint/index and aggregate consistency checks with the clone. No test
   claims about current head 0006 should replace the actual legacy schema.
8. Keep all source containers/volumes and sensitive evidence retained. Clean up
   only newly created uniquely owned resources under explicit scope, after
   verification/retention review. Do not bring a restored DB into service or
   replay uncertain effects.

Physical copies necessarily contain stored database credential hashes and may
contain private customer/provider configuration. Logical archives may contain
sensitive application records too. These belong only in protected storage, never
reports, manifests or Git. No volume/archive contents were read in Step 2B.

The existing `app/ops/backup.py` is a reference, not a reason to bypass guards:
its restore wrapper requires its dedicated loopback test-server contract. A
network=none recovery design uses container-local tools/socket transport; do not
weaken that helper's test guards or point it at ambiguous host port 5432.

## 5. Verification and rollback criteria

Before allowing any future backup, require evidence for both clean source stops,
restart=no, preserved volume identities, no concurrent active consumer, exact
image compatibility, approved private storage and proven new-container isolation.
Source shutdown alone does not authorize an original restart or a volume mount.

If shutdown stalls, persistence fails or a target changes: retain restart=no,
leave successfully stopped services stopped, preserve evidence and report the
partial outcome. Do not restart the first service to restore symmetry or force
the remaining process to exit. Clean shutdown writes checkpoints/RDB; these
normal persistence writes must be covered by the next approval.

If copy/backup/restore verification fails: retain the original offline and
unchanged, mark partial copies/archives invalid, retain them privately and review
before retrying. Never copy a failed clone over the source, delete WAL/lock files,
run repair/reset tools, initialize, migrate or stamp a revision to force startup.

The old policies are recorded as always for both data containers, but rollback
must **not automatically restore always or restart wildcard-bound originals**.
An availability rollback requires separately approved isolation/security checks
and must prevent original/clone concurrent writers. Native PostgreSQL, pgAgent,
WSL and unrelated projects are outside that rollback. No operational rollback
is needed now because this assessment changed no runtime setting.

## 6. Specific next approvals and results

Recommended next approval is **shutdown only**, followed by a stop-and-report:

1. Update restart=no on the two full data-container IDs in section 1.
2. Gracefully stop Redis with final RDB persistence and PostgreSQL with normal
   fast shutdown/possible rollback of uncommitted transactions, overriding the
   one-second Docker limit and forbidding automatic forced kills.
3. Verify stopped state, restart policies, preserved volumes, endpoint behavior
   and native/unrelated-service preservation. Do not create a backup yet.

Then obtain explicit approval for the new offline volume-access/clone scope,
private destination/ACL/capacity controls, isolated recovery server and backup/
disposable restore procedure. The earlier same-target logical-backup approval
does not itself authorize shutdowns, new physical copies, mounting volumes or
new recovery containers; the current task permits assessment only. Reuse that
logical-backup approval where scope remains unchanged, without treating it as
permission to bypass these new isolation steps.

| Assessment check | Result |
|---|---|
| Branch/checkpoint and previous changes | Preserved |
| Exact target/volume/consumer inventory | Passed; 18 containers checked, no other identified active consumer |
| PG aggregate/durability and Redis persistence reads | Passed; no recorded errors in completed metadata assessment |
| Process-name-only Docker top | Unavailable; initial attempt failed and was retried without that requirement; PID 1 names then verified from proc metadata |
| Final five-container state/PID/policy/timeout/mount checks | Passed, unchanged |
| Captured native-service metadata versus Step 2A | Passed, unchanged |
| New mounts / volume-file reads / backup / shutdown | Not performed |
| Shutdown, endpoint removal, clone, dump and restore rehearsal | Planned, not tested/executed |
| Backend/frontend suites | Not rerun; no application code changed |

Ignored local evidence: `.venv/security-step2b-assessment.json`,
`.venv/security-step2b-host.json` and `.venv/security-step2b-verification.json`.
No secret values, hashes, tokens, customer rows or raw application logs were
printed/exported. No remote database or live provider was contacted and no
external network probe was run; official documentation was consulted. No commit/push,
deployment, credential/account change, schema migration or Batch 7 work occurred.

**Stop after this report.** Exposure protection, backup validation and security
recovery are not yet complete. Shutdown is recommended, not authorized/executed
by this assessment.
