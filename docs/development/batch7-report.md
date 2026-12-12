# Batch 7 messaging implementation — 2026-11-19

**PARTIAL: 15 locally verified PASS / 2 BLOCKED / 0 FAIL / 0 NOT_TESTED.**

[Acceptance checklist](batch7-acceptance.json) · [Measured verification](batch7-verification.json) · [Provider contracts and approvals](../project-context/PROVIDER_READINESS.md).

Batch 6 remains **PAUSED, 13 PASS / 14 BLOCKED**. Its acceptance criteria and evidence were not rewritten. Batch 8 was not started. This report covers the current messaging request, distinct from the earlier dependency-focused Batch 7A/7B records.

The owner-managed branch remains `feature/batch-7-development`, commit baseline `a455ad320f92ce308dc96528205e36f16a7d6eea`. Code is uncommitted. No Git write, provider activation, original database migration, deployment or publication occurred.

## Implemented providers and boundaries

| Provider | Locally implemented | Remaining boundary |
| --- | --- | --- |
| Facebook Messenger | Raw HMAC/challenge, merchant/shared-app account routing, normalized text/private media, edits/deletion/handoff, explicit-ID delivery/read reconciliation, identity comparison and text Send API fixtures | Registered eligible Page/app, reviewed permissions, subscriptions, routing, HTTPS callback and real sandbox. Identity verification alone does not establish token scopes or eligibility. |
| Instagram | Instagram Login identity/host/scopes boundary, Meta signature/challenge, account routing, normalized text/private media/edits/deletion/read and text submission fixtures | Professional account, registered app/domain, approved access/routing/subscriptions and real sandbox. No delivery receipt or extended-window claim. |
| Telegram, optional | Bot identity check, separate webhook secret header, private chats, global update-ID deduplication, text/image/audio/edit parsing, fixed-host getFile and text/error fixtures | Owner sandbox bot/token and approved HTTPS registration. No group/business support, delivery/read receipts or deletion-notification promise. |
| TikTok | Existing HMAC/thin normalized durable input and restricted adapter preserved | Exact merchant product, eligibility and official authorization/wire/send/media/receipt/window contracts remain unverified. No endpoint invented. |

TikTok/Messenger/Instagram have existing product references. Telegram is explicitly optional. Official source links, permissions and limitations are recorded in PROVIDER_READINESS.md.

Runtime delivery remains `DisabledAdapter`. The documented client and tenant-bound fixture adapter submit only through explicit `httpx.MockTransport`. No flag enables live sends. Inbound defaults off and has no public activation endpoint. Identity validation never registers a webhook or subscribes an app. Outbound attachments and OAuth login/refresh automation are not implemented; owner-provisioned credentials and inbound private media are the explicit scope. Local disconnect does not claim remote revocation; the owner must revoke permissions/tokens in the provider console.

## Backend and frontend changes

- Reused PostgreSQL events, immutable input, channel-qualified turns, automation tickets, existing RAG/business tools and the fenced outbox. Redis/ARQ notify; lost jobs cannot erase input or authorize repeat effects. Old two-argument TikTok jobs retain their default channel.
- Added encrypted credentials with AES-256-GCM, separate key IDs and tenant/object/purpose AAD. Owner-only configuration, account verification, expected-version token replacement, expiry checks, local disconnect and secret-free audit/status responses. Key loss also fences queued AI before quota.
- Enforced one connection per provider per shop and globally exclusive confirmed provider-account bindings. Unverified rows cannot reserve another merchant's account; disconnect retains identity reservation/history. No legacy credential import, identity guessing or shop merge.
- Added bounded raw-body verification/parsing/timeouts and transactional account-to-tenant resolution, ignoring payload shop claims. New plaintext token writes through legacy shop/integration endpoints are rejected without echoing secrets; existing values are retained.
- Added ordered edit/deletion projections with original input retained, terminal deletion, AI pause and no business replay. Explicit message-ID receipts reconcile even before acceptance commits. Watermarks remain unmapped. Bounded recovery rotates unmatched receipts fairly.
- Preserved max-five proven-rejection retries, exponential/rate backoff, FIFO intent, current DB session/staff/shop authorization and conservative unknown-outcome review. Standard Meta 24-hour replies only. Checkout action identities now include channel, with qualified legacy compatibility; delivery never settles payments/COD.
- Added owner staff assignment, shared-shop monotonic unread cursor, explicit idempotent takeover state and current-session recheck. Existing generation/submission race protection remains. Paused input commits history without model/STT/quota work.
- Added tenant-bound private image/audio endpoints and encrypted source locators. Fixed Telegram file host/path; existing Meta allowlist/DNS-pinned fetch; sanitized JPEG/PNG/WebP ≤5 MiB and MIME/magic-checked audio ≤10 MiB. Unsupported/multiple media hands off before model quota. Browser uses authenticated blobs, abort/stale-session guards and URL revocation; sender deletion returns 410.
- Added channel configuration/status/error/disconnect UI, owner-only actions and one-time password fields cleared after failed/successful attempts. Inbox shows actual channels, receipt state, edits/deletion, private attachments, assignment and unread controls. Preserved fonts/tokens/session/reply command IDs. New shops may omit TikTok ID; saved identifiers never imply connectivity. No unrelated theme redesign.

## Database and dependency changes

Additive revision **20261119_0007**, after 0006, introduces `channel_connections`, `channel_audits`, `provider_receipts`, `message_attachments` and supporting tenant/provider FKs, confirmed-account uniqueness, chronology/version/receipt/assignment/read/edit fields: **22 model tables**. Existing rows/history remain unbound or unverified; TikTok page ID becomes nullable. Automatic destructive downgrade refuses loss of credentials/receipt history.

