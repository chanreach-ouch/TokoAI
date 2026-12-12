# Batch 10 MVP launch preparation — completed safe scope, 2026-11-22

**PARTIAL: 14 PASS /0 FAIL /4 BLOCKED. Production recommendation: NO-GO.** Preparation began November21 and resumed November22 after an approval-review usage-limit interruption. No release, real merchant, live model/provider/payment, original-data recovery or next batch was authorized or performed. [Acceptance](batch10-acceptance.json), [verification](batch10-verification.json), [blocker register](release-blockers.json), [readiness](release-readiness.md), [source manifest](release-manifest.json).

## 1. Acceptance and decision

The18 requested gates are preserved. Blocked: **B10-11 privacy/retention approval; B10-16 accepted operational ownership; B10-17 exact resource preservation because of an original-network discrepancy; B10-18 actual production release approval**. Other PASS gates have explicit local/source/synthetic scope, not external readiness. The21-item register preserves18 inherited blockers plus three current artifact/privacy/ownership requirements. No earlier protected gate was resolved.

`python -m scripts.release.check` verifies preparation integrity and prints NO-GO; its successful exit does not approve release. The separate `--require-go` gate deliberately returns1. Missing records, source drift or optimistic changes to mandatory statuses fail closed. Hashes are local integrity evidence, not signatures or hosted attestations.

## 2. Implemented changes

API and worker share production/staging validation for explicit HTTPS/Secure browser sessions, trusted API hosts/proxy IPs, independent JWT/metrics/AES-GCM keys, explicit model credential, PostgreSQL verify-full, named Redis ACL/TLS, absolute private media, mandatory worker readiness and rejection of debug/test controls. Production ignores workstation .env. PostgreSQL engine and Alembic share a verifying SSLContext; Redis and ARQ verify certificates/hostnames and consistently decode escaped URI credentials. API docs are disabled in staging/production; API responses carry frame/CSP/permissions restrictions. The read-only preflight returns redacted structured failure even when required settings fail at import.

The existing logical backup helper now inventories archives and skips **only duplicate SCHEMA public creation** in a new disposable DB. It retains table/data/ledger/extension entries and the restore list; there is no --clean, default-schema drop or source rewrite. A real public-schema restore reproduced the defect before the fix. Schema comparison retains raw CHECK definitions and reparses them through the same PostgreSQL parser rather than stripping casts/predicates.

Release tooling consolidates exact inherited gate snapshots/hashes/dependencies, generates local source provenance, enforces a separate mandatory GO gate, renders an unapplied application-only configuration candidate, and rehearses owned worker/metrics/outage/backup/restore/paused source rollback. A separate clean-catalog migration fixture prevents the populated pilot's public Alembic head/guard from shadowing migration tests. The historical identity fixture freezes only its empty channel-era tables before testing the older revision; row-preservation assertions remain.

Merchant Help is reachable from onboarding, sidebar and the mobile topbar, with owner/staff links, payment/takeover truth and explicit missing external support/export/deletion automation. The cobalt/light shell, existing fonts and tokens remain. A final responsive correction prevents topbar clipping. Browser drivers bind cancellation evidence to the actual request document and await DOMContentLoaded; unconfirmed protocol errors still fail.

No application model, migration, dependency lock or business authorization/order/payment/inventory/outbox pipeline was changed. Source head remains **20261119_0007 /22 application model tables**. The pilot has explicit additional test-guard and Alembic tables; these are not new application models.

## 3. Tests executed

