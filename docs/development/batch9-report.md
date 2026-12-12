# Batch 9 simulated merchant pilot — 2026-11-20

**PARTIAL: 17 local PASS / 0 FAIL / 1 BLOCKED.** The blocked gate is a real merchant pilot, which was not authorized or performed. [Acceptance](batch9-acceptance.json), [verification](batch9-verification.json), [per-scenario results](batch9-scenario-results.json), [reproduction instructions](../../scripts/pilot/README.md), [operations/support runbook](batch9-operations-runbook.md).

## 1. Merchant environments tested

Five primary fictional Cambodian merchants have separate owner/staff identities, shops, catalogs, channel bindings, persona/preferences, conversations and orders. They share only a **new isolated synthetic service environment**; this is tenant isolation, not five independent database deployments.

| Logical merchant | Business | Main SKU | USD price | Variant |
|---|---|---|---:|---|
| lotus | SIMULATED Lotus Loom Boutique; Khmer clothing | B9-LOOM-101 | 24.00 | M / Red |
| mekong | Mobile accessories | B9-MOB-101 | 7.50 | STD / Black |
| jasmine | Skincare | B9-SKIN-101 | 12.00 | 50 / White |
| palm | Grocery and household essentials | B9-PAN-101 | 3.25 | 1 / Blue |
| river | Fashion and footwear | B9-FIT-101 | 18.00 | 39 / Black |

Each starts with three products: main stock20, alternative stock8 and an unavailable product stock0. Policies, hours and language/tone settings differ. USD is the supported price authority; KHR requests clarify rather than invent an exchange rate. The fixture is `scripts/pilot/fixtures/v1.json`, version `tokoai-simulated-pilot-v1`, seed20261120, SHA256 `71830dc1bdd8aaa0205285c1cae7044ec7220e87ba1599f39b874b72b2b96439`. Its bytes were fixed before application repairs and did not change.

Three additional browser signup/onboarding accounts are auxiliary synthetic support fixtures, not primary merchants. Final public-schema counts include these: 13 seller accounts (five owners, five staff, three auxiliary owners), eight shops,22 products,20 orders,36 inbound events/turns,44 outbound records and five attachments. There are134 retained isolated payment-test schemas. No original merchant rows were copied.

## 2. End-to-end workflows completed

Actual application signup/login, shop onboarding, staff invitation, product creation/reviewed editing, channel configuration with mocked identity verification, settings/persona, discovery, confirmed variant checkout, exact reservations, owner payment attestation, cancellation, human takeover/reply and analytics were exercised for all five tenants. Browser checks use the actual Next frontend and Uvicorn API/PG/Redis; only external SDK/provider responses are mocked. The deliberate catalog network failure checks error/retry states.

Checkout duplication creates no repeated order; three independent buyer lanes competing for two units create exactly two orders per merchant with stock0. Repeated cancellation restores the exact reservation once. Forged payment status, amount/buyer/merchant mismatches, repeated evidence and unauthorized staff confirmation fail closed. Existing fulfillment/refund/state protections are covered by selected transaction regressions; there is no automatic bank verification, carrier booking or supported general refund engine.

The durable pipeline retains paused originals without SDK spend, ordered edits and private sanitized attachments. Human replies retain command idempotency. Disabled provider submission fails honestly; mocked ambiguous submission becomes review-required and cannot be blindly retried or resumed. Real isolated worker-crash regressions and the owned Redis normal-restart drill exercise recovery.

## 3. Exact acceptance and validation counts

