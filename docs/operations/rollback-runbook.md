# Rollback and forward-recovery preparation

No original database, merchant service or real deployment rollback is authorized. This reconciles [the protected recovery procedure](../development/batch6-legacy-recovery-procedure.md) and [pilot containment](../development/batch9-operations-runbook.md). Keep all ledgers, source/evidence and prior images/volumes.

## Choose the recovery boundary

- **Code/config rollback, same supported schema:** review the known-good image/source, current schema/API compatibility, active encryption keys, cookies/session policy and queued immutable turns. Pause automation/ingress under current authorization before stopping only owned services. Do not replay raw jobs, reset quota/checkpoints or treat stopped workers as erased actions. A source-only same-head synthetic probe is not proof of a real image rollback.
- **Forward recovery:** additive head0007 retains credentials/history and refuses destructive downgrade. Correct a forward defect using a reviewed versioned migration; never drop/stamp/recreate a merchant schema. Keep unknown identities quarantined.
- **Backup restore:** create a separate empty approved target, verify archive checksum/key recovery/roles/extensions/media, compare schema/rows/tenant constraints and keep automation paused. No automatic restored cutover. External sends/payment/stock effects require reconciliation against immutable evidence before any resumption. A database backup alone does not include private media, keyrings, all roles, WAL continuity or off-site policy.

## Synthetic rehearsal evidence

Use only the new Batch10 server/run guard and exact resource IDs. The release harness pauses its fictional merchants, captures ledger/stock fingerprints, invokes the existing exclusive pg_dump manifest and disposable restore with a new random database, and compares rows/catalog/constraints/vector. A private temporary loopback transport stays inside the owned runner, forwarding only to its already verified new PostgreSQL IP; it does not publish a host data port or relax restore guards.

Run current startup/readiness on the paused restored target, then probe the baseline source snapshot only after every application/migration source byte matches the recorded starting hashes. Preserve both source generations. Compare protected order/stock/turn/outbox fingerprints before/after the probes. No code/schema downgrade is issued; this tests the supported same-head boundary, not unknown old releases or production recovery.

## Stop and reconcile

If a send is ambiguous, retain review_required; do not resend on a fresh restored DB. If a generation checkpoint or tool outcome is uncertain, do not regenerate or mutate inventory. Receipt OCR, buyer claims, delivery and COD status do not prove bank settlement. Owner-authorized exact receipt review remains mandatory. A tenant leak or unauthorized payment/stock effect is a P1 stop.

The operator must record source/images/config/schema, last proven event/effect, unknown attempts, backup hash/key/media proof, observed RPO/RTO and named release/on-call approvals. These objectives/owners are not approved by this draft. Real Redis7→8 and original PostgreSQL compatibility require independent-copy recovery approval first; never run newer binaries on original volumes as a trial.

## Controlled shutdown

Gracefully close owned browser/relay/preview, fence new work, stop the exact owned worker and wait for its bounded drain. Normally stop only newly labeled containers after current ID/run/mount/network verification. Retain volumes, networks, logs, archives, schemas and failed attempts. Do not prune/delete/force-kill unrelated resources or change host firewall/WSL. If normal stop fails, preserve ownership evidence and report the condition; do not broaden the command.