| Check | Result | Scope/counting |
|---|---|---|
| Selected Linux backend | **506 unique PASS,0 final failures/errors/skips** | Latest-outcome union of504 main cases,17 migration/backup rerun cases and40 final delta cases; not561 |
| Windows focused release/config/security | **97 PASS** | Overlaps Linux; preceding the last two CLI cases, which pass in the Linux delta |
| Frontend regression tests | **33 PASS** | Final typecheck, lint and build each pass separately |
| Chromium, actual API | **13 distinct PASS** | Five owners, staff, onboarding/catalog/settings/inbox/orders/analytics/security/help; external traffic denied |
| Final responsive confirmation | **1 PASS** | Repeats the existing help flow after the last header fix; not an additional unique flow |
| Chromium, fixture API | **13 PASS** | Separate historical regression group; no backend success inferred from fixtures |
| Ruff / workflow policy | PASS | Changed Python scope and strict pinned-action/permission/gate checks |
| Installed client dependencies | PASS |78 distributions,0 dependency errors; not a fresh advisory scan |
| Owned Redis drill | **3 PASS** | Prepare/outage/recover on this run only |
| Staged Compose | PASS render/safety checks | Invalid illustrative .invalid digests/secrets; never activated |

The main run initially had489 PASS/15 FAIL: migration fixtures were incorrectly sharing the populated pilot public catalog, and the older identity fixture still had channel-era dependencies. All17 migration/backup cases pass on the separate new clean-catalog PostgreSQL, without deleting the pilot guard or ignoring drift. The final40-case delta covers current CLI/restore behavior; its two added CLI tests bring the union to506. Earlier tmp-path/import/long-parameter/native-driver and Chrome navigation failures remain retained, not counted as successes or erased. Cancellation and business/security assertions were not weakened.

No tests that actually invoke Git were executed. This is a selected relevant regression package, not every repository test, hosted CI, all operating systems or exhaustive accessibility/security certification. Existing deprecation warnings remain visible. The initial build driver's Unicode printing error occurred after a recorded successful build exit; final frontend gates and responsive confirmation also pass.

## 4. Deployment and recovery rehearsal

The five primary fictional merchants reused Batch9's frozen seed20261120 fixture: **356 PASS workflow records/90 PASS conversation regressions**, zero observed tenant leaks. This is not a new independent AI benchmark. Actual app APIs, PostgreSQL16.16/vector0.8.7, Redis8.4.8 and ARQ run inside fresh private resources; external SDK/provider outputs are fixtures. Three auxiliary browser signup shops are retained separately. Final pilot public counts:13 seller accounts,8 shops,21 products,20 orders,35 inbound events/turns and41 outbound records;149 retained test schemas and four restore DBs on the primary server. The separate migration server also retains its test schemas/restore evidence.

The actual application worker starts, executes a harmless ARQ job, records one deliberately failing synthetic job, publishes its real heartbeat/failure count, and returns HTTP200 readiness with DB/Redis/media/worker checks. Unauthorized metrics return403; authorized aggregate metrics return200 without customer identifiers. Real owned Redis interruption returns503 for readiness/metrics/login while liveness stays200. Normal restart retains the transaction value and pending ARQ job. This is not power-loss/PITR or real alert delivery.

The final worker+restore rehearsal took79.375 seconds; the backup/restore/source-probe segment took58.327 seconds. The221,944-byte public archive has checksum `e889e580a758c6f17a93801a95b6b0a3c61d17f5f6512c935832090ce8da4595`. All22 model row hashes/counts and canonical constraints/indexes/extensions match; restored tenant-buyer and one-shop constraints reject invalid writes. Repeating head upgrade is idempotent. Paused baseline and exact current-source startup probes return ready and leave business rows unchanged. Restored startup does not start a worker or cut over input. Source-only rollback at the same head is not an image downgrade or safe reversal of revision0007.

Commands, durations, source snapshots, actual outcomes and post-test resource point samples are retained under `.venv/tokoai-ci-woca4z76`. Local pilot p95/API and bounded concurrency measurements are in verification; SDK latency is mocked and worker/checkout figures exclude deliberately advanced2.5-second debounce. No production capacity, SLO, RPO or RTO is inferred.

## 5. Security findings and limits

