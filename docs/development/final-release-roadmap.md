# Accelerated final release roadmap — 2026-12-01

**NO-GO. F1 only is authorized/completed; F2 does not start automatically.** This extends the existing [readiness framework](release-readiness.md) and [deployment](../operations/deployment-runbook.md), [rollback](../operations/rollback-runbook.md), [incident](../operations/incident-response.md), [pilot](../operations/merchant-pilot-readiness.md) and [privacy](../operations/privacy-and-retention.md) runbooks. It does not replace them. [21-requirement assessment](final-blocker-assessment.json) preserves exact original criteria. [Machine-readable tasks](autonomous-task-queue.json) are proposed planning data, not an active executor.

## Minimum safe commercial MVP

Use the existing Next/FastAPI/native GenAI/async PostgreSQL+pgvector/Redis+ARQ architecture. A single approved small deployment target with one application worker is a sufficient starting topology if measured capacity and recovery meet accepted objectives; no new microservices, Kubernetes, orchestration framework, second business pipeline or distributed telemetry platform is needed. Hosting vendor/region/budget/access are owner decisions; Docker Desktop on this shared development workstation has not been accepted as commercial hosting.

| Area | Mandatory for controlled real pilot and commercial launch | Optional future work / limits |
|---|---|---|
| Hosting and data | Exact-source scanned frontend/API/worker artifacts; private persisted PG+pgvector and named-ACL Redis with AOF; verified TLS; bounded memory/storage; tested graceful drain/recovery | Multi-node HA/autoscaling/replicas optional only if approved SLO/RPO/RTO can be met without them. Durability/PITR is not optional under current gates. |
| Ingress/session/tenancy | Same-origin HTTPS/DNS/renewal; exact proxies/hosts; Secure HttpOnly cookies/CSRF/revocation/current DB authorization; one shop per owner and explicit tenant predicates | No UI/theme redesign or replacement auth framework. |
| Private media and secrets | Private writable media with authorization and backup lifecycle; independent signing/metrics/keyring/provider/model credentials, custody/recovery and actual exposure remediation | Object storage/CDN optional if private persistent media capacity/backups meet objectives. No public upload URLs/JWTs. |
| Recovery/operations | Protected original recovery obligations, target containment, encrypted off-site/independent keys/WAL/PITR/timed restore; actual metrics/receiver/on-call; SLO/RPO/RTO and rollback evidence | Managed or small self-hosted services are choices, not gate waivers; minimal private collectors suffice if coverage/receivers are proven. |
| Messaging | Approved eligible contracts/accounts, HTTPS callbacks/routing/subscriptions, reviewed live adapter and separately approved actual sandbox receipt/failure evidence | Current text pipeline is fixture-only. OAuth auto-refresh/full outbound attachments are not shipped; manual token custody/expiry/revocation must be verified if chosen. Telegram is optional. |
| Channel scope | Messenger and Instagram both remain in F3 verification plan; exact TikTok product/capability assessment is unresolved | A launch limited to one proven channel or excluding TikTok requires an explicit owner-approved scope decision against B7-07/16, plus reviewer evidence that deferred paths are disabled. F1 does not grant it. |
| AI and Khmer | Approved isolated live Gemini/held-out Khmer and Romanized Khmer/native reviewer, measured latency/usage/cost; deterministic grounded business tools, takeover and unknown-outcome fences | Curated regression perfect scores are not live fluency. No RAG framework migration or new autonomous planner. |
| Orders/payments | Existing exact inventory/reservation/idempotency checks, owner-confirmed authorized bank/COD evidence; unknown sends/generation/parcel outcomes remain review-only | No automatic bank acceptance, screenshots-as-settlement, courier integration, FX/KHR conversion, refunds or fabricated cost defaults. Merchant must accept documented USD/manual workflow. |
| Merchants/privacy/support | Explicit per-merchant/channel consent and onboarding; named support/security/privacy ownership, request verification/manual handling, approved retention/holds/backup limits and stop criteria | General self-service export/account erasure is absent. Manual handling may be accepted only through an approved exact process; if insufficient, scope engineering separately. No legal certification. |
| Release | All 21 mandatory requirements independently satisfied, immutable current artifacts/hosted evidence and explicit named release approval | No missing gate is silently deferred, including PITR, original recovery/history obligations or native-language/pilot evidence. |

