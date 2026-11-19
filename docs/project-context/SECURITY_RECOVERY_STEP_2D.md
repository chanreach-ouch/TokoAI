# Security recovery Step 2D: stopped before volume access

2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`. Administrator storage/access
inspection completed at 21:52:39 Bangkok; final preservation verification at
21:55:49 Bangkok.

**Stopped at the mandatory pre-copy gates. No original volume was mounted,
opened or copied. No physical clone, logical archive or restoration was created.**

The user approved the same-target offline clone/backup/restore conditionally,
with an explicit stop if any prerequisite could not be verified. Encryption is
not established for the available storage: Windows reports C: FullyDecrypted,
encryption method None, protection Off and 0% encrypted. Docker's current data
disk is on C:. Capacity adequacy, an actual private destination ACL, effective
Docker API access restrictions and exclusive operator control are also not
fully established. The original containment remains intact.

## Safety gate results

| Prerequisite | Result / evidence |
|---|---|
| Correct branch/checkpoint | Passed; existing commits and working changes preserved |
| Exact original PostgreSQL target | Passed; full ID, project/service/workspace labels, image, stopped state, policy and mount match Step 2C |
| Existing PG16/pgvector image identity | Passed; local image ID and repository digest reverified without pulling an image |
| All five legacy containers stopped/restart=no | Passed; same recorded identities/configuration as Step 2C |
| No active PG/Redis volume consumer | Passed; all 18 existing containers inspected through metadata; none running |
| Original named volumes preserved | Passed; names, ownership/creation metadata, mount references and existing network ID unchanged |
| Storage capacity adequate for clone/archive/restore | **Not established**; free space measured, source-specific requirement unknown without volume access |
| Private recovery destination outside Git/build/public paths | **Not established**; no directory was created after the encryption gate failed |
| Destination Windows ACL verified | **Not established**; candidate parent ACL inspected, not an actual protected recovery directory |
| Storage encryption | **Failed for available C: backing storage**; no alternative encrypted working destination verified |
| Effective Docker administrator/API access | **Partial**; groups/parent ACLs read, named-pipe ACL read failed |
| Exclusive operator control preventing concurrent source start | **Unverified**; no enforced control/maintenance-owner attestation established |

No partial result was treated as permission to mount the source.

## Exact source and image preservation

```text
Container: tokoai_db
ID: 3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857
Project/service: tokoai / postgres
State: exited, exit code 0, PID 0, restart=no
Volume: tokoai_postgres_data
Original mount reference: /var/lib/postgresql/data, RW, unchanged
Image ID:
sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b
Local repository digest:
pgvector/pgvector@sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b
Image platform: linux/amd64
```

Redis `fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95`
remains exited/restart=no with the original `tokoai_redis_data` mount reference
at `/data`. Both original volumes retain the local driver and September 29
creation metadata. The three legacy applications and thirteen unrelated Docker
containers remain stopped and unchanged. No new container, volume or network
was created. Original images/evidence were retained.

The unchanged RW references belong to the **stopped original containers**.
No new RW source mount, server launch or volume-file inspection occurred.
The source's clean checkpoint/RDB evidence remains the dated Step 2C result;
this task did not reopen either server or perform SQL/Redis commands.

## Storage, encryption and access findings

A prepared read-only PowerShell script was syntax-checked and launched through
normal Windows UAC. Its administrator token was verified. It selected only
encryption status, capacity, local membership and ACL metadata; no encryption,
permissions, group membership or service setting was changed. Recovery-key/
protector values were not selected, printed or stored.

Only the C: lettered filesystem was detected by the volume inventory:

| Metadata | Observation |
|---|---|
| Filesystem / health | NTFS / Healthy |
| Total filesystem size | 510,530,678,784 bytes |
| Available at administrator inspection | 26,153,422,848 bytes, approximately **24.36 GiB** |
| BitLocker VolumeStatus | 0 / FullyDecrypted |
| BitLocker EncryptionMethod | 0 / None |
| ProtectionStatus | 0 / Off |
| EncryptionPercentage | 0 |

This conclusion uses the combined conversion/method/protection status, not a
rounded percentage alone. Microsoft's documentation defines [decrypted
status](https://learn.microsoft.com/en-us/windows/win32/secprov/getconversionstatus-win32-encryptablevolume),
[method None](https://learn.microsoft.com/en-us/windows/win32/secprov/getencryptionmethod-win32-encryptablevolume)
and [protection Off](https://learn.microsoft.com/en-us/windows/win32/secprov/getprotectionstatus-win32-encryptablevolume).
No equivalent third-party encryption control was verified; no universal claim
about undocumented hardware products is made.

File metadata identifies Docker storage at
`C:\Users\Chanreach\AppData\Local\Docker\wsl\disk\docker_data.vhdx`,
file length 62,076,747,776 bytes, approximately **57.81 GiB**. Only its filesystem
metadata was read, not VHD/volume contents. This disk includes Docker resources
outside TokoAI; its length is **not the PostgreSQL cluster size**. It does not
prove that 24.36 GiB is insufficient for TokoAI, or establish that the three
recovery stages fit. No source-size walk, VHD mount, volume scan or cleanup was
used to bypass the pre-access capacity gate. Storage-bound/provisioning review
remains necessary; no original or unrelated data may be deleted to make room.

The proposed outside-repository parent under the operator's LocalAppData and
the existing Docker parent had their ACLs inspected. No recovery child directory
or ACL was created, and no directory is claimed ready for sensitive backups.

Local groups returned two administrator principals including the current
operator, and one docker-users member matching that operator. This is not proof
of two active humans or sole daemon control. The filesystem-provider
`Get-Acl` attempt for `\\.\pipe\dockerDesktopLinuxEngine` returned
`GetAcl_PathNotFound_Exception`; effective pipe rights were **not verified**.
Docker metadata API calls still succeed: that error is not evidence the engine
or its pipe is absent, nor proof it is publicly accessible.

Docker documents access by its launching user, local administrators and SYSTEM
for normal Desktop pipes, with separate privileged-helper permissions. These
documented defaults do not substitute for verified local effective policy or
exclude same-user processes/WSL clients. See [Docker Desktop Windows
permissions](https://docs.docker.com/desktop/setup/install/windows-permission-requirements/).
No pipe ACL, WSL integration, daemon configuration or user membership was changed.

No active consumer and restart=no reduce concurrent-start risk but do not prevent
an explicit Docker/Compose start by an authorized process. An advisory lock alone
would not exclude Docker administrators. Exclusive operator control remains a
gate, not an inferred success from stopped-container metadata.

## Clone, logical archive and restoration status

| Requested stage | Result |
|---|---|
| Source identity/stopped/policy/image/consumer checks | Passed, metadata only |
| Protected working-storage/control gates | **Blocked** |
| New private destination or retention directory | None created |
| Trusted helper with source RO/destination RW | Not created; no source mount |
| Complete physical copy/WAL/symlink/permissions verification | Not attempted |
| Clone validity/configuration/background-effect inspection | Not attempted |
| Isolated recovery PostgreSQL on clone | Not created or started |
| Matching pg_dump/custom archive | Not run; no archive filename/file exists |
| Archive readability/checksum/private manifest | Not run; no archive manifest created |
| Disposable restore / extensions / tables / constraints / indexes / aggregates | Not run; no restored database exists |
| Ownership/grants/legacy-schema reconciliation | Not assessed against a clone; prior legacy limitations remain |

No backup integrity/completeness or restoration success is claimed. Existing
synthetic test archives were not opened or substituted for this persistent
source. The actual retained legacy database remains unversioned relative to
current migrations; no Alembic stamp, schema change or role operation occurred.

## Preservation, retention and remaining risks

Final sanitized comparisons confirmed all 18 containers and both named volumes
match Step 2C, with no active container or target-network endpoint. Native
PostgreSQL/pgAgent service states, startup modes and PIDs match; Ubuntu and
docker-desktop remain Running/version 2. Native PostgreSQL PID 6416 still owns
IPv4/IPv6 port 5432. No 6379/3000/8000 listener was observed. No external probe
or database/provider call occurred; official documentation was consulted.

All original assets remain retained offline. There are no new sensitive copies
or archives needing retention/deletion, and no encryption key was generated.
Future recovery-copy retention, encryption/key custody, off-site custody and
cleanup must be defined before creation; no automatic purge is authorized.

Sanitized local inspection evidence is retained under ignored
`.venv/security-step2d-*`: Docker preflight/final snapshot, image identity,
storage-layout metadata, administrator access/encryption findings, host snapshot
and final verification. It contains no raw environment/secret values, customer
records, password hashes, database-file content or recovery keys. The named-pipe
inspection failure is retained as a failure, not mislabeled as complete access
verification.

Operational preservation checks passed. The protected-storage/control gate did
not pass, and backup/restore checks remain **not executed**. No application code
changed; backend/frontend test suites were not rerun for metadata/documentation
work. No destructive cleanup, migration, rotation, restart, deployment or Git
commit/push occurred. Existing source remediation and commits are preserved.

## Required remediation before retry and credential-recovery recommendation

1. Provide and verify encrypted, access-restricted working storage with sufficient
   capacity for **all** plaintext working copies: physical clone, temporary/logical
   archive and disposable restore. Encrypting only the final archive would leave
   an unencrypted clone/restore on the current Docker disk. A suitable verified
   encrypted Linux-compatible backing store is needed to preserve PostgreSQL
   ownership/permissions; do not blindly copy cluster files onto NTFS bind mounts.
2. Present any host encryption, Docker-storage relocation or access-policy change
   as a separate reviewed operation with owner-controlled key recovery/rollback.
   Those host-wide operations are not implicitly approved by a narrow backup
   instruction and were not attempted here. Do not enable BitLocker or move
   existing Docker/WSL disks silently.
3. Establish the recovery-directory ACL and effective Docker access boundary,
   and a named maintenance window/control procedure excluding concurrent starts.
   Reverify original state, active consumers, capacity and encryption immediately
   before any future source RO mount; stop if exclusivity cannot be established.
4. Resume the **already approved Step 2D scope** only after these gates pass:
   source RO offline copy, exact-image isolated clone server, private logical dump
   and isolated disposable restoration under Step 2B safeguards. No redundant
   approval is needed for unchanged clone/backup/restore scope merely because
   this gate interrupted execution. Additional host/security/storage changes
   require their own explicit authorization.
5. After a verified recoverable copy and restore, obtain approval for exact-role
   credential recovery: inventory the affected application DB role and all
   consumers, rotate its confirmed historical password through protected input,
   and review least privilege. Do not modify the original role now, assume changing
   POSTGRES_PASSWORD rotates a persistent role, or restart the old applications.
   Administrator inventory/reset, JWT/session invalidation and webhook/provider
   rotation remain separately reviewed work; legacy schema gaps still apply.

**Stop after reporting.** Keep all five legacy containers stopped/restart=no.
This report does not authorize bypassing a storage gate, credential rotation,
migration, deployment or Batch 7 implementation.
