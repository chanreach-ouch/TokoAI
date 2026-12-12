# SIMULATED pilot operations and support

This runbook covers Batch9's private synthetic tenants only. Real merchants, live Gemini/providers/payments, original data, credentials, deployments and Batch10 execution require separate authorization. Batch6–8 blockers remain unchanged.

## Provision and identify

Follow [the harness README](../../scripts/pilot/README.md). Create a fresh private directory and fresh labeled PG/Redis resources; never reuse a retained data volume or an existing queue. Assert at least30GiB projected C: reserve, including Docker/WSL growth. The final source head is0007/22 model tables; the separate ownership guard is a test-only table. Migration/bootstrap must refuse a nonempty server. Record the new run UUID, exact container/volume/network IDs, image IDs, source/dataset hashes and port/PID ownership before any work.

Five primary profiles are Lotus Loom, Mekong Mobile, Jasmine Skin, Palm Pantry and Riverwalk Fashion. All names are labeled SIMULATED and emails use `.invalid`. Normal app APIs create owners/staff/shops/catalogs/settings. A fixture enables inbound only for the exact new channel rows; it does not register a webhook or authorize a provider. Runtime sending remains DisabledAdapter. Catalog authority is USD; KHR questions clarify, not convert.

## Health and failure triage

Read `results/pilot/summary.json`, `scenario-results.json`, `quality-results.json`, regression JUnit and real browser logs. `scripts.pilot.support health` summarizes these artifacts; it is not continuous monitoring. `/health/live`, `/health/ready` and independently authenticated `/internal/metrics` exist, but synthetic receiver/TLS/retention/provisioning is not production operations. Do not expose metrics credentials or customer labels.

Classify failures as application, test fixture/contract, transport/environment, unsupported feature or approval boundary. Keep the failing input, source/dataset hash, actual status and scope. Never change expected results to erase an application defect. An internal retrieval candidate is not a visible product claim during clarification: retain both values and independently check the rendered answer. Label SDK outputs mocked; do not claim live linguistic quality, availability, provider delivery or cost from them.

P1: any tenant leak, unauthorized inventory/payment effect, replayed business mutation or uncertain effect. Immediately stop simulated automation for the affected tenant/conversation using current owner controls, preserve ledgers and source evidence, and require explicit review. Do not retry the effect, erase an event or mark a payment confirmed. No real customer messaging or support notification is authorized.

P2: grounded match/variant failure, misleading price/cost/currency, operational false success, broken workflow or inaccessible UI. Create a metadata-only local issue and link its reproducer. Fix the existing implementation, run focused regression and record a local resolution. P3: document a lower-impact usability finding without unrelated redesign. These local classifications do not close release gates.

## Local merchant issue ledger

```text
python -B -m scripts.pilot.support --state <private state.json> issue --merchant lotus --severity P2 --area catalog --summary "Review the exact variant selection"
python -B -m scripts.pilot.support --state <private state.json> resolve --id <issued ID> --evidence <retained private result>
```

Use logical merchant IDs and short metadata, not messages, phone numbers, credentials or URLs. Original issue files remain immutable; resolutions append evidence hashes and `release_approval=false`. Readiness is determined by the acceptance checklist, not an issue's local status. Seven local findings were exercised/resolved with this tool; no message was sent.

## Interruption, recovery and rollback rehearsal

Verify labels, exact IDs and mount roots before signaling any owned process/container. Normal stop signals are API/runner/Redis SIGTERM and PostgreSQL SIGINT; wait for exit without automatic force. A crash test may kill only its explicitly created ARQ child. Never restart a container merely because its name looks synthetic; ownership must match the active new run. Do not operate on original TokoAI or Docera resources.

During Redis loss, login must fail closed. Valid signed/secret webhooks still commit bounded PostgreSQL input; a lost notification cannot lose input. After normal restart, verify the owned raw transaction and pending ARQ job, run only the owned bounded queue and check exactly one immutable completion/outbox effect. Distinguish this from power-loss recovery, which remains unverified by this drill. Do not flush a DB, queue, marker or ledger.

After generation/submission interruption, retain `review_required`, pause and reconcile before any action. Saved/pending is not submitted; provider acceptance is not delivery; delivery is not payment. Ambiguous sends cannot be blindly retried. Owner-attested bank/COD receipts are not bank verification. Dispatch, cancellation and stock release use existing guarded/idempotent services. There is no automatic refund workflow to rehearse; refund requests hand off.

Rollback rehearsal is **containment and review**, not destructive downgrade: stop only the owned runtime, retain source manifests/data/logs, identify the last proven action and unknown effects, compare source/fixture hashes and plan any subsequent fresh synthetic rehearsal separately. No Git reset/stash, original migration, ledger purge, schema recreation, automatic restored cutover, merchant DB restore or destructive downgrade is authorized here. Original recovery/backup/rotation approvals remain Batch6 work.

## Retention and deletion

Retain all25 protected prior evidence files, all new run directories, failed attempts, schemas, volumes, networks, media, source manifests, browser profiles and logs. Private environment/JWT/key/state files stay under the private ACL and must not be published. Public reports contain only sanitized synthetic evidence. Do not globally prune Docker or delete old test evidence.

No deletion occurred in Batch9. A future deletion request needs an explicit exact inventory, current ownership verification, approved retention/evidence policy and reviewed backup/recovery consequences. Never include original TokoAI PostgreSQL/Redis or Docera in a synthetic cleanup. Any later real customer pilot also needs an approved consent, retention/deletion, access and incident policy; this synthetic run does not establish one.

## Batch10 preparation boundary

Review the uncommitted implementation and exact acceptance scopes. Obtain separate native Khmer/held-out and approved-budget live Gemini evaluation; provider sandbox/permissions/TikTok contract evidence; supported dependency/image/hosted-CI/adoption verification; original encrypted recovery/credential approvals; and actual TLS/monitoring/receiver/off-site/PITR/load/rollback operations. Define pilot consent, support ownership and incident/retention procedures. Batch10 is preparation, not public launch; it was not started by this runbook.