Pilot scope can be narrower in merchant count/volume/channel/time only after approval; it still requires all stated mandatory operational/security/provider/model/privacy prerequisites. Commercial launch additionally requires observed pilot acceptance and final independent security/release decision. Existing mandatory gates can be deferred only through an explicit owner-approved scope change reviewed against their original criteria; none is proposed as already approved here.

## Critical path and independent lanes

Start owner decisions/Redis license/target/keys/owners and provider app eligibility/TikTok contract review together. Then protected original recovery → actual credential invalidation → owner-only publication review → intended hosted CI. In parallel, privacy/retention approval and isolated held-out/native Gemini evaluation can progress after their own authorizations. Provider contract confirmation → restricted adapter source work → final source-bound canonical artifacts → approved HTTPS target → actual provider sandbox. Hosted CI, off-site/PITR, receiver/on-call and bounded capacity/rollback all converge before a real pilot. Pilot consent/observation → independent review → explicit release.

Final artifacts/hosted hashes must include late adapter/evidence-gate changes. Prepare recipes/scan plans early, but finalize once the release source settles; rerun only checks affected by new changes/fresh advisories. Provider wait never justifies weakening the default-disabled runtime. Unknown TikTok eligibility can remain a launch blocker; no app review timeline is promised.

Parallel planning means independent work streams, not permission to start subagents or production activity. Only one resource-heavy local build should allocate at a time under the aggregate forecast: current C:≈43GiB provides≈13GiB above reserve, not unlimited build space. Refuse expensive work if retained outputs/new evidence/WSL growth would leave less than 30GiB; no cleanup is authorized.

## Estimates and external waiting

|Phase|Remaining active engineering hours|Unique task IDs|
|---|---|---|
|F2|28.5–46|F2-01, F2-02, F2-03, F2-04, F2-05, F2-13, F2-06, F2-07, F2-08, F2-09, F2-10, F2-11, F2-12|
|F3|13–22|F3-01, F3-02, F3-03, F3-04|
|F4|4–7|F4-01, F4-02|
|F5|3–5|F5-01, F5-02|
|Total|48.5–80|Each task counted once; gate estimates overlap.|

At 8 focused hours/day this is about 6.1–10.0 engineering days, excluding owner/legal/provider/hosting/native-review waits and real pilot observation. The 5–7-day target is feasible only near the optimistic engineering range with ready access/decisions, minimal repair and independently scheduled human work. It is not an end-to-end launch promise. Calendar time is **UNKNOWN** until eligibility, approvals and pilot duration/sample are accepted; external providers may exceed the engineering window. No invented approval SLA or guaranteed launch date is used. If live transport/target security requires more work than estimated, stop and re-estimate explicitly.

## Phase risks and stopping boundaries

|Phase|Main risks|Independent work and explicit stop|
|---|---|---|
|F1|Confusing two network identities; incomplete logs; stale historical readiness|Read-only metadata and source checks are independent. Stop causal claims at UNKNOWN and do not attempt recovery.|
|F2|Original data/key loss, credential exposure, stale/unbound artifacts, insufficient disk, untested target/PITR|Approval intake, recipe review, privacy and target planning can overlap. Stop any original/target operation without exact permissions; stop heavy work below the projected reserve or on a security finding.|
|F3|Unavailable product contract/app eligibility, unsafe live activation, wrong receipt/retry semantics, model/native-language failure or budget overrun|Contract/adapter preparation and isolated approved model evaluation can overlap. Stop live activity on missing scope, unverified account/routing, ambiguous effect, unaccepted quality/cost or provider rejection.|
|F4|Missing consent, real tenant/payment/stock error, no support coverage or privacy handling|Merchant preparation waits for accepted prerequisites; observation can be scheduled alongside passive telemetry review. Stop on agreed incident/security/consent/quality thresholds or unsupported customer workflow.|
|F5|Approving a different revision/digest/target, stale gates or unreconciled external effects|Independent evidence review can inspect completed lanes early; final release waits for every mandatory criterion and named owner approval. Any missing/changed approval means NO-GO.|

## Permission and stopping policy

F1 authorizes documentation and read-only metadata only. Every future task requires its named phase authorization; `approval_required` additionally marks task-specific real-data/account/infrastructure/human operations. A false operation-approval field does not authorize F2/F3 execution now. Existing Git remains owner-only even during later phases. All failures/evidence stay retained, all uncertain business effects require review, and the repair limit is3. No original reconnect/start, migration, live provider/model/payment/merchant or deployment runs from this roadmap.

## F1 tasks and acceptance

### F1-01 — Read-only infrastructure and provenance investigation

