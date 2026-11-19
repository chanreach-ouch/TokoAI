# Security recovery Step 2: exposure gate stopped before backup

Subsequent update: [Step 2A](SECURITY_RECOVERY_STEP_2A.md) obtained administrator
read-only firewall visibility under conditional network-containment approval.
No rule was applied: current reads attribute both host 5432 listeners to native
PostgreSQL, differing from this earlier snapshot, and shared WSL/HNS scope remains
unresolved. This document preserves dated Step 2 evidence; it is not the current
listener-ownership assertion. The backup exposure gate is still closed.

2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint `2e3cf17`.

**Stopped at the exposure gate. No backup was created and no restoration was
attempted.** The user's instruction requires stopping before other work if
immediate exposure is suspected. The combination below meets that condition:

- TokoAI PostgreSQL/Redis are still published on wildcard host bindings.
- A physical Wi-Fi interface is active on the Windows **Public** network profile.
- An enabled Public-profile inbound Allow rule permits TCP to Docker Desktop's
  backend from Any remote address, on Any local port, without IPsec authentication.
- The prior assessment confirmed that a historical-default password authenticates
  the persistent Docker database's superuser-capable application role. It has not
  been rotated.
- Firewall port-filter enumeration also emitted AccessDenied, so the effective
  policy cannot be exhaustively established from the returned partial results.

This is **suspected immediate beyond-host exposure**, not proof of Internet
reachability or successful access by another machine. No external probe,
penetration test, remote connection, live authentication or provider call was made.
No firewall, network, port mapping, credential, service or data change was applied.

## Exact targets and preservation

The preflight used only the five previously verified TokoAI container IDs and
the two named data volumes through local Docker context `desktop-linux`. It did
not enumerate or inspect unrelated Docker projects.

| Asset | Exact target / observed state |
|---|---|
| Source PostgreSQL | `tokoai_db`, `3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857`; Compose project `tokoai`, service `postgres`, image `pgvector/pgvector:pg16`; running |
| Configured source database/role | Database `tokoai`, role `postgres`, from existing container configuration; catalog/client verification deferred by the exposure gate |
| PostgreSQL data | `tokoai_postgres_data`, mounted read-write at `/var/lib/postgresql/data`; original September 29 creation metadata retained |
| Redis | `tokoai_redis`, `fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95`; project `tokoai`, service `redis`, image `redis:7-alpine`; running |
| Redis data | `tokoai_redis_data`, mounted read-write at `/data`; original September 29 creation metadata retained |
| Docker network | Existing `tokoai_default`, unchanged |
| Backend | `e3dbd5d7f858`; exited, restart policy `no` |
| Worker | `302cc1ecc1bd`; exited, restart policy `no` |
| Frontend | `c54a05952011`; exited, restart policy `no` |

PostgreSQL/Redis retain their original observed start times and restart=always
policies. No container was started, stopped, recreated, rebuilt or deleted in
Step 2. No volume or existing evidence was unmounted, removed or overwritten.

The source is the **Docker PostgreSQL 16** instance, not native Windows
PostgreSQL 17. Native Windows also has a separate postgres-owned IPv4 listener
on port 5432, and the `postgresql-x64-17`/`pgagent-pg17` services remain running.
No native database connection or Windows service-control operation was made.
The earlier assessment's Docker PostgreSQL 16.15 catalog findings remain dated
evidence; no new server/catalog query was made after this exposure stop.

## Network findings

Read-only Docker/OS evidence:

| Observation | Finding |
|---|---|
| Docker port mappings | HostIp empty/wildcard for PostgreSQL 5432 and Redis 6379 |
| Observed Docker-owned listeners | `::`:5432 and `::`:6379, owned by com.docker.backend |
| Additional Redis forwarding listener | `::1`:6379 owned by wslrelay; loopback forwarding does not negate wildcard publication |
| Separate native listener | `0.0.0.0`:5432 owned by native postgres, not the Docker source |
| Application listeners | No 3000/8000 listener was observed; Step 1 application containment remains intact |
| Active physical interface | Wi-Fi, Up, Public profile; IPv4 connectivity reported Internet. No remote address was probed |
| Firewall profile state | Public/Private/Domain profiles reported enabled. Enabled firewall alone does not negate an explicit Allow rule |

