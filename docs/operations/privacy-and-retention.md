# Privacy and retention preparation

**Draft policy, not an approved schedule or legal certification.** No deletion, real merchant export or compliance certification occurred. This reconciles existing tenant/session/media/ledger controls and [pilot retention](../development/batch9-operations-runbook.md). Policy approval, operating owners, jurisdictions and actual external processor terms remain release blockers.

| Data | Implemented control | Policy/operations still required |
|---|---|---|
| Merchant/customer records, orders/conversations | Authorized shop/owner-scoped services, current DB roles/session/suspension and composite tenant constraints | Approved purpose/consent, access review, export/deletion request authority and schedule |
| Customer input/turn/outbox/attempt ledgers | Immutable original input, replay/idempotency evidence, conservative unknown-effect review | Lawful retention/holds, redaction/deletion strategy preserving financial/replay safety |
| Attachments/product media | Authenticated tenant access, sanitized bounded media, private storage/no URL JWTs; deleted-message access blocked | Storage/backup lifecycle, authenticated export, erase/hold rules and verified cleanup design |
| Credentials/session material | Versioned AES-GCM with tenant/object/purpose AAD, independent secrets, HttpOnly Strict sessions/CSRF/revocation | Approved key custody/backup/recovery/rotation, provider-console revocation and historical exposure remediation |
| Application/operational/audit evidence | Bounded redacted logs; protected metrics without customer labels; private append-only support metadata | Approved access, retention and incident disclosure ownership; audit records must not be silently purged |
| Backups/WAL/off-site copies | Synthetic logical archive checksum/disposable restore tooling | Actual encryption, independent key recovery, off-site retention/immutability/PITR and deletion/expiry limits |

## Manual privacy request workflow (proposed)

1. Accept through an approved support channel; none is provisioned by this draft. Record minimal request metadata privately, not customer content or credentials in general tickets. Verify requester identity, merchant authority and exact tenant/customer/channel binding; staff authority is distinct from owner authority.
2. Classify access/export/correction/erasure/revocation and applicable financial/replay/audit/legal holds with the authorized privacy reviewer. Do not promise a statutory deadline or complete deletion without an approved policy. A merchant CSV report is not a complete personal-data export.
3. For export, review the exact bounded field set, related attachments/history, tenant predicates, secret exclusion, protected destination and recipient authorization. No generic self-service export tool was added; do not run unscoped SQL or expose another tenant. Keep approval/access evidence without copying unnecessary data.
4. For deletion, review FK/financial/audit/durable replay dependencies and provider/backup copies; prepare a versioned, authorized, testable plan. No automatic physical deletion or account-erasure endpoint exists. User access revocation, soft disconnect, message tombstone and AI pause are separate from data erasure.
5. Backups may retain records until approved expiry/hold resolution. Track approved deletion requests for controlled re-application before any future restored cutover, without replaying business actions. Document provider/processor limitations and recipient disclosures. Never delete historical snapshots or mutate original evidence to claim completion.
6. Confirm actual scoped actions and residual retention to the verified requester through the approved channel only. Keep approval/verification metadata. This session sends no notification and performs no real request.

Prior Batch6–9 evidence and all synthetic resources remain retained. Later cleanup requires an explicit exact inventory, current ownership, retention approval and recovery consequences. Original TokoAI/Docera are never synthetic cleanup targets. Proposed responsibilities and schedules must be approved before a real pilot; documentation alone does not establish privacy readiness.