Complete metadata-only Docker identity/attachment/event/Desktop-log investigation and unchanged source/evidence checks. No repair.

Dependencies: none. Active engineering: 0–0h. Operation approval: no additional operation approval after separately authorized phase. External wait: No known external wait for the scoped preparation; phase authorization still required.

Acceptance: Address the exact recorded acceptance for B6-14; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `docker --context desktop-linux network inspect tokoai_default`; `docker --context desktop-linux inspect --format "{{json .NetworkSettings.Networks}}" tokoai_backend`; `wsl.exe --list --verbose`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F1-02 — Assess all gates and prepare reviewable execution queue

Preserve exact 21 requirements, distinguish human/external/engineering dependencies, and validate documentation/queue only.

Dependencies: F1-01. Active engineering: 0–0h. Operation approval: no additional operation approval after separately authorized phase. External wait: No known external wait for the scoped preparation; phase authorization still required.

Acceptance: Address the exact recorded acceptance for B6-04; no synthetic-only closure. Address the exact recorded acceptance for B6-06; no synthetic-only closure. Address the exact recorded acceptance for B6-10; no synthetic-only closure. Address the exact recorded acceptance for B6-13; no synthetic-only closure. Address the exact recorded acceptance for B6-14; no synthetic-only closure. Address the exact recorded acceptance for B6-15; no synthetic-only closure. Address the exact recorded acceptance for B6-16; no synthetic-only closure. Address the exact recorded acceptance for B6-17; no synthetic-only closure. Address the exact recorded acceptance for B6-18; no synthetic-only closure. Address the exact recorded acceptance for B6-19; no synthetic-only closure. Address the exact recorded acceptance for B6-20; no synthetic-only closure. Address the exact recorded acceptance for B6-25; no synthetic-only closure. Address the exact recorded acceptance for B6-26; no synthetic-only closure. Address the exact recorded acceptance for B6-27; no synthetic-only closure. Address the exact recorded acceptance for B7-07; no synthetic-only closure. Address the exact recorded acceptance for B7-16; no synthetic-only closure. Address the exact recorded acceptance for B8-17; no synthetic-only closure. Address the exact recorded acceptance for B9-18; no synthetic-only closure. Address the exact recorded acceptance for B10-R01; no synthetic-only closure. Address the exact recorded acceptance for B10-R02; no synthetic-only closure. Address the exact recorded acceptance for B10-R03; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `python -B -m scripts.release.check`; `python -B -m scripts.release.check --require-go`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.
## F2 tasks and acceptance

### F2-01 — Owner accepts target, licensing, budgets and responsibilities

Select the deployment target and Redis licensing/obligations; accept named release/security/data/privacy/support/on-call primaries and backups; approve maintenance, spend, workload/SLO/RPO/RTO and narrowly bounded phase permissions. No purchase is implied.

Dependencies: F1-02. Active engineering: 1–2h. Operation approval: required. External wait: Approved hosting/DNS/storage/receiver and access; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B6-04; no synthetic-only closure. Address the exact recorded acceptance for B10-R03; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-02 — Protected original encrypted recovery and independent-copy compatibility

Review existing recovery gates, encrypted destination/key custody, source access and roles/media scope; perform only the separately approved protected backup and isolated-copy restore/compatibility plan. Never trial newer binaries or permissions on original volumes. Verify PG locale/vector and Redis7-to-8/ACL/rollback on independent copies.

Dependencies: F2-01. Active engineering: 4–6h. Operation approval: required. External wait: Approved hosting/DNS/storage/receiver and access; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B6-13; no synthetic-only closure. Address the exact recorded acceptance for B6-06; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-03 — Approved credential and session remediation

Rotate the exact approved real account/environment/provider secrets and invalidate exposed sessions after protected recovery. Preserve old decryption keys under custody where required. Verify actual old-credential rejection; source removal alone does not close the gate.

Dependencies: F2-02. Active engineering: 2–4h. Operation approval: required. External wait: No known external wait for the scoped preparation; phase authorization still required.

Acceptance: Address the exact recorded acceptance for B6-15; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-04 — Owner-only Git exposure and publication review

Owner or explicitly commissioned independent reviewer performs protected all-ref/remote exposure review, history decision and exact source publication. Codex does not execute Git operations. Record reviewed scope and receipts without secret values.

Dependencies: F2-03. Active engineering: 1–2h. Operation approval: required. External wait: No known external wait for the scoped preparation; phase authorization still required.