The returned ActiveStore enabled-inbound rule was:

```text
Rule:
TCP Query User{724B885D-87A1-4387-961C-DCB25CFBB030}C:\program files\docker\docker\resources\com.docker.backend.exe

Action: Allow
Profile: Public
Program: C:\program files\docker\docker\resources\com.docker.backend.exe
Protocol: TCP
Local port / remote port: Any / Any
Local address / remote address: Any / Any
Interface / service: Any / Any
IPsec authentication / encryption: NotRequired / NotRequired
Edge traversal: DeferToUser
```

An edge-traversal setting is not a localhost-only restriction. This rule
potentially permits beyond-host attempts against ports owned by Docker Desktop
on the attached Public network. PostgreSQL's known credential makes that a
material immediate-risk condition; Redis authentication was not probed and must
not be presumed safe.

Other effective block rules, IPv4/IPv6 behavior, WSL/Hyper-V/HNS filtering,
upstream routing and host-network protections could limit actual reachability.
Their combined effect is **unverified**, especially because enumeration was
partial. No claim is made that the services are Internet reachable or that
native PostgreSQL shares the Docker role/password. No remote system was contacted.

The initial helper incorrectly labeled its overall read as successful despite
a nonterminating Windows AccessDenied error. The original snapshot was retained;
a separate reviewed record marks coverage as **PartialRead**. Partial results
are not being presented as a complete firewall audit or proof that no blocking
rule exists. The positive Allow rule and wildcard listeners are sufficient for
the user's **suspected** exposure stop condition.

## Backup and restoration status

| Required stage | Result |
|---|---|
| Exact container/volume/containment preflight | Passed, metadata only |
| Exposure gate | **Blocked: suspected immediate exposure and incomplete effective-policy visibility** |
| Fresh catalog identity and matching PostgreSQL client check | Not attempted after stop condition |
| Private backup directory and ACL verification | Not attempted; no safe-storage location was established or claimed |
| Backup filename/archive/manifest | **None created** |
| Transaction-consistent pg_dump | **Not run** |
| Supported PostgreSQL archive/integrity validation | **Not run; no archive exists to verify** |
| New disposable database/container | **None created** |
| Restore/schema/constraint/index/aggregate checks | **Not run** |
| Rehearsal cleanup | Not applicable; no rehearsal resources exist |

There is no recoverable copy from this step, no backup integrity assertion and
no successful restore claim. Existing synthetic Batch 6 archives/test fixtures
were not inspected, reused or substituted for a backup of this persistent DB.

## Narrow restriction plan: approval required

Do not implement this plan under the current authorization. The user explicitly
withheld approval for firewall, Docker networking and host-port changes.

1. Obtain administrator-assisted **read-only effective-policy visibility**
   sufficient to resolve AccessDenied and identify all relevant application,
   port, interface, remote-address, profile and Hyper-V/HNS filters. Keep all
   changes disabled until their exact scope/rollback is reviewed. Read-only review
   is already within Step 2's authorization; the missing element is sufficient
   operating-system access, not permission to change a rule.
2. Prepare a temporary restriction scoped to **Docker Desktop's backend program**
   and only its published TCP 5432/6379 data-service traffic, covering the relevant
   active profiles/address families. Preserve intended local management/backup
   access. Confirm that a rule targets the actual forwarding path rather than
   assuming a program rule alone covers every HNS/WSL route.
3. Do not disable the broad Docker rule wholesale or add a blanket global 5432
   block: either could affect unrelated Docker projects or native PostgreSQL.
   Do not stop Docker Desktop, alter Windows service/firewall profile defaults,
   detach networks, change credentials or recreate the data containers implicitly.
4. Review rule precedence, local/remote scope, any internal Docker traffic impact
   and an exact rollback before applying an approved restriction. Verification
   must distinguish Docker IPv6/wildcard ownership from native IPv4 PostgreSQL.
   Any non-loopback verification requires separately agreed scope; no external
   penetration or remote-system test is authorized here.
