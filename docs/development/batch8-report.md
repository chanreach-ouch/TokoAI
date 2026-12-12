# Batch 8 AI intelligence — 2026-11-20

**PARTIAL: 16 local deterministic/mocked PASS, one BLOCKED live-model gate.** This is implementation and synthetic verification, not pilot, deployment or production approval. [Acceptance](batch8-acceptance.json), [verification](batch8-verification.json), [reproducible harness](../../scripts/ai_quality/README.md), [per-case comparison](batch8-quality-results.json).

## 1. Implemented improvements

The existing durable messaging pipeline now uses bounded Unicode-aware query interpretation, tenant-first lexical retrieval with optional advisory pgvector reranking, database-bound conversation snippets and a native asynchronous Gemini planner. The model selects a strictly validated reply plan; deterministic templates render authoritative product snapshots. Arbitrary model prose is discarded. No duplicate sales pipeline, new dependency, new migration or model upgrade was introduced. Head remains **20261119_0007 /22 model tables**.

Merchant settings expose saved language, greeting, recommendation policy, bulk handoff and business/shipping/payment references. Existing tone, persona, pause and trust modes remain. Settings/persona/escalation writes check current sessions and fence in-flight automation. Merchant extraction/embedding requests reserve work atomically. Image drafts cannot invent prices; UI and API require merchant-entered prices and valid stock. Persona/model errors preserve existing data rather than fabricating a success. The preview is explicitly local, independent per question, and never spends model calls or creates orders.

## 2. Khmer and Romanized Khmer capabilities

NFC search representations retain original text, Khmer coeng, combining marks and joiners. ZWSP becomes a search boundary and Khmer digits can be interpreted without rewriting stored messages. Curated equivalents cover selected shopping expressions, product categories, colors and explicit typos across Khmer, Romanized Khmer, English and mixed queries. Bare ambiguous expressions ask for clarification; there is no blind Romanized transliteration. KHR prices never assume an exchange rate. English/Khmer templates preserve the banned-transition rules and Khmer line height/fonts.

This is a bounded vocabulary and template implementation. Native-speaker review, dialect coverage, open-ended grammar and naturalness remain unverified. The 67 authored regression cases are not held-out data and do not establish generalized language understanding.

## 3. Retrieval, context and sales workflows

Product SQL resolves the active owner/shop before matching and ranking. Exact SKU, synonyms, USD budget, stock and selected variants drive eligibility; duplicate SKUs or ambiguous references clarify. Unknown queries no longer return the newest unrelated products. Valid finite768-dimensional vectors can rerank only lexically eligible, materialized same-tenant candidates; legacy vector model provenance remains unverified. Embedding failure uses lexical evidence; policy failures propagate and vector SQL failures are isolated in a savepoint.

Context uses at most24 nondeleted received/sent messages bound to owner/shop/channel/buyer: eight recent turns within5000 characters plus short source-ID-bearing excerpts. Drafts, pending/unverified sends, deleted messages, caller memory and unrelated CRM fields cannot become trusted context. Summaries never authorize transactions. Follow-up SKU resolution is conservative and requests clarification for ambiguous or missing references.

Discovery, price/stock questions, comparison, variant/quantity clarification, budget suggestions, labeled out-of-stock alternatives, checkout-detail collection, explicit source-confirmed checkout, recorded order state and human assistance are covered locally. Alternatives do not silently substitute the requested variant. Model-generated checkout/offer details require matching buyer source text; existing current-policy/session/idempotency/stock/payment services remain the write authority. One generation call per turn; a committed checkout is rendered directly without another model call. No speculative free shipping, discount, FX, bank verification or arrival promise is rendered.

## 4. Baseline versus final quality

The original source was evaluated before edits on the exact version1 fixtures, then frozen and reproduced: all67 per-case retrieval results and original function AST match. Dataset SHA: `bc506ebc097f6e9802230ba86a491f37be60e13d55a4bf5596d0c166a687f247`.

