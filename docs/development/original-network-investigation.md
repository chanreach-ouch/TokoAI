# Original Docker network investigation — 2026-12-01

F1 is metadata-only investigation. **B6-14 and B10-17 remain BLOCKED.** No repair, service start/stop, DB connection, original volume/media read, cleanup or network change was performed.

## Findings

| Question | Independently observed result |
|---|---|
| Does `tokoai_default` exist? | **Yes.** ID `1d443d45adb642f8491f57b98e7fdc0161029c9dddae0e38d93ede3a846da0c5`, created2026-09-29T13:18:15.160266597Z; driver bridge, Internal=false. |
| Did that named identity change from Batch10 start? | **No observed change.** The Batch10 before-inventory records this same ID for all five originals. |
| What about missing `87d4…`? | ID `87d4b6f6b5691e15b758250968fc086ee27782d5e4d0ac5aef636466b9f62a2a` is still absent. It is **not** the backend's recorded `tokoai_default` NetworkID. Historical network-ID-only inventory does not establish its name/role. Treat its prior ownership/replacement/cause as UNKNOWN. |
| Is backend detached? | **Yes.** Container `e3dbd5d7f858ed498609293776d461eb2a40dd930d200ee9b49411f226862b8b` has empty NetworkSettings.Networks; HostConfig.NetworkMode remains `tokoai_default`. |
| Is backend running? | **No now.** All five originals are exited, restart=no. Backend FinishedAt2026-11-28T05:56:46.756089893Z, ExitCode255. Batch10's final observation was running. This external runtime change is recorded, not repaired or attributed. |
| Are the other originals attached? | Frontend/worker/Redis/PostgreSQL still list the same named network ID, with empty live endpoint/IP fields while stopped. This does not prove working connectivity. |
| Did another network replace it? | No evidence of a replacement of the named network. The current default `bridge` has ID `d1154c54b8e3c9d19825ac8151b190a20e96e4571c43ed977deb448615320ad6`, Created2026-11-30T17:04:38.044332056Z, and was not in the Batch10 starting ID set. This is a possible replacement candidate for an unidentified prior network, not proof that87d4? was the old bridge. Named original1d443d? still exists. Exact inventories are retained. |
| Is lifecycle activity a possible explanation? | Possible hypothesis only. Owner Docker startup is documented historically; Desktop logs contain lifecycle terms, and current WSL listing reports stopped distributions despite successful Docker metadata responses. This inconsistency and ExitCode255 do not prove the detach/removal mechanism. |
| Reliable attribution? | **UNKNOWN.** No successful disconnect/delete record with an accountable operator was established. |

The earlier report grouped two separate facts: a missing prior ID and an empty backend attachment. F1 corrects that interpretation in this new document, preserving every historical report byte. A missing87d4… ID is not evidence that named1d443d… was deleted/recreated.

## Evidence and limits

Local evidence is under `.venv/phase-f1-20261201-evidence/`: `initial.json`, `containers-before.json`, `networks-before.json`, `inventory-before.json`, `investigation.json`, `desktop-log-metadata.json`, `network-log-facts.json`, `host-status.json`, `events.json` and `source-verification.json`. [Sanitized evidence index](phase-f1-evidence.json) records hashes. Batch10 private `docker-before.json` provides the actual original attachment IDs, independently compared to current metadata.

Docker metadata reports Engine29.9.3/Desktop4.99.0/WSL kernel6.6.87.2. These are observed version strings, not current support/security certification. No application/container logs, original SQL, Redis queues, environment variables, credentials or customer/media content were accessed. Desktop host/VM logs were scanned with bounded32MiB plus24MiB budgets; only target IDs, timestamps, operation paths and fixed lifecycle/error tokens were retained. Token matches alone do not establish successful operations. No broad diagnostic bundle was generated or uploaded.

Events queries forNov21–current andNov21–23 timed out at40s and10s; no usable network event was returned. They were not retried indefinitely. Docker documents that only the last256 events can be returned, so even a completed empty query would not establish historical absence. [Docker events reference](https://docs.docker.com/reference/cli/docker/system/events/). Desktop WSL daemon logs normally use a multiplexed VM `init.log`; those available rotated files were included in the bounded inspection. [Daemon log locations](https://docs.docker.com/engine/daemon/logs/). Log rotation/retention and lack of actor attribution limit causal claims.

## Operational risk

The old backend cannot be assumed to reach PG/Redis after a start. HostConfig's remembered name is not an attachment. Original port bindings retain blank HostIp for backend8000/frontend3000/PG5432/Redis6379: they are configuration exposure risks if services start. No service is currently running in the observed Docker inventory; external reachability/firewall effectiveness was not actively probed. Old credentials, schema, tenant history and uncertain external effects remain protected/unverified. A blind Compose up, restart or connect could expose old endpoints or resume stale work.

## Safest recovery procedure — proposal only

1. Preserve originals offline and all evidence. Prefer a new isolated target for future release work; recovering old runtime is not a prerequisite for safe source planning.
2. Complete B6-13 protected encrypted backup/key/roles/media and independent-copy restore under separate exact source-access approval. Confirm old schema/config/keys and external-effect reconciliation before application recovery.
3. Owner chooses whether originals stay offline or need recovery. Specify exact backend ID and existing network1d443d…, desired aliases/IPAM, expected data endpoints, isolation/ports and rollback. Never create a duplicate `tokoai_default` or substitute87d4… by guess.
4. If reconnection/start is actually required, obtain explicit permission for those exact original-resource mutations, maintenance window, credentials/session handling and target containment. A separate approved operator rechecks IDs and then applies only that plan. Do not supply a generic reconnect/start command for automatic execution from this report.
5. Verify intended-only connectivity/denied reachability and unchanged original storage, keep automation/providers paused, and independently review both original preservation and the actual B6-14 containment criterion. Do not equate a repaired attachment with release acceptance.

No such recovery is authorized by F1. The single safest next action is independent review of these identity findings and the protected recovery plan, while preserving the originals offline.