Acceptance: Address the exact recorded acceptance for B6-16; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-05 — Current canonical artifacts and unsuppressed security verification

Review unapplied proposals without Git; bind approved source and hashed locks to canonical application/frontend/worker/PG/Redis images. Use only new disposable resources and forecast combined Docker/WSL growth before builds. Current all-severity vulnerability/secret scans, SBOM/inventories/native imports and exact-image targeted tests are required. Reuse unchanged test evidence; refresh after provider/evidence-gate source changes. Never suppress findings.

Dependencies: F2-01, F3-02, F2-13. Active engineering: 4–6h. Operation approval: no additional operation approval after separately authorized phase. External wait: No known external wait for the scoped preparation; phase authorization still required.

Acceptance: Address the exact recorded acceptance for B6-10; no synthetic-only closure. Address the exact recorded acceptance for B10-R01; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `npm.cmd run typecheck`; `npm.cmd run lint`; `npm.cmd test`; `npm.cmd run build`; `npm.cmd audit --audit-level=low (all severities retained)`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-13 — Evidence-aware final release gate design and targeted implementation

Current manifest/check intentionally remain DRAFT-NO-GO and compare against historical blocked records; they cannot promote a real release. In separately approved source work, add independently reviewed current completion/approval records referencing immutable historical criteria, source/images/evidence hashes and named target/approvers. Fail closed on missing/stale/mismatched evidence. Never rewrite old acceptance or self-approve. Keep preparation CI separate from explicit final approval.

Dependencies: F2-01. Active engineering: 2–3h. Operation approval: no additional operation approval after separately authorized phase. External wait: No known external wait for the scoped preparation; phase authorization still required.

Acceptance: Address the exact recorded acceptance for B10-R01; no synthetic-only closure. Address the exact recorded acceptance for B6-27; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review. Missing/stale/changed/unapproved evidence never produces GO. Current review records reference, and never replace, exact original historical gate criteria. Executor-produced status alone cannot authorize release.

Verification examples (future phase only): `python -B -m scripts.release.check`; `python -B -m scripts.release.check --require-go`; `python -m pytest tests/test_release_readiness.py -q (future isolated runner only; extend meaningful denial/approval tests first)`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-06 — Intended hosted CI on owner-published source

After owner publication, inspect the intended actual hosted backend/frontend/type/lint/audit/image/migration/security jobs and exact revision/artifacts. Preparation success is distinct from final NO-GO. Do not weaken required jobs or treat a local run as hosted evidence. Owner controls publication and workflow initiation.

Dependencies: F2-04, F2-05, F2-13. Active engineering: 1–2h. Operation approval: required. External wait: No known external wait for the scoped preparation; phase authorization still required.

Acceptance: Address the exact recorded acceptance for B6-25; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-07 — Approved private application and data infrastructure with HTTPS

Provision a separately approved new target: same-origin HTTPS ingress, private API/worker/PG+pgvector/named-ACL Redis, private media, explicit secrets/CAs, trusted proxies and exact current artifacts. Verify firewall/reachability, real TLS/hostname rejection, secure cookie/CSRF/login/revocation and certificate renewal. No original network/volume is reused. Target migration requires its own approved base/backup/forward plan.

Dependencies: F2-01, F2-03, F2-05. Active engineering: 4–6h. Operation approval: required. External wait: Approved hosting/DNS/storage/receiver and access; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B6-14; no synthetic-only closure. Address the exact recorded acceptance for B6-17; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `python -m app.ops.validate_config (inside exact approved artifact with private secret injection; no DSNs in argv)`; `python -m app.ops.probe (approved target only)`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-08 — Off-site encrypted backup, WAL/PITR and timed recovery

Commission reviewed encrypted off-site retention/immutability and independent key/media/role recovery. Verify WAL continuity and timed isolated point-in-time restore against owner-approved RPO/RTO, preserving/reconciling uncertain external effects. Synthetic logical restore is reused evidence, not PITR proof.

Dependencies: F2-01, F2-02, F2-07. Active engineering: 3–5h. Operation approval: required. External wait: Approved hosting/DNS/storage/receiver and access; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B6-19; no synthetic-only closure. Address the exact recorded acceptance for B6-20; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-09 — Private monitoring and accepted receiver/on-call drill

Use existing probes/aggregate metrics/alerts. Commission private collectors and per-worker/data coverage, accepted primary/backup on-call and real approved receiver; observe fault notification, acknowledgement, escalation and resolution. No customer labels or raw job arguments.

