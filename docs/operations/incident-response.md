# Incident response preparation

Draft operational procedure; **no named on-call or external receiver has accepted responsibility**. No live alert delivery is claimed. Reconcile [existing operations/alerts](../project-context/OPERATIONS_RUNBOOK.md) and [pilot support](../development/batch9-operations-runbook.md). Do not send email/chat/provider messages from this runbook without authorization.

| Severity | Trigger | Immediate containment | Required review |
|---|---|---|---|
| P1 | Tenant leak, unauthorized payment/stock, credential exposure or repeated/uncertain business effect | Pause affected automation/ingress using authorized controls; preserve ledgers/evidence; stop only approved owned runtime if necessary | Security/data/release owners; identity/scope/effect reconciliation before resume |
| P2 | Worker/dependency outage, sustained failures, blocked takeover, unsafe recovery or missing telemetry | Fail closed; preserve PostgreSQL input and unknown outbox outcomes; bounded approved recovery | On-call/support and release owner, measured recovery/stop criteria |
| P3 | Noncritical usability or guidance defect | Record a metadata-only issue and reproducible synthetic input | Product/support triage |

Before a real pilot, name primary/backup people, contact/acknowledgement paths, coverage hours, escalation timeout, authority to pause/resume and communications approval. No response-time guarantee is invented. Accept owners for release, security, data recovery/privacy, merchant support and provider account administration. Record actual receiver test and resolution acknowledgements; a fixture alert parser is insufficient.

## Evidence and observability

Use request ID, exact affected authorization scope, time, artifact/config/schema hashes and immutable turn/outbox/attempt IDs in private evidence. Reports/logs must omit customer content, DSNs, tokens, cookies, provider keys, payment images and raw job args. API structured logs contain bounded event/type/status/route metadata. Metrics use an independent credential and aggregate values without customer labels. Health/metrics stay private; dependency failure must return not-ready/503. Alert definitions require real private collectors, receiver and current per-worker coverage before release.

Do not infer delivery from saved/accepted, payment from delivery/status, or durability from Redis markers. PostgreSQL owns inputs and completion. Redis outages must deny login and preserve valid durable webhook input; restore only the exact owned service after approval. Unknown generation/submission is review-only. Do not clear queues/ledgers or recreate markers to force completion.

## Specific playbooks

**Payment/inventory:** pause automation; identify exact shop/buyer/order/currency/amount/reference/reservation. Preserve owner-attestation authority and unique evidence. Never settle from OCR or staff/buyer claims, retry an unknown mutation or automatically restock an uncertain parcel. Refund handling remains manual review, not a new refund engine.

**Worker:** inspect current schema/key/config/Redis/heartbeat, active run/lease/checkpoint and unknown effects. Drain only the owned worker; never replay old raw jobs. Recover from PostgreSQL through the existing service. Normal Redis AOF restart and child crash tests do not establish power-loss/PITR.

**Tenant isolation:** stop further unauthorized access, revoke affected sessions through authorized administration, preserve scoped records and access evidence, investigate exact caller/role/shop binding. Do not export unrelated tenants to investigate. Resumption requires independent regression and authorized approval.

**Credentials/privacy:** preserve evidence privately, assess exact accounts and data, obtain environment/provider-specific rotation and disclosure approval. Source removal is not rotation or all-ref/remote remediation. No original key reset or automatic notification is authorized. Legal/privacy reviewers decide required communications and timing; this is not legal compliance certification.

After recovery, record observed timeline, impact limits, uncertain effects, tested remediation, approvals, evidence hashes and follow-up owners. Keep incident and original audit records; retention/deletion follows the separately approved policy.
