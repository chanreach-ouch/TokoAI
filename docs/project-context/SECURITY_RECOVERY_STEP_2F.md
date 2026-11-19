# Security recovery Step 2F: read-only PostgreSQL sizing completed

2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`. Temporary helper lifecycle:
**22:36:29-22:36:32 Bangkok / 15:36:29-15:36:32 UTC**. Final verification
recorded at 22:38:03 Bangkok.

**Metadata-only measurement succeeded.** The source occupies approximately
**63.78 MiB apparent / 63.86 MiB allocated**. No source file contents were
opened/read, copied or hashed. The single temporary helper exited with code 0,
was verified inactive/detached and was removed by exact ID. All original
containers/volumes remain preserved and the five legacy services remain stopped
with restart=no. This is not a database backup or integrity/restore test.

## Exact source verification and maintenance control

```text
Original container: tokoai_db
Full ID: 3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857
Project/service: tokoai / postgres
Source volume: tokoai_postgres_data
Pinned image:
sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b
Local repository digest:
pgvector/pgvector@sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b
Platform: linux/amd64
```

The prompt abbreviated the image identifier to `sha256`. The full immutable
pin was resolved from the established Steps 2C-2E record and required to match
the local source/image exactly. No tag substitution or image pull occurred.

Before any mount, the source ID, name, project/service/workspace ownership,
image, volume/mount metadata, stopped state and policy matched Step 2C. All 18
retained containers and both original volumes matched the preservation baseline;
none was running. All five legacy TokoAI containers were exited/restart=no,
and there was no active PG or Redis volume consumer.

Read-only process/scheduled-task inspection found zero current relevant Docker
start commands and zero directly matching Docker/Compose/TokoAI task actions.
This is bounded evidence, not a complete audit of indirect automation. Before
the helper was created, the user explicitly confirmed control of the maintenance
window and absence of a competing person, IDE/Compose task or restart automation.
The source remained unmounted while that confirmation was pending.

Original state was rechecked immediately before helper creation and afterward.
Docker lifecycle-event inspection returned **zero start/restart/unpause events
for the five originals during the helper lifecycle**. This establishes the
observed window with operator coordination; it is not a permanent start-denial
policy against administrators. No Docker access policy or scheduled task changed.

## Aggregate measurements

| Metric | Result |
|---|---|
| Apparent total bytes | **66,877,072** (63.7789459 MiB) |
| Allocated total bytes | **66,957,312** (63.8554688 MiB) |
| Regular-file directory entries | **1,338** |
| Directories, including source root | **27** |
| Symlinks | **0** |
| Other/special entries | **0** |
| Unique inodes | **1,365** |
| Detected external dependencies | **0** |
| External symlinks / filesystem boundaries | **0 / 0** |
| Unresolved symlinks | **0** |
| Metadata read errors | **0** |
| Changed entry metadata between passes | **0** |
| Changed aggregate fields between passes | **0** |
| Inspector effective UID | **999**, matching the source owner |

Sizes include source-root/directory metadata and regular/symlink entry sizes,
with duplicate device/inode identities counted once for byte totals. Allocated
bytes use reported 512-byte block allocation. Regular-file counts describe
directory entries; unique inode counts are separate. The scan included hidden
entries and all real directories under the approved root, without following
symlinks or crossing a detected filesystem boundary.

## Helper method and verified restrictions

```text
Helper name: tokoai-size-2f-c7e61bd40258498e82cb376dfcda6dee
Full ID: 93688b7688388a3f1687ff45d21e48ac4cb498e3ae317017aa77954cf665896c
Ownership labels: io.tokoai.recovery.step=2f
                  io.tokoai.recovery.run=c7e61bd40258498e82cb376dfcda6dee