Dependencies: F2-01, F2-07. Active engineering: 2–3h. Operation approval: required. External wait: Approved hosting/DNS/storage/receiver and access; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B6-18; no synthetic-only closure. Address the exact recorded acceptance for B10-R03; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-10 — Bounded capacity, drain and target rollback rehearsal

Execute agreed bounded workload, outage/drain and exact-image/config/forward-schema rollback on the approved isolated target with providers disabled. Measure p95/resource limits/recovery against accepted SLO/RPO/RTO. No destructive SQL downgrade or restored automatic replay/cutover.

Dependencies: F2-06, F2-07, F2-08, F2-09. Active engineering: 3–4h. Operation approval: required. External wait: Approved hosting/DNS/storage/receiver and access; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B6-26; no synthetic-only closure. Address the exact recorded acceptance for B6-27; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-11 — Approve privacy, retention and manual support handling

Reconcile draft privacy policy with approved processor terms, support request channel, verification/holds/export/erasure and backup deletion limits. Named privacy owner approves the actual manual process and schedules. Generic export/account erasure is not shipped; do not advertise it. Technical export/deletion work is separately scoped if approved manual handling is insufficient.

Dependencies: F2-01. Active engineering: 1–2h. Operation approval: required. External wait: Consent, native-language/human/privacy review or observation period; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B10-R02; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F2-12 — Owner disposition of detached original and containment

Owner chooses preserve-offline versus separately authorized recovery after protected backup and desired topology/containment review. tokoai_default already exists: do not recreate it. If reconnection/start is necessary, require exact container+network IDs, aliases, backup, maintenance and rollback authorization, recheck identity, then verify only that approved scope. No automatic repair or broad Compose up.

Dependencies: F2-02. Active engineering: 0.5–1h. Operation approval: required. External wait: Approved hosting/DNS/storage/receiver and access; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B6-14; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.
## F3 tasks and acceptance

### F3-01 — Provider eligibility and exact contract decision

Owner supplies eligible Meta app/Page/professional Instagram account, exact current official product contracts, scope/subscription/routing plan and approved callback domain. Assess TikTok separately. Telegram is optional. Securely provision sandbox credentials outside the queue; obtain explicit restricted sandbox authorization.

Dependencies: F1-02. Active engineering: 1–2h. Operation approval: required. External wait: Provider app eligibility/contracts/review/sandbox accounts; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B7-16; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F3-02 — Implement reviewed provider transport and activation boundary

Existing runtime is DisabledAdapter and ProviderClient.send_text accepts MockTransport only. After separate source-work authorization, implement a narrowly authorized provider adapter/ingress control using the existing durable outbox and current policy locks. Preserve ambiguous outcomes/rejection limits/receipt authority. Test fixture contracts and failure races before any approved sandbox activation. Do not simply remove the transport guard. No new pipeline, OAuth framework or general attachment feature.

Dependencies: F3-01. Active engineering: 6–10h. Operation approval: no additional operation approval after separately authorized phase. External wait: Provider app eligibility/contracts/review/sandbox accounts; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B7-07; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review. Default remains disabled; real transport is inaccessible without narrowly reviewed activation. Actual provider contract mapping and conservative unknown-outcome behavior pass targeted fixture/race tests.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F3-03 — Approved Meta sandbox send, inbound and receipts verification

With provider-owned test accounts only, verify Messenger and Instagram signatures, account/tenant routing, subscriptions, reply windows, actual text send/receipt, rate/revocation failures and uncertain-send no-replay. Optional Telegram only if selected. Obtain separate ingress/adapter cutover approval; sandbox pass never authorizes customer messages.

Dependencies: F3-01, F3-02, F2-06, F2-07. Active engineering: 2–4h. Operation approval: required. External wait: Provider app eligibility/contracts/review/sandbox accounts; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B7-16; no synthetic-only closure. Address the exact recorded acceptance for B7-07; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F3-04 — Approved held-out live Gemini and native Khmer evaluation

Approve exact model/version, fictional held-out Khmer/Romanized corpus, quota/cost caps and secret injection. Keep evaluation isolated from business actions. Record real latency/token/cost/availability and independent native-speaker safety/fluency review, plus prompt injection/grounding/takeover failure cases. Existing authored datasets are regressions, not held-out evidence.

Dependencies: F2-01. Active engineering: 4–6h. Operation approval: required. External wait: Consent, native-language/human/privacy review or observation period; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B8-17; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.
## F4 tasks and acceptance