The exercised current DB roles/session/suspension, tenant routing/products/orders/history/private attachments, webhook signatures/replay, tool validation, takeover, exact payment evidence, stock reservation/cancellation and unknown-send review guards pass. Actual browser cookies/CSRF remain authoritative; the loopback relay clears its own cookie jar and anonymous requests cannot inherit another browser session. Prompt/model output never authorizes a payment or inventory effect.

Production preflight tests validate syntax/policy and certificate/hostname-verifying contexts, not actual deployed TLS/ACL permissions/proxy topology, credential entropy/custody/recovery, valid model credentials or provider/bank approval. No actual Gemini accuracy/tokens/cost, native Khmer review, production-wide vulnerability certification or public-ingress penetration result is claimed. The exact final local test candidate has the fresh scan and TLS evidence described below. Privacy policy is a draft; no account erasure, broad customer export, legal certification or automatic ledger retention purge was added.

## 6. Remaining blockers by batch

| Source | Unchanged blocked gates / unmet scope |
|---|---|
| Batch6 |14: licensing; original compatibility/capacity/permissions; adoption/current target artifacts; original encrypted recovery/roles/media; containment; rotations/history; actual DNS/TLS; collectors/receivers/on-call; encrypted off-site/key recovery; WAL/PITR/RPO/RTO; hosted CI; production load/drain; actual rollout/rollback approval |
| Batch7 |2: actual outbound delivery/activation and provider-owned sandboxes, eligible accounts/scopes/subscriptions/HTTPS routing, exact TikTok merchant product contract |
| Batch8 |1: approved bounded live Gemini, held-out Khmer/Romanized/native-speaker review and measured latency/tokens/cost |
| Batch9 |1: merchant consent/authorized real-data pilot, accepted support/incident owners, onboarding and stop criteria |
| Additional release requirements |3: current source-bound production artifact/scan provenance; approved privacy/retention/export/deletion handling; accepted operational ownership |

The original-network discrepancy is recorded against still-blocked B6-14 and B10-17; it is not resolved or attributed from synthetic tests. Exact original gate identifiers/evidence/status objects remain in the register. Source Batch6 remains PAUSED13PASS/14BLOCKED; Batch7 PARTIAL15PASS/2BLOCKED; Batch8 PARTIAL16PASS/1BLOCKED; Batch9 PARTIAL17PASS/1BLOCKED.

## 7. Actual versus proposed CI and images

Actual: local current-source tests, final Windows frontend build and two tiny cached-base source-layer images with packaged-source hash/startup receipts. The second source-only backend image is `sha256:76a5c65f3fbd19137cf6b7cd3a1a2870d54419e368eb6ee3ac44c6535dc99d11`; the earlier `sha256:5ed1d046af2ed97a212db2e07f4017928f6f6a61a457d08434d55583063925ed` is retained. Both extend exact cached backend `sha256:3bb3fa47cd1adb17138e06b7fce6789653773975dfa150379d16c90de89fa009` using COPY/USER only, no RUN/install/pull. Tests import the packaged `/app/app`, not a source-mounted business replacement. The initial source-layer scan found6 MEDIUM/4 LOW OpenSSL findings, with0 HIGH/CRITICAL/secrets; these findings are retained unsuppressed. A further new test-only layer installs Alpine-signed libcrypto3/libssl3 3.5.9-r1 offline, preserving package inventories. Final candidate `sha256:8bcf49adf7c0a9465821d245020b722a9940483b05e9c0b1c95d63c4232c590f` scans0 at every severity and0 secrets using checksum-pinned Trivy0.76.2 and a current advisory DB (UpdatedAt2026-11-22T01:10:45Z, age3.656h at scan). Real loopback TLS certificate/hostname verification and wrong-host rejection, installed package versions,102 packaged-source hashes, native imports and fail-closed ASGI startup pass in a network-none container. No data service was restarted. [Before/after findings and package receipts](batch10-image-findings.json) retain all original findings and three probe setup failures; the successful probe checks the actual installed APK inventory and locked production dependencies. This is not canonical production adoption or a Linux frontend scan.