```

Exactly one helper was created from the pinned image. Its database entrypoint
was replaced with a metadata-only Perl program, and its configuration was
inspected before starting it:

- network=none; restart=no; no published ports or Docker socket.
- Read-only container root; privileged=false; no added capabilities, ALL
  capabilities dropped; no-new-privileges enabled.
- Non-root `postgres` image user, effective UID 999; no ownership/permission change.
- Exactly one volume mount: the approved source, **read-only**, with
  **volume-nocopy** enabled. No clone, destination or Redis mount.
- Logging driver none, no interactive input, no database/server/init entrypoint.
  Resource bounds and disabled core dumps were applied only to this new helper.

The program used directory enumeration, lstat and lexical link-metadata
classification. It never opened source regular-file contents, read PostgreSQL
configuration, followed an external link, computed a database-file hash or
executed PostgreSQL/initialization commands. Filesystem entry metadata was kept
only in memory; stdout contained aggregate numeric fields and a self-test flag,
not source filenames/paths. Raw helper stderr was not printed or retained.

The metadata API and mount choices follow documented
[lstat behavior](https://perldoc.perl.org/functions/lstat),
[stat fields](https://perldoc.perl.org/functions/stat) and
[Docker read-only/no-copy volume options](https://docs.docker.com/engine/storage/volumes/).

Two full metadata passes compared entry identity, size/allocation, mode,
ownership, links and timestamps, and compared aggregate totals. In-memory
synthetic tests covered root-prefix escape, relative/absolute destinations,
chained external links, cycles, missing targets and internal-root links.
Syntax/self-tests passed before execution; the helper also ran its self-tests
before source inspection. No synthetic files were written into the source.

## Measurement and preservation limitations

- **This is a filesystem footprint, not database logical size or dump size.**
  It includes the complete approved volume contents, including WAL and other
  cluster files, without interpreting those files. Filesystem superblocks,
  journal/reserved capacity and VHD overhead are not included in entry totals.
- Zero external dependencies means none detected through symlink/device metadata.
  Paths or background behavior specified inside configuration cannot be checked
  because configuration contents were deliberately unread. No SQL/catalog check,
  database consistency check or recovery startup occurred.
- Stable metadata, a verified source-RO/no-copy mount, non-root execution and
  no write operations support preservation by this helper. **Byte-for-byte
  content equality was not checked**, since reading/hashing database contents
  was prohibited. No independent filesystem repair/check was run. Timestamp
  comparison is limited to the metadata resolution returned by the inspector.
- The measured footprint is the current offline volume. Dump compression,
  rebuilt indexes, recovery/WAL/temp growth and later changes remain separate
  capacity factors. It does not establish the safety of a future writable clone
  or the truth/completion of historical payment/order/message effects.

No metadata errors, changed entries, unresolved links or detected filesystem
boundaries were reported. This is not a claim that unread configuration has
no external references or that every possible filesystem inconsistency is absent.

## Cleanup and preservation verification

The helper finished with exit code 0, no OOM and PID=0. Before removal, its
immutable ID, unique name/image/ownership labels and inactive state were
reverified. That confirmed no running helper process retained the source mount.
Only `docker rm` for that exact helper ID was used, **without force or -v**.
Its recorded mount reference was then removed with the helper; daemon inventory
confirmed the helper absent and no active source-volume consumer.

Final comparison confirmed:

| Check | Result |
|---|---|
| Same original 18 container IDs/configuration/state | Passed; all retained, unchanged |
| Five legacy TokoAI containers | Exited/restart=no, unchanged |
| Original PG/Redis volume names/creation/ownership/mount metadata | Passed, unchanged |
| Existing TokoAI network identity | Unchanged; no active endpoints |
| Active source-volume consumer after cleanup | None |
| Unrelated Docker resources | Captured original configuration/state unchanged; no mutation targeted them |
| Native PostgreSQL/pgAgent service state/startup/PIDs | Unchanged |
| WSL Ubuntu/docker-desktop states | Unchanged, Running/version 2 |
| Relevant host listeners | Native postgres remains on IPv4/IPv6 5432; no 6379/3000/8000 listener observed |

No original container was started, removed or recreated. No original file write,
permission/ownership change, Redis access, credential/account mutation, migration,
network/firewall/system setting change or provider call was performed. Interpreter
startup read its pinned-image runtime; source regular-file contents remained
unopened. No backup, clone, encrypted disk, archive or restoration was created.

Sanitized evidence is retained under ignored `.venv/security-step2f-*`: operator
confirmation, source/image/automation baseline, helper ownership/security/lifecycle,
aggregate measurement, final snapshots and verification. It contains no database
filenames, file contents, customer records, passwords/hashes or recovery keys.
The local walker/controller are ignored inspection tools, not application changes.

## Suggested storage capacity and next action

Using the **unchanged Step 2E planning heuristic**:

```text
S = max(apparent, allocated) = 66,957,312 bytes
8 x S                       = 535,658,496 bytes = 510.84375 MiB
Planning free capacity      = max(8 x S, 32 GiB)
                            = 34,359,738,368 bytes = 32 GiB
```

The 32 GiB result comes from the conservative fixed floor, **not** from a 32 GiB
database: the measured volume is about 64 MiB. This is a planning allowance for
clone, archive, restoration, scratch/WAL and margin, not a measured minimum or a
guaranteed bound. It was not silently reduced based on the small footprint.
The shared 57.81 GiB Docker VHDX is no longer relevant as a source-size estimate.

Next, provide/select a dedicated encrypted working destination with **at least
32 GiB verified free usable space**, plus required filesystem/VHD overhead, and
review the concrete preparation scope from [Step 2E](SECURITY_RECOVERY_STEP_2E.md).
A nominal 32 GB device is smaller than 32 GiB before formatting and does not meet
this floor. The small measured source does not justify buying a large SSD solely
because Docker's shared disk is large; capacity and cost can now be assessed
against the actual footprint and stated allowance.

The next approval should name the exact owner-controlled encrypted media/device,
private run directory/ACLs, key recovery, any new VHD/ext4 creation/mount and empty
WSL-to-Docker semantics/durability test. Do not initialize or format an existing
device based on drive letter alone. A Home-compatible encryption method, verified
ext4 working path and operator controls remain prerequisites; no encrypted
destination was provisioned by sizing. The Step 2D same-target clone/backup/restore
approval remains conditional on these gates, not a reason to restart originals
or bypass storage protection.

Metadata measurement, helper cleanup, operational preservation, syntax and
synthetic checks passed. Backend/frontend suites were not rerun: no application
implementation changed, and this is not a production-readiness or restore test.
Reports remain uncommitted; branch, commits and earlier remediation are preserved.

**Stop after reporting.** Keep all five originals stopped/restart=no. No backup,
credential rotation, schema change, commit/push, deployment or Batch 7 work is
authorized by completion of this measurement.