### F4-01 — Merchant consent and controlled pilot preflight

Select each real merchant/channel, consent/data purpose/retention, owner/staff responsibilities, support coverage, manual payment authority and measurable stop criteria. Reconfirm all mandatory pre-pilot gates and accept the exact target/artifact/rollback plan before any real data or input.

Dependencies: F2-10, F2-11, F2-12, F3-03, F3-04. Active engineering: 1–2h. Operation approval: required. External wait: Consent, native-language/human/privacy review or observation period; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B9-18; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F4-02 — Observed controlled merchant pilot

Run only the explicitly authorized limited merchant/channel/time/volume scope with real support, privacy handling and stop authority. Observe sales/takeover/inventory/payment truth, incidents and feedback. Duration/sample/thresholds are owner-approved before start; synthetic success is insufficient.

Dependencies: F4-01. Active engineering: 3–5h. Operation approval: required. External wait: Consent, native-language/human/privacy review or observation period; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B9-18; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.
## F5 tasks and acceptance

### F5-01 — Independent final evidence and security review

Independent reviewer checks all 21 exact criteria plus B10-11/16/17/18, provenance/fresh scans/hosted results, rollback/operations and actual privacy/provider/model/pilot evidence. Verify historical records remain unchanged. Any missing mandatory gate means NO-GO; the executor cannot be its own approval.

Dependencies: F4-02, F2-13. Active engineering: 1–2h. Operation approval: required. External wait: No known external wait for the scoped preparation; phase authorization still required.

Acceptance: Address the exact recorded acceptance for B6-04; no synthetic-only closure. Address the exact recorded acceptance for B6-06; no synthetic-only closure. Address the exact recorded acceptance for B6-10; no synthetic-only closure. Address the exact recorded acceptance for B6-13; no synthetic-only closure. Address the exact recorded acceptance for B6-14; no synthetic-only closure. Address the exact recorded acceptance for B6-15; no synthetic-only closure. Address the exact recorded acceptance for B6-16; no synthetic-only closure. Address the exact recorded acceptance for B6-17; no synthetic-only closure. Address the exact recorded acceptance for B6-18; no synthetic-only closure. Address the exact recorded acceptance for B6-19; no synthetic-only closure. Address the exact recorded acceptance for B6-20; no synthetic-only closure. Address the exact recorded acceptance for B6-25; no synthetic-only closure. Address the exact recorded acceptance for B6-26; no synthetic-only closure. Address the exact recorded acceptance for B6-27; no synthetic-only closure. Address the exact recorded acceptance for B7-07; no synthetic-only closure. Address the exact recorded acceptance for B7-16; no synthetic-only closure. Address the exact recorded acceptance for B8-17; no synthetic-only closure. Address the exact recorded acceptance for B9-18; no synthetic-only closure. Address the exact recorded acceptance for B10-R01; no synthetic-only closure. Address the exact recorded acceptance for B10-R02; no synthetic-only closure. Address the exact recorded acceptance for B10-R03; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `python -B -m scripts.release.check`; `python -B -m scripts.release.check --require-go`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

### F5-02 — Explicit owner-approved final release and observation

Only after explicit named source/images/target/config/migration/window/rollback approval, execute the separately authorized rollout and immediate checks. Keep consent/channel/model/payment scope explicit, observe agreed stop criteria and preserve rollback/reconciliation evidence. F1 grants none of these permissions.

Dependencies: F5-01. Active engineering: 2–3h. Operation approval: required. External wait: Approved hosting/DNS/storage/receiver and access; waiting UNKNOWN

Acceptance: Address the exact recorded acceptance for B6-27; no synthetic-only closure. Preserve immutable historical evidence and current security/business fences. Record command outcomes, source/artifact identity, failed attempts, scope and independent review.

Verification examples (future phase only): `MANUAL/OBSERVATIONAL: follow the linked existing runbooks and exact approved task plan; no generic production command is authorized.`

Stop: missing permission/prerequisite; source/ownership drift; unsafe tenant/payment/inventory or ambiguous external effect; reserve below 30GiB; or3 failed repair attempts. Record the blocker and preserve evidence.

## Independent architecture review requested next

Review network identity correction, 21-gate preservation, default-disabled transport implementation gap, evidence-aware current GO mechanism, minimal target/mandatory scope, time assumptions and the queue's approval boundaries. Accept or amend the exact next F2/F3 preparation scope; F1 stops here. Do not execute the queue automatically.