| Offline measure | Original baseline | Final |
|---|---:|---:|
| Recall@4, 43 retrieval cases |16.28%|100%|
| MRR |0.08333|1.0|
| Correct empty-result rejection |0%|100%|
| Cross-tenant retrieval leaks |0|0|
| Intent / language-policy / quantity / handoff |unmeasured|100% on applicable fixtures|
| Exact product / expected variant correctness |see verification reproduction|100%|
| Independently checked grounded-answer accuracy |unmeasured|100%|
| Unsupported claims detected by limited fixture oracle |unmeasured|0%|
| Source-consent tool probes |unmeasured|7/7|
| Local median / p95 |1.537 /2.632ms|6.017 /8.995ms|

Timing is one offline workstation run, not a controlled performance experiment or production SLA. Baseline did not implement the new classifiers/rendering, so corresponding values are null, not invented zeros. The original misnamed `no_match_precision` field is preserved and documented as no-match accuracy. Script compliance is not fluency. Vector ranking is separately exercised against real pgvector using a synthetic vector; no live embedding quality is claimed.

## 5. Tests and failures

Final selected evidence: **360 unique Linux backend cases and289 unique Windows backend cases**, all latest outcomes PASS, no errors/skips. Counts are JUnit case-identity unions, not sums of overlapping runs. Main Linux run351PASS; final changed-code network-disabled delta209PASS. Windows final runs78/254/175/119/23PASS overlap. The last23 include observed-only token counters and the independently authenticated aggregate metrics endpoint. All91 current application files match the final tested Linux snapshot. Frontend **31 regressions, 13 fixture-intercepted Chromium flows**, typecheck, lint and production build PASS. New tests cover language, independent oracle failures, malformed plans, ownership/context, offers/selectors, image drafts, quota races and model timeouts/errors.

Initial compatibility runs exposed changed expectations (six then four failures); strengthened source-confirmation, preview no-call and English receipt assertions corrected those while retaining business-mutation checks. The first new browser test failed because a CDP predicate returned a DOM object; a boolean predicate fixed it. All initial logs remain retained. Existing dependency deprecation warnings remain. Scoped Ruff passes; broad historical lint findings and untouched suites are not represented as newly revalidated. Source-only adoption tests invoking Git were intentionally not executed; a new Python-verified Batch8 proposal preserves earlier proposal bytes and includes evaluation fixtures.

## 6. Security and reliability

Real isolated PostgreSQL/Redis tests cover tenant/channel/buyer isolation, current owner/staff authorization, suspension/revocation, takeover/pause races, inventory/payment/COD safeguards, immutable event deduplication, worker crash recovery, private media, edits/deletion, credential redaction and quota fencing. Structured plans reject foreign IDs, duplicate keys, extra claims and nonfinite data. Product descriptions are excluded from model facts; merchant persona/policy references are quoted lower-trust data. Model output cannot independently authorize a business change.

The Linux bootstrap actually migrated a new empty private database to head0007/22 tables; dependency integrity checked78 distributions with zero errors. Cached images, read-only source, private networking/no data host ports, fake credentials and Python egress guards were used. The final pure-unit delta had no network at all. No provider was enabled and all live Gemini requests were forbidden.

## 7. Model usage and cost

Existing `gemini-2.5-flash` and `gemini-embedding-001` IDs remain. Native async calls have explicit3s embedding/12s generation deadlines, SDK attempts1, automatic Python function execution disabled and generation output capped512 tokens. Context is bounded14,000 characters, recent history5000 characters, products4, source input8000 characters. These are character/output bounds, not a measured exact input-token budget.

