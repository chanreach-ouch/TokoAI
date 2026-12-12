# Controlled merchant pilot readiness

**Real merchant onboarding remains BLOCKED (B9-18).** Batch10 is preparation, not a pilot/launch approval. [Release blockers](../development/release-blockers.json) and [provider readiness](../project-context/PROVIDER_READINESS.md) remain authoritative.

## Approval record required before real data

Record merchant consent and permitted customer/channel/content use; named owner/staff accounts and current roles; provider app/account eligibility/permissions/subscriptions and verified callback routing; separately approved live model budget/language/native Khmer review; payment authority; approved support/privacy/data handling and incident/rollback plan. Use secret injection outside chat/reports. No synthetic account, saved merchant ID or fixture credential proves provider/bank approval.

Named release approver, support primary/backup, incident commander, privacy/data recovery owner and provider administrator must accept responsibilities and coverage. These are roles, not assigned people. External support contact and receivers are not configured. The in-app Merchant Help describes available controls and these limits; it does not create a ticket or privacy request.

## Measurable stop criteria to approve

Immediate stop: any tenant leak, unauthorized payment/inventory change, repeated business action, unexplained credential access or uncertain send/effect that cannot be reviewed safely. Pause the affected shop/conversation, preserve input/ledgers and escalate. Before a pilot, owners must approve numeric availability/latency/error/support backlog, spend, workload, RPO/RTO and recovery thresholds. None is invented here; local synthetic p95 is not a merchant SLA.

## Merchant setup review

One shop per owner; do not merge/delete historical shops. Verify signup/login/current session, shop details, staff authorization, reviewed catalog prices/stock/size-color counts, explicit USD authority, business policy/persona and AI pause/trust settings. Full multi-variant edits need reviewed API updates; a full UI editor is not implemented. Missing cost is unknown. KHR conversion, shipping promises and automated refunds must not be inferred.

Configure owner-provisioned encrypted channel credentials only after approval; identity verification is separate from subscriptions/connectivity/delivery. Keep inbound default-off and DisabledAdapter until the specific approved cutover. Validate sandbox signatures, retries, edits/media, receipt finality, sender windows and tenant routing first. TikTok's exact official merchant messaging product contract remains a separate gate.

Review inbox/takeover, saved/pending versus delivered, order command IDs, exact reservation/cancellation and owner bank/COD receipt attestations. QR/receipt image/status/dispatch never settles a payment automatically. Account suspension is authorized platform administration; channel disconnect and AI pause are separate controls. Revocation/disconnect must be checked against current DB state, not JWT role claims.

## Support and privacy

Use short issue metadata: logical shop, order/request reference, time and failed action; no tokens/customer messages/payment images. Staff ask the owner about restricted settings. Owners follow accepted support contact and escalation paths once provisioned. Export/deletion/customer privacy requests require identity/authority/tenant review under [privacy procedures](privacy-and-retention.md). There is no self-service account deletion or general export service to advertise.

Run a separately approved fictional rehearsal before onboarding; inspect actual backend/browser evidence and unresolved limits. Approve each real merchant and channel explicitly. Record stop/recovery/retention decisions. Do not begin another batch or activate real merchants automatically.