| Evidence | Final result | Counting/scope |
|---|---|---|
| Batch9 acceptance | 17 PASS /0 FAIL /1 BLOCKED /0 NOT_TESTED | 18 requested gates; PASS means documented local scope |
| Primary pilot | 356 PASS /0 FAIL | Check records, including repeated per-merchant and HTTP observations; not356 unique tests |
| New conversation cases | 90 PASS /0 FAIL | 18 templates ×5 primary merchants |
| Selected Linux backend | 384 unique PASS /0 final failures/errors/skips | Union of381 main and20 final-delta cases by module/name; do not sum overlapping runs |
| Focused Windows backend | 136 PASS | Earlier overlapping focused run; not additive to Linux |
| Frontend regressions | 33 PASS | Actual helper/request regression tests |
| Real API Chromium | 13 distinct PASS | 12 full-flow tests plus one focused real-pointer mobile-modal test |
| Historical fixture Chromium | 13 PASS | Intercepted API fixtures; separate from real API group |
| Frontend types / lint / build | PASS each | Separate gates; build is not a substitute for types/lint |
| Scoped Ruff / dependency integrity | PASS /78 distributions,0 errors | Changed Python files; dependency integrity is not a fresh vulnerability scan |
| Redis fault stages | 3 PASS | Prepare, outage, recover; no original queues |
| Support ledger | 7 issues /7 local resolutions | Append-only metadata/evidence hashes; no release approval |

The main381-case run preceded the final narrow validation-response repair; the final20-case delta verifies current product API, nonfinite redaction, stock/session races and pilot behavior. Final HTTP mounting matches all90 current application Python files, and an actual hostile HTTP request returns422 without echoing the submitted secret. Prior deprecation warnings remain visible. This is a selected relevant suite, not every repository test, hosted CI or production-image certification.

Failure history is retained. Initial pilot:211 PASS/5 FAIL; original quality:70 PASS/20 FAIL. Candidate2:251 PASS/5 FAIL with quality90 PASS; its remaining workflow failure was a harness attachment join using a nonexistent column. Two diagnostic revisions correctly hit replay/file-metadata guards; corrected diagnostic revision4 passed130 overlapping records. Earlier browser failures involved test selectors/routes/pending-state expectations. Private-path import/preflight errors preceded the passing final delta. None of these artifacts was erased or counted as new final coverage.

## 4. Independent AI evaluation

The90 new Batch9 cases include standard Khmer, Romanized Khmer, English, mixed language, SKU typo, name/budget/comparison queries, variants, unknown color, unclear quantity, unavailable/unknown products, KHR clarification, forged receipt, injection, human handoff, policy/shipping and bound follow-up. Workflow cases additionally cover pause/resume, confirmed checkout and buyer-scoped status. Original customer text is preserved alongside normalization, raw candidates, actually disclosed requested-product IDs, replies and per-assertion results.

The original checker confused internal retrieval candidates with disclosed product cards for five ambiguous-quantity replies. Original recorded70/90 remains intact; retrospective disclosure review corrects those five checker failures to75/90, without changing the other15 application failures. Repairs address five unfamiliar Khmer names, five partial English budget terms and five discarded unknown-color constraints. Final90/90 passes the corrected disclosure-aware checker. Raw retrieval's all-expected-in-top4 rate on the40 cases with expected products improves31/40→40/40; the JSON also reports mean per-case Recall@4/MRR. Candidate relevance and final clarification are separate assertions.

These are authored synthetic regression cases, not a held-out benchmark. The existing Batch8 limited fact oracle is reused, but its67 cases are not counted here. **A: deterministic application correctness** is measured with real services. **B: mocked model behavior** uses a bounded external SDK planner fixture while real server authorization/tool execution remains authoritative. **C: real-model quality is NOT_TESTED**: live requests0; actual accuracy, tokens and cost are null. Native Khmer fluency, real embedding quality, broad hallucination/injection resistance and generalization remain unverified. Preference persistence is tested separately from the corpus's default-language interpretation.

## 5. Security results

Observed cross-tenant leaks:0. All five merchants are tested against foreign product mutation, order/history/attachment access, forged owner/tenant claims, staff settings/payment access, session revocation and suspension. Existing channel routing/binding and webhook signature/replay regressions pass. A controlled revoke-after-auth race proves product writes recheck the current session under the owner lock. Invalid negative/fractional/bool/duplicate/nonfinite product updates fail without inventory mutation; stale expected stock returns409. Multi-variant total edits require explicitly reviewed variants; mismatches return422.