5. For longer-term recovery, propose no published PG/Redis host ports or reviewed
   explicit loopback-only bindings with authenticated internal networking.
   Existing port mappings generally require container replacement rather than
   a harmless in-place configuration edit. That would need separate approval,
   backup/restore evidence and exact named-volume preservation, not compose down,
   down -v or a data-container recreation now.

No restriction has been applied and no credential was rotated. App restart=no
does not protect direct access to PostgreSQL/Redis.

## Backup/rehearsal plan after the gate is cleared

This is a prepared sequence, **not executed work** and not permission to bypass
the exposure stop. After separately approved protection clears the gate, resume
the existing Step 2 backup/rehearsal authorization if its exact targets and scope
remain unchanged; additional backup approval is not needed merely because this
gate interrupted execution. Reverify the targets before resuming:

1. Keep legacy applications stopped/restart-disabled. Recheck the exact source
   database through a bounded read-only local catalog connection and verify the
   PostgreSQL client version inside the matching PostgreSQL 16 container. Do not
   accidentally use native Windows PostgreSQL 17 or overwrite a different DB.
2. Establish a unique private directory **outside the repository, Git, public and
   Docker build paths**, with approved owner/process access and verified Windows
   ACLs, protected media and sufficient storage. No such directory was created
   by this step. If the intended owner cannot read/recover it or unauthorized
   principals can access it, stop before dumping. Do not weaken unrelated ACLs.
3. Create a uniquely named custom-format transaction-consistent pg_dump using
   the matching client. Never put a password in argv/logs or publish archive
   contents. Preserve the original DB/volume and capture completion status.
   A full DB archive may contain sensitive business/account records, so protect
   it accordingly; no data/hashes belong in the report or manifest.
4. Validate archive structure/readability with supported PostgreSQL tooling and
   a protected integrity manifest. Record only target/version/time/file size and
   archive checksum/verification metadata, never credential values, role password
   hashes or customer samples. No new role-password export is necessary.
5. Rehearse restore on a **new uniquely owned local PostgreSQL 16/pgvector test
   container/database**, with no published ports, no live credentials/workers,
   and networking/egress restricted for the rehearsal. Protect its storage to
   the same level as the sensitive source archive. Never overwrite an existing DB.
6. Use the trusted archive only. Verify schema/extensions/FKs/checks/indexes and
   compare approved non-sensitive aggregate consistency results under a reviewed
   source-snapshot/restore comparison plan. Do not claim a later live count equals
   the dump snapshot if any other writer could have changed it. Emit no customer
   records, hashes, contacts or financial-reference samples.
7. Record verification, retention and recovery instructions. Remove only newly
   created rehearsal resources whose exact ownership is proven, if that cleanup
   remains authorized; preserve the source DB/Redis volumes, old containers and
   incident evidence. Never clear old queues or replay uncertain business work.

## Data preservation, evidence and stop decision

This step performed only exact-target Docker metadata reads, local listener/
profile/firewall metadata reads and documentation. The same TokoAI data-container
IDs, original start times and named-volume mounts/creation metadata were observed;
applications remained stopped with restart=no. No SQL, Redis data command,
database authentication, dump, restore, seed, DDL/DML or migration was run.
No unrelated project was inspected, and no native Windows service was modified.

This is infrastructure preservation evidence, not a row-level/byte-level data
integrity attestation: no database contents or customer records were read. Safe
metadata is retained under ignored `.venv/security-step2-*`, including the original
and reviewed partial-firewall snapshots. No new archive, password/hash inventory,
customer export or rehearsal environment was written to Git or elsewhere.

**Next required approval:** applying narrowly scoped data-service exposure
protection that preserves native PostgreSQL and unrelated projects, informed by
administrator-assisted effective-firewall visibility.
After protection is verified, rerun this gate and establish safe storage before
using the approved backup/rehearsal scope. The present approval does not authorize
network changes, real credential/account rotation, schema migration or deployment.

Stop after reporting. No commits, pushes, deployment, credential rotation, native
service change, legacy application restart or Batch 7 implementation occurred.
