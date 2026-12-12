# Product excellence V2 — 2026-12-01

Implemented and locally verified the V2 product improvements. **F2–F5 remain paused; this is not production approval.** Baseline remains `feature/batch-7-development` / `a455ad320f92ce308dc96528205e36f16a7d6eea`; no Git operations were performed. The [V1 report](product-excellence-report.md) and earlier evidence remain unchanged.

## Implemented

- **Conversational facts:** English/Khmer product replies use sentences, current prices and available choices. New replies omit unsolicited internal SKUs and exact stock counts; explicit requests can still obtain them. Machine product references stay separate from prose. Existing historical messages are preserved.
- **Continuity:** budget, color and size follow-ups retain the current product/category context. Natural catalog names and first/second-product references resolve through current tenant-scoped SQL; duplicate names and unclear selections clarify. Preview accepts 24 recent messages/16,000 characters. Database context selects 12 recent messages within 9,000 characters plus 12 short extractive snippets; summaries never authorize transactions.
- **Sales guidance:** comparisons present recorded differences without invented benefits; quantity words and price objections are recognized. Checkout guidance asks for missing choices instead of repeating known size/color/quantity. It cannot create an order or establish payment. Missing/general product categories no longer produce unrelated automatic alternatives.
- **Retrieval efficiency:** compile shipped language rules once without caching private text; use a narrower exact-SKU query; apply budget constraints before the 64-candidate window. Existing lexical/vector provenance, availability and ownership checks remain.
- **Shared interface:** quieter cobalt navigation, clearer typography, consistent controls/tables and compact metric strips across overview, analytics and payments. Dashboard links surface pending work. Inter, Kantumruy Pro and the existing brand palette remain.
- **Merchant workflows:** mobile catalog search and24-product pages, pagination above/below results, lazy private-image rendering, clearer settings/consultant labels, inbox filters/timestamps and larger controls. Hidden tabs skip polling; overlapping inbox fetches are prevented. Dashboard requests only five catalog rows; the existing product API now supports bounded `limit`/`offset` while preserving array responses and authorization.
- **Public entry pages:** homepage, login and registration now describe the development preview honestly. Unsupported customer counts, certification, instant bank verification, automatic carrier booking, native-fluency and multi-shop claims were removed. Homepage examples, plan prices and ROI/FX assumptions are explicitly illustrative; one shop per owner remains the policy.
- **Local development:** [one PowerShell command](../../scripts/dev/README.md) provisions a fresh isolated environment, checks health, prints the URL/private account path and supports session-specific shutdown. Its duplicate-webhook fixture now preserves identical bytes across clock boundaries. Application replay checks were not changed.

No new application model, migration, dependency or orchestration framework. Head remains `20261119_0007` /22 application tables. Tenant/session/policy/takeover, payment, reservation, immutable-turn/outbox and disabled-provider safeguards remain authoritative.

## Conversations and evaluation

| Situation | Before | V2 |
| --- | --- | --- |
| Price follow-up | `"សំពត់ផ្កាឈូក" [B9-LOOM-101]: $24.00 · មានស្តុក: 12 · ជម្រើសមានស្តុក: M Red` | `"សំពត់ផ្កាឈូក" តម្លៃ $24.00 បង។ នៅមានទំហំ M ពណ៌ក្រហម។` |
| Black shirts → under$15 → white → sizeL | Budget/attribute follow-ups lost the product context in the new development probe. | Retains the$15 budget and current White/L choice; returns the owned$12 shirt. |
| “I want two” after selecting White/L | Repeated product/variant clarification. | Notes the requested2 and asks for payment method, phone and delivery address; explicitly leaves the order uncreated. |
| “How much including delivery?” | Treated as a unit-price question in the first V2 run. | Gives the saved delivery reference/asks for confirmation; invents no delivery fee or total. |

Recorded full strings and source snapshots are in private evidence. These are deterministic presentation/context improvements, **not native Khmer fluency or live Gemini quality findings**.

- The unchanged 120-case corpus remains120/120 on the V2 evaluation snapshot: 80 development /40 frozen authored cases, with grounding/intent/retrieval assertions retained. Later focused deltas cover final checkout guidance and alternative guards. Corpus SHA-256 remains `667d75b99eaeb088820fe1287c746fed3196b0fc231f3f5b67dcdcc2b74791ab`.
- A separate 12-step development workload on actual scoped PostgreSQL improved **8/12 →12/12**. It includes budget/variant continuity, natural names, comparison, complaint, unknown product and delivery boundaries. It is an authored development probe, not an unseen intelligence score.
- A 600-row catalog workload verifies bounded rendering and a separate PostgreSQL regression proves budget filtering before the candidate window. That regression fails on the explicitly pinned baseline module and passes on current code.
- Final current-code business rehearsal: **55 PASS records /0 FAIL across five fictional merchants**, using real PG/Redis/durable worker code with external transports alone mocked. The successful fresh launcher also completed the existing 356 workflow records /90 pilot cases. These are distinct evidence groups, not additive quality scores.