Fresh and incremental migrations/model alignment/history retention pass on isolated PG16 and PG17. Historical test fixtures now seed their frozen schema contracts explicitly. No original/application database was upgraded. Readiness expects the new source head; do not start this code against an old merchant schema without separate migration/backup/key/recovery approval.

The already locked `cryptography==50.0.1` is now a direct dependency. Offline uv0.13.4 lock/export/npm-SRI checks pass; all three hashed requirements exports are byte-unchanged. No dependencies/tools/images were installed or downloaded. No fresh zero-advisory claim is made.

## Verification

| Check | Result and scope |
| --- | --- |
| Linux backend integration | **225 PASS, 0 failures/errors/skips**, fresh PG16.16/vector0.8.7/Redis8.4.8; actual head0007/22-table empty bootstrap and tenant fixtures |
| Windows backend | **221 unique final cases PASS**, fresh native PG17.7/vector0.8.1/Python3.12.10, across final focused runs; overlaps Linux, do not add counts |
| Real worker crash | Telegram and existing TikTok ARQ children killed after durable generation checkpoint; recovery requires review, no generation replay; actual isolated Redis login concurrency also passes |
| Frontend | **30 unit/regression PASS**, **11 real Chromium flows PASS** with all API/provider traffic intercepted; desktop/mobile screenshots retained |
| Frontend gates | Typecheck, lint and production build PASS with retained Node24.22.3/npm11.19.1 |
| Source/dependencies | Scoped Ruff PASS; 174 Python files parse; native pip consistency PASS; 78 installed Linux distributions have zero dependency-integrity errors; offline locks/exports/npm-SRI PASS |
| Preservation | All137 prior containers' curated metadata unchanged across Docker validation; original five off/restart=no; 17 tracked Batch6 evidence hashes unchanged; Git ref/commit unchanged |

The Linux run mounted the **current source read-only** into a cached nonroot Alpine CI image: 146 application/migration/test Python files exactly match that snapshot. It did not rebuild or certify a new production image. Docker was unavailable initially and became reachable later; no action started Docker Desktop. Current packaging/paired CI proposal and hosted CI remain unverified. Linux frontend rebuild and real provider/model behavior were not checked. Existing 103 Linux deprecation warnings remain; an expanded lint check also found nine pre-existing findings in the old order-test file. No unrelated cleanup or suppression was applied.

Earlier failed attempts remain in private evidence. Corrected Windows oversized parameter IDs without changing payload limits, isolated migration path/fixtures, a safer review-required disconnect expectation, direct route calls after session fencing and an onboarding selector after TikTok became optional. Final acceptance uses successful current-source checks, not failed attempts or summed overlapping counts.

Private evidence: `.venv/tokoai-ci-qx7v0r3q/`, including native JUnit runs10/12/13/14, Docker results/pytest.xml, source/resource manifests, browser2.log/screenshots and shutdown/preservation proofs. Public verification lists hashes, exact image identities, byte measurements and limitations without credentials.

## Security, approvals and technical blockers

Locally verified: invalid signatures/secrets, raw/strict parsing, replay/content/buyer mismatch, confirmed-account uniqueness, forged tenant/JWT role, current staff/owner/session enforcement, suspension, credential encryption/redaction/expiry/key loss/rotation, private-media tenant rejection/deletion, order intent/inventory/payment protections, timeout/rate handling and generation/submission races. No independent security assessment or current image/advisory scan is implied.

**B7-07 outbound messaging and B7-16 provider sandbox verification remain BLOCKED.** Required next evidence: owner-selected registered Meta app, eligible Page/professional Instagram account, reviewed scopes/advanced access, approved HTTPS callback/redirect domains, subscriptions and conversation routing; optional owner sandbox bot; exact TikTok merchant product contract; securely provisioned sandbox credentials and separately approved live-adapter/ingress cutover. Do not paste secrets into reports/chat or flip a runtime flag.

OAuth login/refresh, remote revocation automation and outbound attachments are not shipped. Existing production image adoption, hosted CI, original encrypted recovery/migration, TLS/monitoring/off-site/PITR/load and release operations remain under the paused Batch6 gates. The new `batch7-ci-alpine-adoption.patch` has verified hunk contexts/Python syntax without Git; old Batch6 proposals are preserved and unapplied. Source-mounted Linux tests do not certify proposal adoption or production packaging.

## Original-data preservation and capacity

No original PostgreSQL/Redis volume was mounted/read, original SQL connection made, original service restarted, Docera resource changed, provider action enabled, Git history changed or cleanup/prune performed. The original native PG service remained Running/PID5748 at observations. The Docker comparison covers the phase after the daemon became reachable; earlier whole-host history is not asserted.

Created only three fresh labeled Docker containers, two new data volumes and one internal network; no host ports, builds or pulls. All three containers are normally stopped/restart=no; volumes/network/evidence retained. The separate new native PostgreSQL cluster is normally stopped with **500 synthetic schemas retained**. The two temporary loopback frontend processes were stopped after their fixture runs. No old test evidence or data resource was deleted.

Final independently matched C: free: **63,466,696,704 bytes = 59.11 GiB**. The runtime plan allowed6GiB growth above a30GiB reserve; after completion a further1GiB evidence allowance leaves **58.11GiB projected**. No Docker/VHDX cleanup or compaction occurred.

## Recommended Batch 8 handoff

Owner review the uncommitted diff and migration first. Use retained synthetic, channel-qualified conversations and product fixtures for later Khmer/RAG quality work; keep current tenant/context/provenance, deterministic payment/inventory, pause, immutable-turn and unknown-outcome guards. Provider sandbox/cutover and paused Batch6 release work remain separate prerequisites for a merchant pilot. **Batch8 was not started.**