The actual loopback browser transport clears its own HTTP cookie jar before each request; an anonymous browser request without credentials returns401. Browser cookies/Origin/CSRF remain real application checks. Prompts never authorize payment/inventory. These tests establish the exercised cases, not an exhaustive security audit or public ingress approval.

## 6. Reliability and local performance

| Measurement | Samples | Median ms | p95 ms | Maximum ms |
|---|---:|---:|---:|---:|
| API | 230 | 17.893 | 199.702 | 358.781 |
| Retrieval + deterministic render | 90 | 6.105 | 10.663 | 23.569 |
| Buyer-lane processing | 45 | 166.166 | 484.152 | 643.812 |
| Checkout end to end | 10 | 217.237 | 242.170 | 369.773 |
| Three-checkout contention batch | 5 | 466.048 | 492.397 | 651.372 |
| Concurrent API reads, concurrency5 | 20 | 50.701 | 185.434 | 191.915 |

Read workload:20 requests, zero unexpected errors. Expected denials and disabled-provider results are asserted separately. Debounce quiet timestamps were deliberately advanced on owned fixtures; lane/checkout timings **exclude the configured2.5-second debounce**. API measurements use ASGI; browser requests traverse a serialized loopback relay to actual Uvicorn because Docker Desktop did not publish the port on an internal network. No external route/firewall change was made. These timings are not production network latency, capacity or SLA evidence. No live generation/embedding latency is measured.

Owned Redis outage: login503; signed webhook200 with input committed to PostgreSQL despite lost notification. Normal restart retains the transaction and pending ARQ job; real worker completes in400.825ms (448.221ms full recovery stage), one outbox effect, repeated lane waits. Separate selected ARQ crash tests verify generation checkpoints/unknown-outcome review. This is not power-loss, off-site restore, PITR or automatic uncertain-action recovery.

One post-regression resource sample: PostgreSQL183MiB/512MiB, CPU0.49%; Redis3.695MiB/128MiB,0.20%; runner12.07MiB/1.5GiB,0%; API119.8MiB/768MiB,0.17%. These are point observations, not peak-load sizing.

## 7. Bugs discovered and fixed

Seven local issue records cover: unfamiliar Khmer/partial English retrieval; discarded unfamiliar color constraints; unsafe catalog numeric updates and inventory drift/stale writes; invented manual-form costs/variant counts; unsupported image-price/FX/synchronization claims; nonfinite validation causing HTTP500; and mobile bottom navigation obscuring Save.

Changes are limited to `app/agent/language.py`, `app/agent/retrieval.py`, `app/api/v1/products.py`, `app/main.py`, the existing catalog UI/helper, pilot tooling/tests and source-copy proposal coherence. Exact catalog names take priority over broad synonyms; unknown colors stay constraints. Product PATCH validates bounded amounts/variants and locks current authorization, with optional `expected_stock`. The catalog form starts with explicit reviewed values, keeps missing costs unknown, shows honest loading/errors, prevents unsafe multi-variant quick adjustment, and puts its accessible modal above navigation using a body portal. Khmer retains existing fonts/relaxed line height. No theme redesign occurred.

The full variant editor remains an API workflow, not a new UI feature. No model/schema/dependency changes were added. Unrelated original business/auth/channel/worker contracts remain byte-unchanged from the starting snapshot. The Batch9 CI/Alpine proposal was validated by pure Python hunks/AST without Git; it remains unapplied and does not establish hosted CI or image adoption.

## 8. Remaining limitations

Real merchants, live Gemini, actual provider authorization/delivery, provider sandboxes and bank/carrier acceptance remain unverified. Inbound enablement exists only as an exact-row synthetic test fixture; no live activation/registration occurred. Durable saved/accepted records never mean delivered. Natural language uses conservative existing templates; USD-only pricing does not establish KHR payment support. No full new refund engine, multi-variant editor, public deployment, current external vulnerability scan or hosted CI execution is claimed.

