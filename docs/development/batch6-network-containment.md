# Batch 6 containment procedure — unapplied, 2026-11-16

This procedure requires approval for the exact environment and action. It does not authorize a firewall edit, container replacement, restart or original-data access. Today's metadata snapshot finds **all five original containers stopped/restart=no**. This supersedes November 13's running PG/Redis observation; who stopped them and when is unverified. Retain their volumes and stopped state.

Native PostgreSQL owns IPv4/IPv6 wildcard5432 (PID7112 at inspection). No6379 listener was returned. Docker backend/WSL relay own8000 while original TokoAI backend is stopped; do not attribute that listener to TokoAI. Broad enabled Public Docker TCP/UDP inbound Allow rules remain; profiles are enabled. WSL inspection initially failed and must be rechecked. These are local observations, **not proof of LAN/internet exposure or containment**. No external probe occurred.

## Read-only preflight

Run in a controlled operator window and save output privately. Recheck current immutable IDs, images, mounts, consumers, listeners, rules, forwarding and application ownership. Never output Config.Env, full command arguments, logs or records.

```powershell
docker --context desktop-linux inspect --format '{{.Id}} {{.Image}} running={{.State.Running}} restart={{.HostConfig.RestartPolicy.Name}}' 3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857 fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95
docker --context desktop-linux ps --filter volume=tokoai_postgres_data --format '{{.ID}} {{.Names}} {{.Status}}'
docker --context desktop-linux ps --filter volume=tokoai_redis_data --format '{{.ID}} {{.Names}} {{.Status}}'
Get-NetTCPConnection -State Listen | Where-Object { $_.LocalPort -in @(5432,6379,3000,8000) } | Select-Object LocalAddress,LocalPort,OwningProcess
Get-NetFirewallProfile -PolicyStore ActiveStore | Select-Object Name,Enabled,DefaultInboundAction
netsh interface portproxy show all
wsl --list --verbose
```

Resolve each listener PID to its executable/service and Docker mapping, including native PostgreSQL and unrelated Docera. Inspect the two exact Docker Allow rule IDs recorded in private network evidence with their application, port, address and interface filters; do not disable all Docker rules. No active consumer is expected for either original volume. A changed ID, running original, unknown consumer, competing operator or attribution gap aborts dependent actions.

## Targeted containment if a future preflight finds originals running

Current task forbids changing originals. Only a later approval for exact-ID consumer/persistence checks and graceful shutdown can use the following commands. The [protected recovery procedure](batch6-legacy-recovery-procedure.md) specifies consistency and encryption gates. Do not authenticate to original services as routine validation.

```powershell
docker --context desktop-linux stop --signal SIGTERM --timeout -1 fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95
docker --context desktop-linux stop --signal SIGINT --timeout -1 3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857
```

Observe with independent bounded metadata checks for up to300 seconds; timeout means stop and escalate, never SIGKILL. Verify clean exit/no OOM, restart=no, zero active original-volume consumers and endpoint changes. Leave native5432 and unrelated8000 consumers alone. Existing wildcard port declarations persist in stopped container metadata and are a restart hazard; do not replace containers or detach/delete their volumes to remove those declarations.

New deployment uses an approved separate Linux host/project with **no PG/Redis host ports**, private metrics and loopback application listeners. If a local administration port is required, approve a distinct nonconflicting loopback-only address/port, including IPv6, after listener inspection. Never use default Compose project `tokoai` on this workstation: it can select original volume names.

There is no safely justified live firewall mutation at present: current5432 belongs to another service and Docker/WSL forwarding coverage is incomplete. A later firewall change requires exact executable/interface/address/family proof, exported targeted policy, a uniquely named scoped rule, explicit Block/Allow interaction review and an independently approved external test. Broad `block5432`, `block8000`, Docker-rule disabling, portproxy reset and WSL/Docker restarts are excluded.

Rollback removes only a newly approved rule by its exact generated name or stops the newly approved replacement's exact IDs. Restore only reviewed prior policy if it remains safe; never restart exposed originals automatically. Preserve all original and unrelated resources. Network acceptance remains blocked until real effective-policy/connectivity verification succeeds.
