# Original-data recovery procedure — UNAPPLIED, 2026-11-13

This is an operator procedure requiring **new, environment-specific approval**. No commands below were executed in the controlled-adoption session. No backup exists from this procedure. Retained data remains potentially sensitive/mixed; synthetic test evidence does not classify it as disposable. Do not use root `.env`, normal Compose, localhost5432, seed/recreate scripts or a production application as recovery tooling.

## 1. Exact targets and maintenance ownership

| Asset | Immutable identity / required preservation |
|---|---|
|Original PG16|`3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857`|
|PG image|`sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b`|
|PG volume|`tokoai_postgres_data` at `/var/lib/postgresql/data`|
|Original Redis|`fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95`|
|Redis image|`sha256:02f2cc4882f8bf87c79a220ac958f58c700bdec0dfb9b9ea61b62fb0e8f1bfcf` — historical7.4.7, not tested8.4.8|
|Redis volume|`tokoai_redis_data` at `/data`|
|Original network|`tokoai_default`, `1d443d45adb642f8491f57b98e7fdc0161029c9dddae0e38d93ede3a846da0c5`|

Obtain an owner-controlled maintenance window, identify every Docker administrator/operator/IDE/Compose automation and disable competing starts by coordination, not changes to global services. Record exact metadata privately immediately before each operation. Original API/worker/frontend must remain stopped/restart=no. At adoption preflight the original PG/Redis were already running/restart=no; this procedure cannot assume Step2C's historical stopped state.

Fresh approval must include read-only PostgreSQL session/transaction/replication and Redis persistence/consumer metadata, without business records/hashes, before shutdown. Unexpected consumers, unhealthy persistence, target drift, unknown encryption or competing control means **abort without signals or source mounts**. Native PostgreSQL17/pgAgent, WSL and Docera are outside scope.

## 2. Establish protected working storage before data access

Owner supplies a specifically identified encrypted destination and approves its preparation. Verify encryption at rest for **physical clone, logical archive, restored database, media and manifests**, private operator/SYSTEM/Administrators access, Docker administrator trust and key custody. ACLs alone are not encryption. An encrypted final archive on an unencrypted working filesystem is insufficient. Do not move Docker Desktop, enable host-wide BitLocker or weaken ACLs implicitly.

Use a dedicated encrypted external device/container with Linux ext4 working storage; verify empty-file ownership/mode/symlink/hard-link/fsync and Docker/WSL access before using it. Do not run PGDATA directly on an ordinary NTFS bind. If protected ext4 integration cannot be demonstrated, stop and use a reviewed isolated Linux recovery host/device; transferring sensitive data requires separate approval.

Capacity must include complete source clusters, WAL/AOF files, media, one clone per service, logical archives, disposable restoration, rewrite/COW growth and retention. Earlier PG~64MiB sizing is historical and excludes media/Redis/current growth. Obtain a separately approved RO metadata measurement if current capacity cannot be established. Keep the host30GiB reserve; prior32GiB destination floor is a planning floor, not proof of sufficient space. Keep keys in an owner password manager with a separate recoverable offline copy; test unlocking empty storage. No keys in Git, shell arguments or reports.

## 3. Contain and stop only approved original data services

Reverify the two full IDs, images, mount references, restart=no, consumer/session/persistence gates and original app stopped state. Normal Redis SIGTERM must permit final RDB/AOF flushing; PostgreSQL SIGINT fast shutdown may roll back unfinished transactions. Explicitly override the historical one-second stop limit and disallow automatic SIGKILL. Example commands, **only after new shutdown approval**:

```powershell
docker --context desktop-linux stop --signal SIGTERM --timeout -1 fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95
docker --context desktop-linux stop --signal SIGINT --timeout -1 3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857
```

Observe each service with bounded independent metadata checks for up to300 seconds. If it remains running, stop further recovery actions and escalate; never force termination or proceed to source mounting. Verify clean exit/no OOM, restart=no and zero active volume consumers. Preserve all containers/images/volumes and original network. Stopping Docker PG does not close native5432 or prove external blocking. Rollback does **not** automatically restart old exposed services.

