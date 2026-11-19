  # Security recovery Step 2A: targeting conflict; no network change

  2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint `2e3cf17`.
  Administrator inspection: 20:42:58-20:44:29 Bangkok. Final target verification:
  20:47:19 Bangkok.

  **Stopped under the user's targeting-conflict condition. No firewall rule was
  created, changed or removed. The backup exposure gate remains closed.** This is
  an inspection/preservation result, not successful network containment.

  Current Windows listener ownership does not establish a Docker-owned PostgreSQL
  host endpoint, and the shared WSL forwarding path has not been scoped sufficiently
  to exclude unrelated workloads. The user authorized changes only with unambiguous
  targeting and rollback. A speculative global port block or WSL-wide change would
  violate that authorization. This does not establish that a safe rule is impossible;
  the required evidence to choose a complete restriction is not yet available.

  ## Initial risk and inspection

  [Step 2](SECURITY_RECOVERY_STEP_2.md) found wildcard Docker database/cache
  publication, active Public Wi-Fi, a broad Docker inbound Allow rule, incomplete
  firewall reads and a previously confirmed active historical password for a
  superuser-capable database role. Those findings establish material exposure
  uncertainty, not Internet reachability. Redis authentication remains untested.

  The ordinary tool process lacked an administrator token. A prepared read-only
  PowerShell script passed syntax validation, then ran through the normal Windows
  UAC `RunAs` flow and verified its elevated administrator token. No UAC bypass,
  execution-policy change, persistent privileged service or scheduled task was used.

  The elevated inspection completed without recorded errors:

  - ActiveStore Windows Firewall profiles and **378 enabled inbound rules**;
    associated port filters for every rule, **zero port-filter errors**. The 137
    potentially relevant TCP/Any-port candidates also had application, address,
    interface/type, service and security filters inspected.
  - Hyper-V creators/settings/profiles and **182 ActiveStore Hyper-V rules**.
  - HNS network/endpoint metadata, WinNAT static mappings and Windows portproxy.
  - Relevant IPv4/IPv6 listeners and executable ownership, active interfaces,
    connection profiles and previously identified native Windows service metadata.
  - Exact TokoAI containers/volumes. Other containers were inspected only for
    host-port reservations/project identity to exclude conflicts, without reading
    their environment variables, files or data.
  - Whitelisted Docker Desktop networking settings and `.wslconfig` presence.
    The settings file supplied none of the whitelisted fields; `.wslconfig` was
    absent. Neither proves the runtime networking mode.

  The earlier **AccessDenied gap is resolved for these reads**. This is not a
  complete third-party WFP, guest-socket, HNS/VFP forwarding, routing or packet-flow
  attestation. No external machine was probed.

  ## Targets and preservation

  Local Docker context `desktop-linux`, Compose project `tokoai`, exact IDs/service
  labels and existing `tokoai_default` attachment were reverified.

  | Container | Full immutable ID | Final state / restart policy |
  |---|---|---|
  | `tokoai_db` | `3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857` | Running / always, unchanged |
  | `tokoai_redis` | `fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95` | Running / always, unchanged |
  | `tokoai_backend` | `e3dbd5d7f858ed498609293776d461eb2a40dd930d200ee9b49411f226862b8b` | Exited / no |
  | `tokoai_worker` | `302cc1ecc1bd43fc942d8f6cef8fee17c0ff1bdefe3b9a7d91f22f299252be54` | Exited / no |
  | `tokoai_frontend` | `c54a059520113d69bdda781645ce2fd09b13c66315d2478122cc31f4e53a8871` | Exited / no |

  PostgreSQL remains `pgvector/pgvector:pg16`, configured database `tokoai`, role
  `postgres`; this task made no catalog/authentication connection. It is separate
  from native Windows PostgreSQL 17.

  `tokoai_postgres_data` remains mounted read-write at `/var/lib/postgresql/data`;
  `tokoai_redis_data` remains mounted read-write at `/data`. Volume names, creation
  metadata, drivers and destinations match the preflight. All five containers'
  captured identities, state, start times, images, policies, bindings, networks and
  mounts match. Neither data service restarted; no container/volume was created,
  deleted, detached or recreated.

  Host-port metadata for all 18 containers showed **only the two TokoAI data
  containers reserve host TCP 5432/6379**. No unrelated project received a mutation
  command. Native `postgresql-x64-17`, `pgagent-pg17` and `com.docker.service` retain
  their prior states, startup modes and process IDs.

  No SQL, Redis data command, authentication attempt, customer-record read,
  credential change or provider call occurred. Metadata preservation is not a
  byte-level database-integrity or business-effect attestation.

  ## Effective policy and listener conflict

  All Windows Firewall profiles report enabled, default inbound **Block**, with
  inbound/local rules permitted. Public Wi-Fi is active. This existing Docker rule
  is parsed and **Enforced**, without an override-block flag:

  ```text
  Existing rule ID (NOT changed):
  TCP Query User{724B885D-87A1-4387-961C-DCB25CFBB030}C:\program files\docker\docker\resources\com.docker.backend.exe

  Action: Allow
  Profile: Public
  Program: C:\program files\docker\docker\resources\com.docker.backend.exe
  Protocol: TCP
  Local/remote ports: Any / Any
  Local/remote addresses: Any / Any
  Interface/service: Any / Any
  Authentication/encryption: NotRequired / NotRequired
  OverrideBlockRules: false
  Edge traversal: DeferToUser
  Store: PersistentStore, present in ActiveStore
  ```

  An applicable explicit host block can outrank an ordinary allow; default Block
  does not cancel a matching allow. A loopback allow must not be assumed to
  override a matching explicit block. See [Microsoft's rule precedence
  guidance](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/rules).

  | Endpoint / ownership | Observation |
  |---|---|
  | Docker configured PostgreSQL binding | Empty/wildcard HostIp, host TCP 5432 |
  | Docker configured Redis binding | Empty/wildcard HostIp, host TCP 6379 |
  | Windows `0.0.0.0`:5432 | Native PostgreSQL PID 6416 |
  | Windows `::`:5432 | Native PostgreSQL PID 6416, in elevated and independent repeat reads |
  | Windows `::`:6379 | Docker backend PID 21824 |
  | Windows `::1`:6379 | WSL relay PID 23980 |
  | Application ports 3000/8000 | No relevant listener observed |

  Executable paths were verified as `C:\Program Files\PostgreSQL\17\bin\postgres.exe`,
  `C:\Program Files\Docker\Docker\resources\com.docker.backend.exe` and
  `C:\Program Files\WSL\wslrelay.exe` respectively.

  **Discrepancy:** Step 2's retained snapshot attributed `::`:5432 to Docker PID
  21824. Two current reads instead attribute it to native PID 6416. The cause is
  unresolved. Neither the earlier attribution nor Docker's configured mapping
  proves current PostgreSQL host traffic reaches TokoAI. This task moved no listener
  and restarted no service. Do not test credentials against host 5432 or block it
  globally. No claim is made that native PostgreSQL accepts the Docker credential.

  Docker documents published-port handling through its backend process, supporting
  program-scoped filtering for that path. Documentation does not replace local
  listener/alternate-path verification. See [Docker Desktop
  networking](https://docs.docker.com/desktop/features/networking/).

  ## WSL/HNS scope and address-family limitations

  - Ubuntu and docker-desktop are both already-running WSL 2 distributions.
  - HNS network `790E58B4-7939-4434-9358-89AE7DDBE87E`, named
    `WSL (Hyper-V firewall)`, is type **ICS**, subnet `172.19.96.0/20`.
  - HNS endpoint `6cc66b3c-8741-429e-b156-7cfa44c9c367`, address
    `172.19.107.150`, has a Firewall policy. It is not an individually verified
    TokoAI-container firewall identity.
  - WinNAT static-mapping enumeration and Windows portproxy returned no entries.
    This does not exclude ICS/guest forwarding or direct routing.
  - WSL creator `{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}` has Hyper-V firewall
    enabled, inbound default Block, loopback enabled and host-policy merging
    enabled. Per-profile defaults are Block with local rules permitted.
  - ActiveStore includes `MPSSVC_LOOPBACK_RULE_IN`,
    `MPSSVC_CONSTRAINED_INTERFACE_RULE_INBOUND_ALLOW` (LocalSubnet/loopback) and
    `MPSSVC_CONSTRAINED_INTERFACE_RULE_INBOUND_BLOCK`. Their distinct priorities
    and scopes must not be read as a blanket LAN block.

  Hyper-V policy uses VM-creator/port scope, distinct from host executable filters;
  a WSL-wide change can affect both distributions. See [Microsoft's Hyper-V
  firewall documentation](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/hyper-v-firewall).
  Guest socket/forwarding mapping and direct-path filtering remain unresolved.
  A Docker program rule alone is **not claimed to cover all WSL/HNS traffic**.
  IPv4-mapped IPv6 behavior and actual off-host IPv4/IPv6 blocking were not tested.

  ## Changes, verification and rollback

  | Check | Result |
  |---|---|
  | New/changed/removed rule IDs | **None** |
  | Changed profiles, ports, address families | **None**; current policies/bindings retained |
  | Broad Docker Allow rule | Unchanged |
  | Legacy apps | Stopped, restart=no |
  | Data services / volumes | Running/preserved; before/after target metadata matches |
  | Native services / unrelated projects | No mutation commands issued |
  | Local management | Docker metadata/control access works; no rule change removed access |
  | Host DB/Redis protocol access | Not tested; host 5432 destination is ambiguous. No verified Docker host-port backup connection claimed |
  | External blocking | **Not established**; no off-host probes |
  | Backup/restoration | **Not performed**; no archive/rehearsal resource created |

  **Rollback: none required.** No rule, binding, route, profile, network, container
  configuration or native service was changed. Do not remove a pre-existing rule
  or restart legacy apps as a supposed rollback. Only documentation and ignored
  local inspection evidence were written.

  For a future reviewed restriction, record unique rule IDs and exact executable,
  interface, local/remote address, TCP port, profile and family scopes before
  enabling it. Rollback must remove only those newly created exact IDs. No
  speculative firewall-change script is supplied here.

  ## Gate decision and next action

  **The backup exposure gate cannot safely reopen.** Application containment is
  intact; data-service network containment is incomplete. Credentials, schema and
  unknown account/provider/remote exposure are unchanged. External compromise is
  neither established nor ruled out.

  Resolve the Docker/native 5432 ownership discrepancy and map the guest/HNS path
  to the exact TokoAI endpoint before selecting a complete rule set. Preserve
  native services and both WSL distributions. If firewall-only scope cannot be
  established, present the conflict and a separately approved recovery option;
  do not implicitly recreate data containers or alter shared WSL policy.

  Existing Step 2 same-target backup/rehearsal approval remains conditional on
  verified protection and private-storage gates. It was not exercised here: Step
  2A expressly prohibits backup. Redundant backup approval is unnecessary for
  unchanged scope once the gate is cleared in a subsequent authorized task.
  No rotation, reset, migration, deployment, commit/push or Batch 7 work occurred.

  Sanitized evidence remains in ignored `.venv/security-step2a-*`: administrator
  inspection, forwarding/port-conflict inventory, target snapshots and preservation
  verification. No secrets, password hashes, tokens or customer records were
  exported. Earlier evidence is retained. Reports are uncommitted; branch/history
  and existing application changes are preserved.