Proposed/unverified: canonical production adoption, Linux frontend container and its fresh image/dependency/secret scans/SBOM, full-stack signed provenance, intended hosted Actions and real deployment. The final local backend scan above does not certify these artifacts. Earlier production/CI patches remain unapplied; the new Batch10 paired-CI proposal is source-compatible and AST-reviewed without Git. Canonical CI source copying now includes release metadata. Separate existing test/type/lint/audit/image gates remain mandatory, and a distinct release GO gate is expected to fail. No push, registry publication or external workflow trigger occurred.

## 8. Data and resource preservation

All35 protected prior report/evidence/proposal files hash-match. All155 prior container IDs retain identity/image/mount/restart/port configuration; all71 prior image IDs and86 prior volumes remain. **Only33/34 prior network IDs remain.** Original `/tokoai_backend` now has no reported attached network, where baseline listed `tokoai_default`; missing network ID is `87d4b6f6b5691e15b758250968fc086ee27782d5e4d0ac5aef636466b9f62a2a`. The final read-only inspection reports the original running, with HostConfig.NetworkMode still tokoai_default but no NetworkSettings attachment. Attribution across the interruption/owner Docker startup is unverified. The agent issued no original operation or network removal and did not recreate, reconnect or start it. Exact preservation remains BLOCKED pending review.

All12 newly owned containers are inactive/restart=no: the eight rehearsal services/artifacts were normally stopped and the four later network-none TLS probes exited (three retained setup failures, final PASS). Three new volumes, one internal network, three test images, archives, restore DBs, schemas, media, logs and failed attempts are retained. Preview/relay/browser sessions closed normally. No original SQL/customer data/queue/media access, original migration/restart, Docera operation, credential rotation, pruning/deletion, host firewall/WSL change or production deployment occurred. No whole-session original-data byte or native-service PID claim is made.

Owner branch `feature/batch-7-development`, baseline `a455ad320f92ce308dc96528205e36f16a7d6eea` and Git index hash match the start. No Git commands/operations were performed; all work remains uncommitted for owner review.

## 9. Disk

Initial observed C: free53.66GiB; the post-service-teardown observation was54.57GiB. Final scan archives/advisory caches, signed APK inputs and test-image layers are retained. **Exact closing free bytes and the further1GiB projected allowance are recorded in verification**, above the30GiB reserve. The cross-day change includes external host activity and is not cleanup attributed to this task. Runtime/migration/packaging/scanner guards forecast8GiB/2GiB/4GiB/2GiB before their respective allocations. No compaction or cleanup occurred.

## 10. Next engineering actions

1. Review the missing original network read-only, including attribution/desired topology and containment under B6-14. Do not automatically recreate/reattach/start the original backend. Preserve its credentials/data and all old evidence.
2. Owner reviews the concrete uncommitted source,18-gate acceptance, failed attempts and21-item register. Approve exact target-specific artifacts/licensing/compatibility only after current unsuppressed scans and intended hosted CI. Source removal or local hashes are not credential rotation/publication approval.
3. Complete protected original encrypted recovery/key/media/roles and environment/provider-specific rotations/history review under their existing approvals. Commission actual TLS/proxy/monitoring/receiver/on-call/off-site/PITR and measured recovery/load against agreed objectives.
4. Obtain accepted named support/security/privacy/release ownership and approved retention/export/deletion/incident/merchant consent/stop criteria. Verify exact provider sandbox/contracts and separately approved live model/held-out/native Khmer evaluation before any real input or outbound activation.
5. Re-evaluate GO only after independently observed evidence closes every mandatory blocker and explicit target/source/image/config/migration/rollback release approval exists. Do not treat preparation exit0 or synthetic readiness200 as authorization.

## 11. Recommendation

**NO-GO.** All safe independently executable preparation work is complete; outstanding approvals/external operations and the original-network preservation discrepancy remain explicit blockers. Do not deploy, activate providers, onboard real merchants, recover originals or begin another batch automatically.
