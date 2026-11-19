# Security recovery Step 2E: secure storage recommendation

Subsequent approved [Step 2F](SECURITY_RECOVERY_STEP_2F.md) completed the isolated
read-only metadata measurement: about 64 MiB source footprint, no detected
filesystem dependency/error/change, helper removed and originals preserved.
The unknown-size statements and proposed measurement below are dated Step 2E
evidence. The planning floor remains 32 GiB free; no encrypted storage or backup
has been created.

2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`. Administrator storage inventory:
22:15:12-22:15:20 Bangkok. Preservation evidence consolidated at 22:20:04.

**No suitable encrypted recovery destination is currently identified.** Recommend
a dedicated Windows-Home-compatible **encrypted external SSD**, containing a new
ext4 VHDX for the writable clone/restoration and a private archive directory.
This avoids encrypting C: or relocating Docker Desktop. Its exact device,
capacity and WSL-to-Docker compatibility must be verified before use.

The immediate next approval should be **source metadata-only sizing**, not a
backup or storage format. The PostgreSQL cluster size remains unknown because
its original volume has not been mounted or inspected. No source files, personal
files, encrypted-container contents or backup records were read in this task.
No storage was created/mounted, encryption enabled, permissions changed,
containers started or data copied.

## Available storage and encryption evidence

The read-only UAC inventory completed with an administrator token and no recorded
errors. It queried disk/partition/volume, BitLocker, Storage Spaces/registered
disk-image, process/tool and WSL registration metadata. No recovery keys or
password values were selected or exported.

| Available item | Finding | Suitability now |
|---|---|---|
| One internal disk, Disk 0 | Micron NVMe, 512,110,190,592 bytes, GPT, healthy, boot/system disk | Preserve; no repartitioning or host-wide encryption proposed |
| C: data/OS filesystem | NTFS, 510,530,678,784 bytes; **29,137,993,728 bytes free, about 27.14 GiB**, at inspection | Unencrypted; not a verified secure working destination |
| EFI/system partition | 600 MiB partition, FAT32, hidden/system | Boot infrastructure, not recovery storage |
| Microsoft reserved partition | 16 MiB, reserved | Not usable storage |
| Windows recovery partition | About 888 MiB, hidden recovery partition; about 85 MiB filesystem free | Preserve; not an independent spare data volume |
| External/removable drive | No attached USB disk, removable data volume or additional physical data disk returned | None available in this inspection |
| Secondary encrypted volume | None identified | Not available |
| Storage Spaces virtual disk / registered disk image | Enumeration returned no instances | No secure candidate identified; this is not a scan for dormant private image files |
| Docker data VHDX | Known file length **57.81 GiB**, on C:; EFS encrypted attribute false | Existing data/evidence; not a new encrypted destination or a PG size estimate |
| Registered WSL storage | Ubuntu and docker-desktop registrations; Ubuntu backing location on C:, Docker data disk known on C: | No separately verified encrypted Linux working store |
| Mounted third-party encrypted container | None identified by attached-volume/process/tool metadata | Not available on current evidence |

BitLocker returned C: **FullyDecrypted / Protection Off / EncryptionMethod None /
0% encrypted**. Windows is **11 Home Single Language**, build 26200. WSL version
is **2.6.2.0**, with kernel 6.6.87.2-1. Get-VHD/New-VHD PowerShell cmdlets were
not available; DiskPart is present but was not invoked to configure anything.

No matching VeraCrypt/Cryptomator/AxCrypt/Gpg4win/Dokan/ImDisk installation was
found in inspected uninstall metadata. The checked encryption commands were not
on PATH and no matching active encryption process was returned. These checks do
not prove that every encryption product or unmounted encrypted file is absent.
Personal directories were not searched. An owner-supplied dormant container or
unconnected encrypted drive would need separate path/device metadata review;
its protection cannot be assumed.

Restricted folder ACLs do not establish encryption. Likewise, a VHDX is not
encrypted merely because it contains ext4. Neither observed C: free space nor
the presence of manage-bde proves that this PC can provision BitLocker To Go.
Microsoft's manual BitLocker management is available on Pro/Enterprise/Education,
not Home; Home Device Encryption is a separate capability and was not enabled
here. [BitLocker editions](https://support.microsoft.com/en-au/windows/security/encryption/bitlocker-drive-encryption),
[Device Encryption](https://support.microsoft.com/en-us/windows/security/encryption/device-encryption-in-windows).

## Capacity assessment and a narrow measurement

**A reliable minimum cannot be established from available metadata alone.**
The 57.81 GiB Docker VHDX includes images, unrelated projects, filesystem overhead
and possibly unused extents. It is not the size of `tokoai_postgres_data`.
Sparse-file apparent sizes can also differ from allocation. No Docker disk-usage
walk, original-volume scan or source mount was used to bypass this restriction.
The change from Step 2D's 24.36 GiB free to 27.14 GiB is a new host observation;
this task performed no cleanup and does not infer its cause.

The complete workflow needs:

| Component | Required capacity basis |
|---|---|
| Offline physical clone, S | Complete cluster, including WAL/hidden files and required dependencies, preserving metadata; size unmeasured |
| Logical custom archive, A | Complete TokoAI dump; compression/data characteristics unknown, no guarantee that it fits a fixed percentage of S |
| Disposable restoration, R | Restored data, indexes, extension objects and restore overhead; unknown before rehearsal |
| Temporary/WAL space, T | Recovery/restore growth and approved temporary files on encrypted working storage |
| Safety margin, M | Filesystem overhead plus operational headroom; must not fill the host or working filesystem |

Total free working capacity must cover **S + A + R + T + M**, including both the
outer encrypted filesystem and inner VHDX free space. A declared sparse VHDX
virtual size does not reserve that much physical disk space.

After measuring S, a provisional purchasing/planning allowance is
**max(8 x S, 32 GiB) free**, excluding unrelated use. This is an explicit
conservative planning heuristic, **not a measured minimum or guaranteed upper
bound**: it budgets the clone, archive, rebuilt restore, scratch/WAL and margin.
For illustration only, S=10 GiB suggests 80 GiB free; S=20 GiB suggests 160 GiB.
These examples are not claims about TokoAI's data. Revalidate budgets and stop
before low-space thresholds during any later approved rehearsal. Do not buy or
format a particular capacity solely from the Docker VHDX length.

Proposed separate measurement, **not run**:

1. Reverify PostgreSQL full ID
   `3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857`,
   source `tokoai_postgres_data`, all five originals exited/restart=no, no active
   source consumer and a coordinated maintenance owner/window.
2. Use only existing pinned image
   `sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b`
   as a uniquely identified metadata helper, overriding its entrypoint so no
   PostgreSQL/init process runs. Network=none, restart=no, no ports, no Docker
   socket, read-only root, no added privileges; use a verified source-compatible
   OS UID rather than changing permissions.
3. Mount **only the original PG volume read-only** and perform an inode/directory
   metadata walk: allocated bytes, apparent bytes, file/directory counts and
   symlink/external-dependency counts. Do not open file contents, follow external
   links, read PG data/configuration, hash files, output filenames or inspect
   Redis. If a dependency leaves the approved source, report and stop.
4. Emit only aggregate non-sensitive numbers, detach the helper and verify
   source/container/volume preservation. Any cleanup must target only that
   newly created helper; never remove the volume or original container.

This limited source-RO measurement requires **new explicit approval**, because
it permits metadata access before Step 2D's storage gates have passed. It is
not covered by the present no-volume-access task and is not a workaround that
authorizes copying data. An inode walk can size the cluster while keeping its
contents unread; A/R still need planning headroom and later verification.
PostgreSQL requires a complete consistent cluster for filesystem backup, not
selected table files. [PostgreSQL filesystem backup](https://www.postgresql.org/docs/16/backup-file.html).

## Recommended storage layout and Linux compatibility

Use a dedicated external SSD whose encryption works independently of Windows
Pro features, with device identity, firmware/security state and key recovery
verified before approval. A hardware-encrypted USB mass-storage SSD is one
practical fit for this Home installation. For example, the manufacturer describes
the IronKey VP80ES as OS-independent and driverless; this demonstrates the
category, not a purchase decision or security certification of a device we have
tested. No model, local price, availability or capacity is promised.
[Manufacturer compatibility information](https://www.kingston.com/unitedkingdom/en/ssd/ironkey-vp80es-encrypted-external-ssd).

Proposed layout, not created:

- An operator-private directory on the verified encrypted external device,
  outside repository/build/public paths, with a protected archive/manifest area.
- A **new dedicated VHDX file** on that encrypted device, containing ext4 and
  separate clone/restore directories. Both writable PostgreSQL datasets, WAL
  and approved temporary outputs stay on this protected working filesystem.
- Original Docker/WSL disks and source volumes remain where they are, offline.
  No relocation, reuse of Ubuntu's system VHD or host-wide BitLocker is needed.

The outer NTFS filesystem can hold binary archives and VHDX files. It is **not**
the proposed live PGDATA filesystem. ACLs alone, an encrypted zip, a network
folder or a plain NTFS bind mount do not establish the writable Linux semantics
needed for database ownership, permissions, symlinks and WAL durability.

Microsoft documents mounting a dedicated VHD through WSL; direct physical USB
disk attachment has limitations, so this recommendation uses a **VHD file on the
unlocked external filesystem**, not an assumed direct WSL USB mount. Docker
recommends Linux filesystem paths for Linux-container bind mounts.
[WSL disk/VHD mounting](https://learn.microsoft.com/en-us/windows/wsl/wsl2-mount-disk),
[Docker WSL filesystem guidance](https://docs.docker.com/desktop/features/wsl/best-practices/).

**The exact external-VHD/WSL/Docker path is unverified on this PC.** Before any
source data access, separately approve and run an empty synthetic test of the
new disk only: WSL mount visibility in Docker, numeric owner/mode preservation,
0700 directories, symlink behavior, fsync, private-socket use, and clean
stop/unmount/remount persistence. Confirm that every writable bind resolves to
the encrypted ext4 filesystem and cannot silently fall back to Docker's C: disk.
Do not initialize/format an existing disk or assume Hyper-V cmdlets are installed.
If integration fails, stop before copying the source; no fallback to NTFS or
unencrypted Docker named volumes is authorized.

## Option comparison

| Option | Safety / compatibility | Cost | Complexity / decision |
|---|---|---|---|
| Existing C: + ACL-only folder | Unencrypted; does not meet the gate | No purchase | Reject for sensitive working copies |
| Existing encrypted secondary/external volume | None identified | Could avoid purchase if owner supplies one | Reinspect exact device/protection before considering it |
| Software-encrypted file container on C: | Possible future design, but no installed/verified tool, uncertain space and nested Linux integration | No new disk if space suffices | Additional encryption software/key setup and compatibility review; not selected |
| Standard external SSD + software encryption | Can protect storage if provisioned correctly; still needs ext4 layer | Lower hardware cost category, plus setup | New software/provisioning and recovery verification; alternative, not ready |
| **Dedicated Home-compatible hardware-encrypted external SSD + ext4 VHDX** | Protects archives and writable Linux datasets without changing current host disks | Higher upfront hardware cost; capacity chosen after sizing | **Recommended**, subject to empty integration test and access/key controls |
| Enable host encryption / upgrade Windows / relocate Docker | Broader operational scope than needed | Possible licensing/time cost | Not selected; user explicitly excluded automatic host-wide changes |

VeraCrypt is an example of software supporting encrypted file containers on
Windows 11, but it is not installed/verified here and no installation is
authorized. [VeraCrypt container documentation](https://veracrypt.io/en/Beginner%27s%20Tutorial.html),
[supported systems](https://veracrypt.io/en/Supported%20Operating%20Systems.html).
Cost comparisons are qualitative; no shopping price or order was obtained.

## Access, operator, key and retention controls

- Create ACLs only on the newly approved recovery directory: operator and agreed
  recovery principals, necessary SYSTEM access, no broad user write/read grant.
  Inside ext4 use private directories and the verified PostgreSQL UID. Review
  Docker administrators as trusted actors; container isolation does not exclude
  someone who controls the daemon. No permissions were changed in this task.
- Verify effective named-pipe and WSL Docker socket access using appropriate
  security-descriptor methods. Step 2D's failed Get-Acl pipe attempt did not prove
  either restricted or unsafe permissions. Do not change global groups, services
  or daemon settings without a separate concrete authorization.
- Establish a named maintenance operator/window: no competing Docker Desktop,
  IDE/Compose task, scheduler or other operator may start these exact originals.
  Keep restart=no; use a restricted run record/lease that all recovery tools
  honor, and recheck source state/active consumers at every transition. An
  advisory lease is **not enforcement against arbitrary Docker administrators**.
  If technical start-denial beyond coordinated operator control is required,
  verify a supported per-target authorization mechanism before claiming that
  gate is met; do not introduce a global daemon block to simulate it.
- Keep unlock/recovery material in an owner-controlled password manager or
  separate protected recovery record, never on the sole encrypted device, in
  Git, argv, logs or this report. Verify recovery before placing the only backup
  on it. Do not initialize/reset a device to recover a forgotten key.
- Keep logs, archive spooling and temporary dataset files off unencrypted C:.
  No raw SQL/customer logs or live provider environment should be activated.
  New recovery containers must use clone-only storage, network=none, no ports,
  no Docker socket and reviewed private logging/runtime paths.
- Retain originals and incident evidence until recovery is verified and release
  is explicitly approved. Define an owner, review date and separate encrypted
  backup copy before deleting any working clone. No automatic retention purge
  is authorized. Ordinary deletion/TRIM is not a promised secure wipe on SSDs;
  any device-wide cryptographic erase affects all device content and needs
  separate approval. Never wipe originals or unrelated files.
- If preparation fails, leave sources offline, stop/detach only the newly owned
  synthetic resources, and preserve diagnostic metadata. Unmount only the exact
  new VHD path after all writers exit; never use an all-disks unmount or
  `wsl --shutdown` as cleanup. Lock/eject the external device only after clean
  database stop and filesystem detach. No rollback should start the old stack.

## Exact next approval and completion status

Recommended next authorization:

> Approve one read-only metadata sizing helper for the exact stopped
> `tokoai_postgres_data` source and pinned image identified above, with no file
> contents, external-link following, database startup or data copying. Permit
> only aggregate byte/count results, preservation verification and cleanup of
> that newly created helper. Keep all originals stopped/restart=no.

After sizing, provide/connect an owner-approved encrypted external SSD for a
metadata-only device check. Then review a concrete preparation approval naming
its immutable device identity, blank/new storage targets, size, directory/ACLs,
key-custody method, new VHD/ext4 creation and synthetic integration test. No
device formatting, tool installation, encryption enablement or mount is approved
by the current task. Never format based on a drive letter alone. Step 2D's
same-target backup/restore approval remains conditional on these storage/control
gates; do not request redundant backup approval for unchanged scope once passed.

Checks completed: administrator storage inventory without recorded errors,
platform/tool metadata, official-source feasibility review, and exact preservation
comparison of all 18 containers/two original volumes against Step 2C. The five
legacy containers remain exited/restart=no; native PostgreSQL/pgAgent service
metadata and Ubuntu/docker-desktop states remain unchanged. Native 5432 remains;
no relevant 6379/3000/8000 listener was observed. A sandbox-limited platform CIM
read returned AccessDenied, then the same read-only query succeeded outside that
sandbox; it was not an encryption change or suppressed inventory failure.

Evidence is retained in ignored `.venv/security-step2e-*`; no database/customer
content, password hashes, recovery keys or personal files were exported. Only
inspection metadata and repository documentation were written. No new container,
volume, mount, encrypted container, archive, backup or restore exists from this
step. No encryption, permissions, Docker settings, Windows services, credentials,
schema, Git commit/push, deployment or Batch 7 work was changed/performed.

**Stop after reporting.** Storage recommendation is complete; secure storage
preparation, sizing and backup execution are not complete or tested.