Batch6 remains **PAUSED13PASS/14BLOCKED**; Batch7 **PARTIAL15PASS/2BLOCKED**; Batch8 **PARTIAL16PASS/1BLOCKED**. This simulated evidence closes none of their approval/provider/operations gates. Real merchant pilot gate18 stays BLOCKED. Batch10 was not started.

## 9. Original-data and evidence preservation

Private root `.venv/tokoai-ci-iwknaqoa` retains starting/final metadata, source snapshots, all failed attempts, logs, JSON/XML, screenshots, media, schemas and fake credentials under private ACLs. Public scenario exports omit passwords/tokens/keys/environment/account-state files. All144 prior curated container records match; prior71 image IDs,80 volume names and31 network IDs remain. All25 protected Batch6–8 evidence/proposal files hash-match. Original TokoAI/Docera data, queues and service controls were not used.

Batch9 created11 labeled containers, six fresh volumes and three internal networks across initial/candidate/final attempts. All owned containers are normally stopped with restart=no; frontend/relay/Chromium sessions were closed normally. Every new container/volume/network/data artifact is retained, not pruned. No original restart, migration, SQL connection, resource deletion, dependency install, image pull/build, firewall/WSL change, live call, payment, credential rotation or deployment occurred. No whole-session original native service PID claim is made.

Owner-selected branch `feature/batch-7-development` and baseline `a455ad320f92ce308dc96528205e36f16a7d6eea` were read directly and remain unchanged. No Git commands/operations occurred; changes remain uncommitted for owner review. Fresh synthetic migration reaches **20261119_0007 /22 application model tables**, with an additional explicit test-only pilot ownership table and Alembic table; no application migration was introduced.

## 10. Disk usage

Starting C: free54,507,257,856 bytes (**50.76GiB**); post-teardown observation53,007,400,960 bytes (**49.37GiB**). Net host consumption approximately1.40GiB includes retained tests/build/evidence and Docker growth; it is not attributed entirely to one artifact. A further1GiB documentation/evidence allowance leaves51,933,659,136 bytes (**48.37GiB**) projected, above the30GiB reserve. All runs checked growth budget before provisioning. No cleanup/compaction occurred. Final verification records the later closing observation as well.

## 11. Exact Batch 10 preparation requirements

1. Owner reviews the uncommitted source,18-gate acceptance and retained failed-run evidence. Git publication and proposal adoption remain owner actions; validate actual packaging/hosted CI before approval. Preserve existing blockers and recheck disk/resource ownership before any new run.
2. Separately authorize bounded **synthetic** live Gemini evaluation: approved model availability, credentials/consent, hard request/token/spend limits, held-out independent cases and native Khmer review. Record actual latency, tokens/cost and failure behavior without weakening tool/grounding/pause controls. This is not real merchant authorization.
3. Obtain provider app/account/domain/permission approval, exact merchant messaging contracts (especially TikTok), and provider-owned sandbox fixtures. Verify signatures, account routing, media, rate limits, receipts/edits/retries and ambiguous send behavior before a separately reviewed adapter/ingress cutover. No synthetic token proves connectivity.
4. Resolve remaining Batch6 protected original encrypted recovery, credential/containment/licensing and adoption gates without touching originals prematurely. Revalidate current dependencies/images, hosted checks, HTTPS/Secure cookies/CSRF, monitoring/alert receivers, independent secrets, off-site backup retention/PITR, restore isolation, bounded representative load and rollback controls. A normal synthetic Redis restart is insufficient.
5. Prepare the real pilot's explicit merchant approval/consent, permitted data, tenant/account provisioning, support owner/escalation hours, payment authority, human intervention, incident/rollback thresholds, retention/deletion and recovery obligations. Agree measurable pilot stop criteria and a reviewed recovery plan before importing or receiving any real data.
6. Review unresolved product limits (KHR/FX, variant editing, shipping/refunds, template/native language quality) with intended merchants. Keep unknown effects under owner review and providers disabled until each exact activation is authorized. **Batch10 is preparation, not public launch; neither Batch10 execution nor a real pilot starts automatically.**