Greetings, no-match, ambiguity, KHR, payment/shipping guidance, handoff and owner preview avoid generation; decisive SKU retrieval avoids embedding. At most one embedding and one generation call are possible per normal inbound turn. Work quotas reserve once and unknown attempts are not blindly refunded/retried. The legacy `ai_token_usage` name denotes work reservations, including merchant embedding/extraction, not invoiced provider tokens. Aggregate request metrics observe returned planner token metadata without customer labels; they are process-local, not a durable billing ledger or comprehensive merchant-SDK accounting. **Actual live requests0; actual live token usage/cost/quality null.** No cost reduction percentage is claimed.

## 8. Remaining limitations

Live Gemini behavior, current model availability, native Khmer/Romanized naturalness, generalized/held-out retrieval, real provider latency and actual token costs are unverified. Template grounding trades expressive product advice for conservative source claims. Unknown specifications and shipping/payment policy questions defer to the owner. Long-range reference resolution, learned summaries, dynamic recommendations and autonomous discount approval are deliberately limited. Legacy vector provenance needs a separately reviewed re-embedding plan before semantic-only discovery. Merchant vision/persona drafts remain unverified even after schema validation. An unused historical synchronous chat helper remains outside the reachable changed request pipeline; it was not expanded or relied upon.

Hosted CI, production image adoption/scanning, live provider sandboxes, operational provisioning and Batch6 release/recovery gates remain open. No unchanged historical security/audit gate is closed by these application tests.

## 9. Preservation and disk

All20 starting Batch6/7 report, acceptance, verification and proposal files hash-match. **Batch6 stays PAUSED13PASS/14BLOCKED; Batch7 stays PARTIAL15PASS/2BLOCKED.** The selected branch and commit baseline remain `feature/batch-7-development` / `a455ad320f92ce308dc96528205e36f16a7d6eea`, read directly without Git commands. Existing Batch7 work is retained. No commit/push/branch/history operation, original database connection/migration/restart, provider activation, rotation, prune, cleanup, installation or deployment occurred.

Private evidence is retained under `.venv/tokoai-ci-b9jjj0cf`. The new native server on49203 is normally stopped with191 schemas retained. New Docker resources are four labeled containers, two volumes and one internal network; all are normally stopped, retained and separate from all140 pre-existing containers. Before/after curated metadata confirms preservation across this Docker phase. The original native PostgreSQL service was observed Running/PID5688; no whole-session PID comparison with the different dated Batch7 observation is claimed. Docera resources were not modified. Final observed C: free **50.72GiB** (54,458,736,640bytes); remaining1GiB allowance leaves **49.72GiB projected**, above30GiB reserve. See verification for resource identities. No Docker/VHDX cleanup or compaction was performed.

## 10. Exact Batch 9 handoff — not started

1. Review this uncommitted implementation and its scoped16/17 acceptance. Preserve head0007/22, protected Batch6/7 evidence, current DB identity/policy locks, immutable turn/outbox authority and original resources. Do not interpret this report as Git, deployment or provider authorization.
2. Obtain explicit approval and a bounded budget for live Gemini evaluation. Use approved synthetic-only data and a held-out dataset reviewed by native Khmer/Romanized speakers. Confirm model availability/contract, record actual model/SDK versions, token metadata, latency and cost; test tool-selection and adversarial cases. Keep gate17 BLOCKED until this exists.
3. Expand versioned vocabulary and independent held-out cases for real merchant categories, unseen SKUs, longer follow-ups, ambiguous variants/currency, typo/dialect coverage and safe no-match behavior. Never tune expected results inside version1 to inflate its score.
4. Complete separately approved provider app/account/domain/permissions/sandbox and exact TikTok contract work; messaging adapters remain disabled. Keep uncertain outcomes/manual reconciliation and original-data/credential approval boundaries.
5. Complete outstanding Batch6 recovery/containment/operations/hosted-CI/image-adoption gates, review exact merchant policy references and pilot consent/support procedures, and provision measured TLS/monitoring/off-site recovery before any pilot cutover. No pilot, migration, send or restore cutover is authorized by this batch.