### Bounded live review preparation

[`live_eval.py`](../../scripts/ai_quality/live_eval.py) defaults to **dry-run/zero requests**. Eight [reserved review scenarios](../../scripts/ai_quality/live_scenarios_v2.json) use catalog data separate from development fixtures, with qualitative review criteria and no tuned response goldens. They are not independently human-authored/native-reviewed; that external review remains required.

Live execution requires `--live`, an explicit approval JSON bound to the dataset hash, approved model, request/input/output/thinking limits, owner-verified token prices, estimated spending cap, timeout/rate limits and a dedicated `TOKOAI_EVAL_GEMINI_API_KEY`. It reserves the full estimated allowance before each request, writes exclusive private evidence, disables retries, redacts credentials and stops on uncertain outcomes or observed cap violations. Native async SDK lifecycle follows the [Google GenAI SDK](https://googleapis.github.io/python-genai/). Model compatibility/pricing and provider token accounting still need verification before approval.

This runner reviews raw model presentation on fixed synthetic facts; it does not enable free-prose generation or business actions in the application. Naturalness, reasoning, multilingual sales effectiveness, actual tokens/cost and live end-to-end model performance remain **unmeasured**. No paid request was made.

## Performance

Back-to-back measurements use the same owned database/catalog, five warmups and 30 samples per workload, with heavy builds/tests/browser matrices finished:

| Local workload | Baseline median /p95 | V2 median /p95 |
| --- | ---: | ---: |
| Exact-SKU retrieval/render | 5.405 /6.329ms | **3.059 /3.586ms** |
| Bounded follow-up retrieval/render | 6.328 /7.254ms | **4.607 /5.406ms** |
| Full120-case single-run sample | 5.794 /17.480ms | 6.163 /10.189ms |

The full-corpus median increased slightly; earlier runs under concurrent work also varied. The paired lookup samples support the narrower optimization, not universal speed or production capacity claims. Simple factual replies continue to avoid generation; that behavior already existed in V1. Live model latency/billing remains unknown. Catalog pagination currently bounds DOM rendering but still fetches the catalog for client filtering; large-scale server search remains work.

## Verification and actual screenshots

| Check | Result |
| --- | --- |
| Selected backend regressions | **438 unique latest PASS /0 final FAIL /0 SKIP**; module/test-name union across main, focused deltas and clock regression, without summing overlap. |
| Frontend | Full typecheck/lint/33 regressions PASS; final scoped lint and build/type validation PASS. No suppression added. |
| Actual-API browser | **19 workflows PASS**:13 existing merchant flows plus 6 product flows, including a seven-question conversation beyond the old history window, unchanged order count, exact variant edits, mobile pages/search, order outage/retry and tenant/staff/session isolation. |
| Fixture browser | **13 PASS**, separately counted from actual-service flows. |
| Responsive/visual |14 merchant routes ×360/390/768/1024/1440/1920 =84 final captures; public home/login/register add18 captures at the same widths with API offline. No global overflow/runtime faults. Representative captures of every route were visually inspected; public onboarding shares the reviewed merchant onboarding component and actual signup coverage. Mobile is browser emulation, not physical-device certification. |
| One-command startup/shutdown | Fresh health checks, actual browser login/dashboard and documented session stop PASS; owned Node tree/relay/data services closed, data retained. |

Before/after actual captures:

- Overview: [before](../../.venv/tokoai-ci-62xm7mhs/browser-final-matrix/dashboard-1440.png) · [after desktop](../../.venv/tokoai-ci-tc0qfn47/browser-final-matrix/dashboard-1440.png) · [after mobile](../../.venv/tokoai-ci-tc0qfn47/browser-final-matrix/dashboard-390.png)
- Inbox: [before](../../.venv/tokoai-ci-62xm7mhs/browser-final-matrix/inbox-1440.png) · [after](../../.venv/tokoai-ci-tc0qfn47/browser-final-matrix/inbox-1440.png)
- Payments: [before mobile](../../.venv/tokoai-ci-62xm7mhs/browser-final-matrix/payments-390.png) · [after mobile](../../.venv/tokoai-ci-tc0qfn47/browser-final-matrix/payments-390.png)
- Actual conversation: [desktop](../../.venv/tokoai-ci-tc0qfn47/browser-v2/v2-natural-conversation-desktop.png) · [mobile](../../.venv/tokoai-ci-tc0qfn47/browser-v2/v2-natural-conversation-mobile.png); [mobile catalog pages](../../.venv/tokoai-ci-tc0qfn47/browser-v2/v2-catalog-page-mobile.png); [one-command demo login](../../.venv/tokoai-ci-tc0qfn47/owner-launcher-browser/owner-launcher-desktop.png).
- Public home: [before](../../.venv/tokoai-ci-tc0qfn47/browser-public-entry/entry-home-1440.png) · [after](../../.venv/tokoai-ci-tc0qfn47/browser-public-final/entry-home-1440.png); [login mobile](../../.venv/tokoai-ci-tc0qfn47/browser-public-final/entry-login-390.png). These are frontend-only checks with the API offline, not additional service workflows.

Private consolidated [evidence and hashes](../../.venv/tokoai-ci-tc0qfn47/product-v2-evidence.json) identify exact sources, runs and captures. Prior failures remain: old context-bound assertion, obsolete preview-copy fixture assertion, stale compiled-endpoint baseline attempt, an invalid pytest baseline import probe, launcher relay caller refusal, and duplicate fixture timestamps crossing a second. The latter was fixed in the test producer; no uncertain business action was replayed against a retained environment. The final selected checks pass. Existing SQLAlchemy UTC deprecation warnings remain. The one-time detector found two selected-tab underline false positives and the explicitly required Inter font; no rule was suppressed. Admin screenshots establish owner denial, not administrator operations.

## Remaining product priorities

1. **High:** separately approved live model evaluation and qualified Khmer merchant review, including an independently authored unseen set. Current presentation is rule-based; broad emotional/objection handling and open-ended reasoning are not established.
2. **High:** broader multi-product/topic-return/long-history cases and natural end-to-end checkout. Existing explicit source-confirmation requirements still govern real orders; preview never executes them. Verified provider sandbox work remains separate; all live providers stay disabled.
3. **Medium:** server-side catalog search/pagination, larger workloads and merchant usability feedback. Context is bounded/extractive; complex cross-product constraints can still require clarification.
4. **Medium:** refine inherited dense consultant/inbox details and compact public-home CTA targets. The compact inbox submit control needs a clearer visible icon/label despite passing its accessible-name/save-action checks. The public homepage retains its earlier warm marketing layout; its correction pass addresses truthful copy, not a full visual redesign. Demo startup exercises the full synthetic pilot; some products deliberately finish out of stock and can be edited through the reviewed catalog workflow.

No known critical functional regression remains in the selected verified workflows. Full-repository checks, hosted CI, production packaging/operations and native/live quality are not certified. Existing release requirements remain deferred and historical source manifests are not current product attestations.

## Files and local use

34 existing source files changed: `app/agent/{context,grounding,language,retrieval}.py`; `app/api/v1/{products,settings}.py`; frontend shared shell/design-system/preview/image components, globals, dashboard/layout/analytics/consultant/inbox/catalog/orders/payments/settings, public home/login/register copy and both browser harnesses; `scripts/ai_quality/{evaluate,product_eval}.py`, `scripts/ci/synthetic.py` (development source/JSON allowlist only), `scripts/pilot/{common,execute}.py`; three existing AI/product regression modules. Exact paths/hashes are in consolidated evidence.

New support/source files: `scripts/ai_quality/{conversation_eval.py,live_eval.py,live_scenarios_v2.json}`; `scripts/dev/{start.ps1,local.py,README.md}`; `tests/{test_product_v2.py,test_local_preview.py,test_pilot_webhook_clock.py}`. This report and four project-context pointers document the final state.

From repository-root PowerShell:

```powershell
.\scripts\dev\start.ps1
```

Keep the terminal open. Use the printed login URL and open its **private synthetic account file locally**; never share it. Try Test assistant, catalog editing, Inbox and Orders. The launcher needs Docker Desktop, cached pinned dependencies/images, an unused port 3100 and 8GiB forecast plus 30GiB projected reserve. It uses `next dev`, avoiding a production rebuild for each new API port. No application build/pull/dependency installation is requested; the existing build-history preflight can wake/bootstrap its independent BuildKit helper/image.

Stop with Ctrl+C, or `.\scripts\dev\start.ps1 -Stop -Session "<printed private session path>"`. Only the validated owned preview/session is operated; all volumes/evidence remain. Dry-run model preparation: `.\.venv\Scripts\python.exe -B -m scripts.ai_quality.live_eval`.

Final preservation: **173/173 prior curated container records match; all prior image/volume/network identities and 54 protected artifacts remain.** No new image or unlabeled helper/network replacement was observed during V2; the pre-existing BuildKit helper remains unchanged. All 18 new owned containers are stopped/restart=no; eight volumes/four internal networks and all failed attempts are retained. Preview/relay ports are closed. Git HEAD/ref/index, models, migrations and dependency locks match their baseline. No original/Docera/data/live/payment/deployment/cleanup operation was performed. Closing C: **44.145GiB free /43.145GiB projected** after a further 1GiB allowance, above 30GiB. No cleanup or compaction was used.