## 4. Offline physical preservation — approval and encrypted storage required

Create unique incident-owned helper/clone names and record immutable identities before every action. Helpers use a reviewed cached matching image, entrypoint overridden, network=none, restart=no, no ports/socket/privilege, read-only root and only explicitly justified filesystem permissions. Original volumes mount **RO with volume-nocopy**; new encrypted Linux destinations mount RW. No server/init process runs in the helper. Never mount an original volume RW or concurrently with a live server.

Check PG_VERSION, control/clean shutdown metadata and configuration on the approved RO copy path, plus external tablespaces/WAL/config/absolute symlinks, without exporting contents. Stop on external dependencies until separately reviewed. Copy the entire cluster using a verified GNU tar archive/extract pipeline preserving numeric UID/GID, modes, timestamps, links, hidden files and WAL, with pipefail and both process exit codes checked. Do not use a Windows text pipeline. Verify aggregate counts/sizes, file/link metadata and a private integrity inventory before startup. Never change original ownership or repair original files.

Preserve Redis's **entire data directory**, including RDB, multipart AOF manifest/base/increment segments and relevant configuration/ACL provenance, in a separate encrypted clone. A single copied `dump.rdb` is insufficient if AOF was in use. Actual persistence/module configuration must be established on the approved offline clone; historical7.4.7/AOF-disabled observations are not current proof. Use read-only `redis-check-rdb`/`redis-check-aof` from the matching image on clones, **never `--fix`**, no job execution. Checksums/manifests stay private and do not contain password hash exports.

## 5. Clone-only PG recovery and complete logical backup

Only after source detachment/clone verification, create a new matching PG16/pgvector recovery container using the **clone alone**, network=none, no ports/socket, restart=no and a private Unix socket. Inspect clone configuration first: no shared preload/background/network extension effects, external archives/restores, subscriptions or unsafe absolute paths. Block initialization scripts; require nonempty valid PGDATA. Supply explicit socket/listen settings (`listen_addresses=''`), never app/provider credentials. Unexpected recovery or background configuration is an abort requiring review. Leave originals stopped.

Use matching16 `pg_dump --format=custom` against the exact cloned database over its private socket, through a binary-safe Python subprocess/file API with exclusive0600 creation on encrypted storage. Do not put credentials in argv, logs or PowerShell redirection. Validate target identity, archive exit status, `pg_restore --list`, SHA256 and a private non-sensitive manifest. Record cluster/image/database identity, head if present, extensions and tool versions, not customer rows or role hashes. Do not stamp or migrate legacy schema.

**Ownership distinction:** current `app.ops.backup` deliberately uses `--no-owner --no-acl` for its synthetic recovery path. It is not a complete original role/ACL preservation solution. Preserve a full custom dump's owner/ACL metadata plus separately reviewed `pg_dumpall --roles-only --no-role-passwords` output on the clone, with exact source-role audit metadata. Roles-only SQL can contain sensitive names/privileges; retain it encrypted, never in reports, and do not blindly execute privileged role definitions. Physical preservation already includes original role state and must be protected accordingly. New credential creation/rotation is separately approved; old hashes are never copied into a logical manifest or reused as fresh credentials. [PG16 dump documentation](https://www.postgresql.org/docs/16/backup-dump.html), [role export options](https://www.postgresql.org/docs/16/app-pg-dumpall.html).

## 6. Private media and coordinated recovery point

Original app containers have **no media volume mounts** in the recorded metadata; data may be in a stopped container's writable layer or elsewhere. The new `private_media` Compose volume is not evidence that original images exist there. After separate media-backup approval, establish the exact legacy media root from code/configuration provenance without listing customer filenames publicly. Use a bounded Docker archive/copy API read from the stopped container to encrypted storage, preserving metadata and rejecting traversal/external symlinks before extraction. Do not export entire app filesystems/environment/configuration to approximate a media backup. Record a private manifest/checksum and missing-media limitations.

Keep applications stopped through DB/Redis/media capture to obtain a coordinated maintenance checkpoint. Unknown writers defeat that claim; document per-asset timestamps and preserve evidence instead of asserting consistency. No background worker/provider may use any recovery copy.

