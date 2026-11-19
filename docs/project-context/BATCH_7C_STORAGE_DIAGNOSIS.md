# Batch 7C-S1: storage diagnosis and proposed safe recovery

2026-11-11, Asia/Bangkok. Branch `feature/v7-development`; HEAD remains
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`. Diagnostic-only work; Batch7C
builds were **not resumed**. No deletion, prune, service/daemon/WSL restart,
volume mount, database query, credential/configuration change, commit or push.

**Finding:** the machine entered Batch7C with inadequate free space after several
batches of retained artifacts and Docker storage growth. The immediate build
period exhausted that remaining headroom; its exact split among BuildKit,
images, guest storage and paging cannot be proven. Docker remains unresponsive,
so **no safe Docker deletion candidate or current Docker reclaimable estimate
is established**. Prefer additional capacity over guessing at protected resources.

## Measurement scope and interpretation

All sizes below use **GiB = 1,073,741,824 bytes**. Metadata was collected from
approximately09:57 through this report, UTC. Windows C: total capacity is
**510,530,678,784 bytes =475.469GiB**. At09:57:32UTC, available/free was
**5,100,249,088 bytes =4.750GiB**. At10:11:46UTC it was
**21,456,306,176 bytes =19.983GiB**; at10:13:39UTC it remained about19.98GiB.

The owner confirmed performing cleanup/storage changes during this interval.
The exact affected paths/resources have **not yet been supplied**. This diagnosis
performed no cleanup and cannot certify that the owner's changes preserved every
retained resource. Docker VHDX and pagefile measured sizes stayed unchanged across
the free-space increase; do not attribute it to a successful Docker cache cleanup.

Files were enumerated without following reparse points. File contents, database
records, hashes, secrets, VHD internals and WSL filesystems were not opened.
Read-attributes-only Windows handles supplied FileStandardInfo allocation;
sparse/compressed files used GetCompressedFileSize. File IDs distinguished hard
links. An initial Windows DirEntry zero-inode deduplication result was discarded;
the corrected metadata pass supplies the workspace total. Aggregate cache rows
can overlap/share hard links and **must not be added together** indiscriminately.
Directory/MFT/journal overhead and inaccessible files are not included.

[Microsoft FileStandardInfo](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_standard_info),
[GetCompressedFileSize](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getcompressedfilesizew).

## Host filesystem measurements

| Measured scope | Apparent file bytes, GiB | Allocated file bytes, GiB | Qualification |
|---|---:|---:|---|
| TokoAI workspace | 9.787 | 9.989 | 306,560 measured files; lower bound due one denied directory |
| Ignored `.venv` (workspace subset) | 8.813 | 8.946 | Do not add subsets to workspace total |
| Frontend (workspace subset) | 0.880 | 0.939 | Do not add subsets to workspace total |
| Current frontend dependencies | 0.475 | 0.529 | Do not add subsets to workspace total |
| `frontend/.next` generated output | 0.405 | 0.409 | Metadata only; not permission to delete |
| `.mypy_cache` generated types | 0.083 | 0.090 | Metadata only; not permission to delete |
| User Temp | 1.389 | 1.411 | Access-denied subdirectory; lower bound |
| Global npm cache | 0.936 | 0.941 | Metadata only; not permission to delete |
| Global uv cache | 0.276 | 0.287 | Metadata only; not permission to delete |
| Global pip cache | 0.668 | 0.670 | Metadata only; not permission to delete |
| User CrashDumps | 0.209 | 0.209 | Metadata only; not permission to delete |
| Windows Update Download | 0.493 | 0.493 | Metadata only; not permission to delete |

`C:\Windows\Temp` could not be enumerated (AccessDenied); its size is unknown,
not zero. The unreadable workspace directory is
`.venv/infra-test-cd01ef20b8714bde9cbedc2c18183738`; its ACL was not changed.
The rest of C: was not exhaustively profiled: these observations do not account
for every installed program, unrelated project or personal file.

### Pagefile, hibernation and virtual disks

| Exact host path | Apparent length | Allocation evidence | Current meaning |
|---|---:|---|---|
| `C:\pagefile.sys` |16,369,229,824B /15.244GiB|Windows WMI reports15,610MiB allocated; direct read-attribute allocation query unavailable|Not deletable; current usage5,072MiB initially/6,186MiB later, peak11,569MiB|
| `C:\hiberfil.sys` |6,547,689,472B /6.098GiB|File-length metadata only; direct allocation query unavailable|Windows-managed; no power-setting change proposed|
| `C:\swapfile.sys` |16,777,216B /16MiB|File-length metadata only|Windows-managed; retain|
| `C:\Users\Chanreach\AppData\Local\Docker\wsl\disk\docker_data.vhdx` |71,305,265,152B /66.408GiB|Allocated71,305,265,152B; not NTFS-sparse/compressed at inspection|Contains mixed protected/unrelated Docker data; never delete or compact under this scope|
| `C:\Users\Chanreach\AppData\Local\Docker\wsl\main\ext4.vhdx` |100,663,296B /96MiB|Allocation equals length|Docker Desktop engine disk; retain|
| `C:\Users\Chanreach\AppData\Local\wsl\{dad1f797-243c-43de-b96e-8b23617be254}\ext4.vhdx` |5,908,725,760B /5.503GiB|Allocation equals length|Unrelated Ubuntu storage; retain|

These are host file lengths/allocations, **not** the virtual disk maximum
capacity, filesystem used space, PostgreSQL size or Docker reclaimable space.
No VHD was mounted or parsed. Root page/hibernation-file timestamps are around
03:47:57-03:48:02UTC, before Batch7C; they do not establish when their sizes grew.

### Retained workspace evidence: excluded from recovery

| Exact workspace-relative path | Allocated GiB | Ownership/protection evidence |
|---|---:|---|
| `.venv/payment-postgres-tests-7d791501fc824bcdb82c8253077523a4` | 2.212 | Retained PG test evidence;171,969 files; created Nov9, last directory change Nov10; never open/remove |
| `.venv/tokoai-ci-xc3b6s11` | 2.148 | Batch7B report names this scanner/baseline evidence; created05:52UTC |
| `.venv/tokoai-ci-il2rffe2` | 1.812 | Batch7B report names this runtime/scan evidence; created06:00UTC |
| `.venv/browser-profiles` | 0.264 | Includes prior fixture browser evidence; retain |
| `.venv/batch7a-win-lock` | 0.216 | Batch7A lock/install evidence;5,496 externally linked file paths |
| `.venv/tokoai-ci-b_v3lzx6` | 0.002 | Aborted Batch7C context/logs/configuration; created09:09UTC; only1.75MiB |
| `.venv/tokoai-ci-zb0gt3nm` | 0.000 | Batch7C advisory/candidate/unit evidence; created09:06UTC; only81KiB |

Also retain all Step2H/Batch7A/Batch7B containers, images, volumes, manifests,
archives and diagnostic directories, original incident evidence, old dependency
rollback trees and the protected legacy data. Duplication/reproducibility alone
is not permission to discard evidence. Scanner tools/archives are included in
the protected Batch7B directory totals.

## Cause assessment

| Candidate contributor | Evidence | Confidence and limits |
|---|---|---|
| Inadequate starting headroom | Batch7C began with9.89GiB; an8GiB override was attempted and removed after exhaustion; original12GiB runtime floor remains | High: the available reserve was insufficient; exact allocation demand was not forecast accurately |
| Repeated synthetic/image activity and VHD expansion | Step2E recorded Docker data VHD file length57.81GiB; now66.408GiB, approximately8.60GiB larger. Data/engine VHD last writes around09:31:56UTC during the incident | High for cumulative file growth across multiple batches; medium for build-related contribution; no pre7C VHD allocation snapshot to attribute all8.60GiB to that build |
| Retained local evidence | `.venv` already occupies8.95GiB; the two documented7B roots alone occupy3.96GiB and predate7C | High for persistent capacity consumption; not a reason to remove protected evidence |
| Candidate context copies | Both new7C evidence roots together occupy less than2MiB | High: these host-side copies cannot explain multi-GiB exhaustion; image layers/cache reside elsewhere |
| Paging/memory pressure |15.244GiB pagefile reservation and11.298GiB peak used; WSL process working set about1.45GiB at a later read | Medium contributor, not proven growth: no comparable pre7C pagefile allocation baseline, memory states are not additive or historical build peaks |
| Other Windows activity |Temp1.41GiB includes about0.921GiB RdClientAutoTrace ETLs and0.239GiB VSCode installer; global caches about1.9GiB before hard-link overlap | Confirmed unrelated/shared consumers; traces span Nov4-11, so not all caused by7C. No trace/dump contents inspected |
| Owner cleanup |Owner confirmed cleanup during diagnosis; free space rose by about15.23GiB without this task deleting anything | High that owner intervention occurred; exact removed resources and preservation effects unknown |

The strongest supported explanation is **cumulative retained storage plus too
little reserve for a new build**, with possible paging/shared-cache growth.
Exact immediate attribution to BuildKit versus installed layers versus another
process remains unresolved. Timestamps alone do not prove a unique cause.

## Docker health and preservation

Bounded read-only server-version queries timed out after15seconds, both before
and after the observed headroom recovery. Docker Desktop/backend processes exist,
but this does not establish a healthy engine. No daemon/WSL restart was attempted.
Consequently current image sizes, BuildKit/cache IDs, stopped-container inventory,
volume sizes and Docker-reported reclaimable capacity are **unavailable**.
Docker reclaimable bytes, if later returned, would still be guest-side estimates;
they do not guarantee equal Windows C: recovery or prove TokoAI-only ownership.

Last independently verified legacy snapshot:
`.venv/batch7c-before.json`, **2026-11-11 09:04:35UTC**, all five stopped/restart=no:

- Backend `e3dbd5d7f858ed498609293776d461eb2a40dd930d200ee9b49411f226862b8b`
- Worker `302cc1ecc1bd43fc942d8f6cef8fee17c0ff1bdefe3b9a7d91f22f299252be54`
- Frontend `c54a059520113d69bdda781645ce2fd09b13c66315d2478122cc31f4e53a8871`
- PostgreSQL `3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857`
- Redis `fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95`

**Fresh container/volume preservation cannot be certified while the engine is
unresponsive**, especially with owner cleanup details unspecified. This task
issued no container/volume mutation or data-access command. Host VHD files remain
present; presence/length is not byte integrity or in-guest volume verification.
Native Windows PostgreSQL17 and pgAgent were observed Running/Automatic; neither
was changed. Ubuntu/WSL was not started, stopped, reset or accessed internally.

## Ranked recovery proposals: no actions authorized or performed

A generated cache is rebuildable, not automatically approved for deletion.
Before any separately approved removal: verify its resolved absolute path stays
inside the intended workspace, remeasure it, confirm no consumer, check Git status,
and retain required evidence. Use only that exact target, never glob/global prune.

### Confirmed generated workspace candidates

| Rank | Exact target | Estimated recoverable file bytes | Ownership evidence | Evidence/other-project effect | Risk | Exact proposed action |
|---|---|---:|---|---|---|---|
|1|`C:\Users\Chanreach\Documents\TokoAI\.mypy_cache`|96,395,512B /0.090GiB|Workspace-local Python3.12 cache layout/CACHEDIR.TAG; no tracked files; all measured files single-link|Loses regenerated typing cache; no database or retained logs removed|Low, after idle/ownership check|After separate approval, remove only this cache directory; allow regeneration on a later approved type check|
|2|`C:\Users\Chanreach\Documents\TokoAI\frontend\.next`|439,357,432B /0.409GiB|Next output/BUILD_ID/manifests; Git-ignored/untracked; all single-link; no node process observed at check|Loses current standalone/build output and availability until rebuild. Prior fixture logs/OCI images remain. If actual build output is required as retained evidence, exclude this candidate|Low-medium/conditional|Only after owner explicitly classifies this generated output as disposable, remove this exact directory; rebuild only in separately authorized validation|

Combined upper bound is **535,752,944B /0.499GiB**. This does not provide the
recommended build reserve; deleting/reinstalling current node_modules is not
recommended because it must be recreated for frontend validation.

### Uncertain, shared or explicitly protected resources

| Exact resource | Measured footprint / safely recoverable under present boundaries | Ownership/evidence effect | Risk | Proposed action |
|---|---|---|---|---|
|Global `C:\Users\Chanreach\AppData\Local\npm-cache`|0.941GiB footprint;0 proven safely eligible|Shared with other projects; no exclusive ownership evidence|Medium/uncertain|Retain; no global npm-cache clean. Owner review needed before any future exact-scope proposal|
|Global `C:\Users\Chanreach\AppData\Local\pip\Cache`|0.670GiB footprint;0 proven safely eligible|Shared package cache; other-project/offline use unknown|Medium/uncertain|Retain; no pip cache purge|
|Global `C:\Users\Chanreach\AppData\Local\uv\cache`|0.287GiB footprint; only0.076GiB single-link bytes;0 approved|5,496 file paths have other hard links; deleting cache entries would not free their full allocation|Medium/uncertain|Retain; do not claim0.287GiB recoverable or prune shared cache|
|`.venv/npm-cache-batch4`, `.venv/npm-cache-batch5`|0.309/0.487GiB;0 approved|Historical batch cache names are not sufficient deletion authority; preserve evidence context|Uncertain|Retain pending owner evidence-retention decision|
|`.venv/frontend-dependencies-before-batch4`, `...before-batch5`|0.229/0.408GiB;0 approved|Retained rollback/dependency material; batch4 preservation documented|Protected/uncertain|Retain; do not remove as generic dependencies|
|`%TEMP%\DiagOutputDir\RdClientAutoTrace`|about0.921GiB;0 eligible|Unrelated Remote Desktop traces, possibly useful diagnostics/sensitive data|High/outside project|Retain; do not read contents or delete. Owner/provider review only|
|`%TEMP%\vscode-stable-user-x64\CodeSetup-stable-dcd3ad6e368fbe19d03f37054a40dbaf40d676f4.exe`|256,385,024B /0.239GiB;0 proven eligible|VSCode update artifact; installer activity/retention unknown|Medium/outside project|No action; owner may review installer/update status separately|
|Windows Temp/Update Download/CrashDumps|Temp unknown, update0.493GiB, dumps0.209GiB;0 eligible|OS/unrelated diagnostics; one scope denied|High/outside project|No cleanup utility, ACL change or deletion|
|Docker images/cache/stopped containers/volumes|Current usage/reclaimable unknown;0 safe candidates|Shared mixed original/other-project data; daemon unavailable|High/protected|No system/volume/builder prune. Once engine responds, read-only inventory and immutable-ID ownership review first|
|Docker/Ubuntu VHDX and Windows page/hibernation files|Large footprints above;0 eligible|Protected mixed data or Windows-managed state|Critical/prohibited|No deletion, truncation, relocation, compaction, pagefile/power-setting change or WSL reset under this scope|
|All original/incident/Step2H/7A/7B retained evidence|Protected, irrespective of size|Explicit user preservation boundary|Prohibited|Keep intact; duplication does not authorize removal|

## Practical next step and minimum headroom

**Recommend additional capacity, not deletion of protected/shared resources.**
The current code minimums remain12GiB for runtime validation and10GiB for the
synthetic suite; the8GiB override was removed in7C. These are gates, not proof
of sufficient peak capacity. For resuming the full image/backend/frontend/recovery
workload, plan **at least30GiB free on the actual backing C: volume**, run heavy
builds/tests sequentially, and stop new allocations before free space falls
below12GiB. This recommendation is conservative; no peak-capacity benchmark
completed. Current approximately20GiB is below that operational target.

A new dedicated disposable build host/storage destination with enough capacity
is preferable if C: cannot gain headroom safely. Do not relocate or compact the
existing Docker VHDX containing retained original data as an implicit shortcut.
Any new storage, migration or host configuration needs separately reviewed scope.

Before future action, obtain the exact owner cleanup paths, verify evidence
retention, and reverify Docker health, five immutable original IDs/stopped/no-restart,
original volume identities/no active consumer and unrelated projects. A daemon/WSL
restart is a separate authorization decision, not part of this report. Only then
consider a separately approved narrow cache removal or fresh validation run.

## Evidence and work verification

- Metadata-only helper and aggregate outputs: ignored `.venv/storage-s1-*`.
- Corrected workspace pass measured306,560 files, one access-denied scope;
  virtual disks were inspected only as host files, with no mounts or hashes.
- Allocated totals, single-link estimates and generated-cache layouts cross-checked;
  Git confirms build caches contain no tracked files.
- Report/current-context changes only; no product implementation/test/build was run.
- Earlier7B/7C/incident reports and all retained data/evidence were not modified by
  this task. Owner cleanup is separate and not audited by this statement.
