# Release readiness — Batch 10, 2026-11-21

**NO-GO for production or real merchants.** This is a reviewable preparation package. It grants no deployment, provider/model activation, original-data recovery, rotation or Git publication authority. [Blocker register](release-blockers.json) preserves exact Batch6–9 gate IDs/status/evidence; [manifest](release-manifest.json) records local source hashes, not image/signature/hosted attestation.

The starting records remain authoritative: Batch6 PAUSED13PASS/14BLOCKED; Batch7 PARTIAL15PASS/2BLOCKED; Batch8 PARTIAL16PASS/1BLOCKED; Batch9 PARTIAL17PASS/1BLOCKED. Eighteen inherited blocked gates and three additional release requirements remain open. No local synthetic result resolves them.

## Mechanical decision

`python -m scripts.release.check` validates register completeness and source/proposal/runbook hashes, then prints NO-GO. Exit0 means **preparation integrity**, not approval. `python -m scripts.release.check --require-go` returns nonzero while any mandatory gate or artifact/approval attestation is missing. Missing/edited records or source drift also fail closed. The checked-in manifest is deliberately DRAFT-NO-GO; this version cannot automatically promote it to a reviewed release. Hashes detect drift, not author identity or malicious alteration of both files.

Generate a new register/manifest only after reviewing actual changes; generator outputs use exclusive creation. Do not erase historical acceptance files. Owner publication creates a new source revision and requires a newly reviewed manifest; this workspace's uncommitted source is not a hosted release artifact. Test fixtures and local PASS flags cannot replace observed external evidence.

## Candidate and startup controls

Canonical `docker-compose.yml` and production Dockerfiles remain unadopted; its old references are not current production candidates. Earlier PostgreSQL/Redis/Alpine/paired-CI proposals remain unapplied. `ops/release/compose.proposed.yml` is a separate **application-only** source proposal requiring explicit digests, new media path, private secrets and reviewed CA mounts. It has no build/pull/migration, database data volume or automatic restart. It is not a complete deployed topology. Provisioning TLS databases/Redis, ingress, DNS, outbound policy, backups and telemetry remains separate blocked work.

API and worker use the same fail-closed production/staging validator: exact HTTPS browser origin/Secure cookies, explicit non-wildcard API hosts and trusted proxy IPs, independent JWT/operations/AES-GCM keys, authenticated named Redis ACL with rediss/certificate/hostname checking, PostgreSQL verify-full context, absolute private media, mandatory worker readiness and no debug/test controls. Production ignores workstation `.env`; private secret injection is explicit. See `ops/production.env.example` and read-only `python -m app.ops.validate_config`. Validation PASS is not observed TLS connectivity, ACL command sufficiency, key recovery, entropy certification or provider approval.

Do not trust arbitrary forwarding headers. Uvicorn must receive only the reviewed exact proxy addresses in FORWARDED_ALLOW_IPS; the ingress must replace client claims. Actual Docker ingress source IP/topology and rate limiting need target verification. API documentation is disabled in staging/production. Existing HttpOnly Strict cookies, exact-Origin/session CSRF, current DB roles/session revocation, private media and Redis auth limits remain authoritative. API responses add frame/CSP/permissions restrictions; TLS/HSTS/certificate renewal remain edge responsibilities.

## Evidence required for GO

The owner/reviewers must independently verify all inherited gate completions; current source-bound immutable image artifacts and fresh unsuppressed scan inventories; hosted CI for the approved source; deployment-specific license/compatibility/permissions; protected original backup and credential/history remediation; actual TLS/metrics/receivers/on-call; encrypted off-site/key recovery and WAL/PITR; agreed SLO/RPO/RTO and measured bounded load/recovery; approved provider sandbox/model/native Khmer evidence; and merchant consent/support/privacy/stop criteria. A signed/accepted release approval must name target, source, image digests, config, migration and rollback plan. No document or CI preparation exit grants that approval.

Use the reconciled [deployment](../operations/deployment-runbook.md), [rollback](../operations/rollback-runbook.md), [incident](../operations/incident-response.md), [pilot](../operations/merchant-pilot-readiness.md) and [privacy](../operations/privacy-and-retention.md) runbooks. Named operational owners and policy approvals remain BLOCKED. Batch10's report distinguishes actual local rehearsal from proposed images/hosted/external systems.