## 7. Disposable restore and compatibility gates

Create a unique empty PG16/pgvector disposable target **on encrypted Linux-compatible storage**, network=none/no ports/restart=no, no model/provider keys or workers. Review role SQL; create least-privilege NOLOGIN verification roles/mappings rather than blindly restoring SUPERUSER/login rights. Restore with exit-on-error, preserve original schema/head exactly and record approved owner/ACL mapping deviations. Verify extensions/versions, all tables/sequences/indexes/constraints and aggregate counts; compare tenant/composite keys and one-shop-per-owner without merging/deleting old identities. Where legacy schema lacks modern controls, record incompatibility; do not stamp it current or run migrations.

Validate archive integrity and application/media associations only through separately approved privacy-preserving checks. Current synthetic restore success does not authorize original queries. Original-data restore remains unexecuted.

Redis7.4.7→8.4.8 compatibility needs matching-version inspection first, then **independent copies**, never original or sole backup volumes. Matching RDB format12 is insufficient: review AOF commands/encoding/manifest, ACLs, module types and filesystem permissions. New8.4 candidate can rewrite cloned persistence, so do not mount that clone back into7.x. Preserve separate old-version evidence and clean rollback copy. No ARQ worker/application is started on old Redis data. Compatibility rejection means retain offline, not delete/fix/retry unknown effects.

## 8. Reconciliation, rotation and rollback order

Inventory durable PostgreSQL inbound events/turns/actions/outbox/attempts and legacy pre-ledger effects only under separate approved current-schema reconciliation. Redis notifications are not completion authority. Leave unknown raw jobs quarantined. Review expired leases and ambiguous outbox/parcel/payment outcomes manually; never automatically regenerate AI, repeat stock mutation/restoration, resend, settle from OCR or replay old queues. Provider-disabled/manual operations remain in force.

After protected restore proof and exact environment approval, coordinate DB role/password, administrator password, JWT signing key/session invalidation, webhook/provider secret and least-privilege Redis credentials. No real replacement credentials are generated here. Old sessions must be invalidated by new signing keys and authoritative token/session versions after supported schema reconciliation; replacing `.env` alone changes neither persistent role passwords nor old account sessions. Obtain provider-console owner coordination before replacing callbacks/tokens. Do not contact providers in recovery tooling.

Rollback retains originals offline, encrypted immutable verified archives, separate unmodified clones, exact original/hardened image identities and deployment configuration. Restore only into a fresh isolated target; never overwrite originals or automatically restart vulnerable apps, reverse schema migrations or downgrade rewritten Redis data. Restore-failure resources are retained for review; no cleanup/prune is implied.

## 9. RPO/RTO, retention and abort conditions

Current original-data RPO/RTO are **unverified/unbounded** until a successful protected restore is timed. Draft production objectives for owner approval: PG RPO≤5 minutes with continuous WAL/PITR, RTO≤4 hours including validation/reconciliation; media backup checkpoint within the same approved window; Redis everysec has a nominal power-loss window and is never the business ledger. Daily logical backups alone do not meet5-minute RPO. The new24-hour freshness alert is a draft logical-backup policy, not PITR evidence.

Draft retention: encrypted daily logical backups7 days, weekly4 weeks, monthly3 months; base/WAL retention long enough for a reviewed PITR window (initial proposal7 days), immutable/off-site copy in an independent account/region, separately held keys and quarterly restore drills. Costs, residency/customer deletion obligations, evidence holds and exact schedules need owner approval. Do not purge incident evidence, financial/payment/outbox ledgers or originals automatically. Secure cleanup needs exact owned-resource approval; cryptographic erase requires key/retention review, not assumed SSD overwriting.

Abort on target/control drift, active consumer, uncertain encryption/ACL/key custody, external links/configuration, insufficient headroom, bad clean shutdown, archive/checksum/catalog mismatch, missing roles/media, incompatible schema/AOF/module, unknown business effects or absent rollback copy. Stop at that specific boundary, preserve evidence and continue only unrelated safe preparation. **This document is not approval to execute any original-data step.**
