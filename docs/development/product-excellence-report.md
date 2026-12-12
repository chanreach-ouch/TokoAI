# Product excellence implementation — 2026-12-01

Implemented and locally verified product improvements. **F2–F5 remain paused; production remains NO-GO.** This report supersedes the prior infrastructure resume point, without changing historical release gates. Baseline: owner-selected `feature/batch-7-development`, commit `a455ad320f92ce308dc96528205e36f16a7d6eea`; no Git command or operation was performed.

## Completed priorities

- [x] AI: resolve bounded product follow-ups, corrections and topic changes against authorized catalog data; improve price/delivery/cancellation intent recognition.
- [x] AI: use saved assistant identity, hours, returns and exact FAQ answers; avoid model calls for deterministic factual replies.
- [x] UX: replace independent preview questions with a useful multi-turn assistant playground; improve mobile navigation, focus, dialogs and layout.
- [x] Functionality: add reviewed product/variant inventory editing; repair order loading and honest failure/retry states; remove unsupported exchange-rate displays.
- [x] Verification: exercise five fictional merchants with actual PostgreSQL, Redis, worker, API and browser; retain baseline, failures and final evidence.

Three bounded review stages covered the baseline, implemented changes and final repairs. No theme redesign, new dependency, application model, migration or duplicate commerce pipeline was introduced. Head remains `20261119_0007` /22 application tables.

## Meaningful changes

**Intelligence.** Follow-up price/size/color/quantity questions can reference the latest unambiguous catalog SKU. Explicit new products override older context; ambiguous or unknown references clarify instead of silently choosing another product. Customer corrections are interpreted without turning conversation text into checkout/payment authority. Existing tenant, variant, stock, policy, takeover and durable-action guards remain authoritative. Khmer/Romanized aliases and concise factual responses improve the evaluated cases; this is bounded catalog memory, not unrestricted semantic memory.

Saved assistant name, opening hours and return information use existing preferences storage. Exact, unambiguous saved FAQs are quoted as merchant information; payment/order/injection/handoff requests cannot use this shortcut. Price, availability, hours and returns do not need generation. No private response cache is shared across tenants.

**Merchant experience.** The playground uses saved settings/catalog, supports up to eight history turns/5,000 characters, clears safely during in-flight requests and shows read-only/no-live-model limits. Caller history is accepted only for preview and cannot persist messages or authorize business actions. Existing AI-pause restrictions remain enforced. Settings controls now receive their keyboard/radio props, and failures preserve drafts.

The mobile More dialog exposes previously hard-to-reach pages. Sidebar labels use merchant language; short-height scrolling, minimum content widths, focus indicators, reduced motion and readable placeholders improve the existing cobalt/light shell. Inter and Kantumruy Pro remain. Inbox polling no longer repeatedly opens the first conversation on mobile. The inert global search control was removed; administrative access denial is explicit.

**Working commerce.** Product editing uses the existing authorized PATCH with reviewed price/stock and `expected_stock` conflict protection. Existing variant identities remain fixed; exact variant quantities are editable, and adding variants to an existing nonvariant product requires zero confirmed stock. Errors do not produce optimistic inventory success. Product deletion requires confirmation. Onboarding no longer presents unknown price/stock as reviewed zero values.

Orders now request the canonical `/orders/` route and distinguish transport failure from an empty ledger, with a working retry. Orders/consultant stop displaying hardcoded USD-to-KHR estimates; the legacy API field remains unchanged. Existing reporting/payment provenance remains authoritative.

**Provider preparation.** A selector accepts only explicit `httpx.MockTransport` for fixture dispatch; absent or real transports still return `DisabledAdapter`. No live adapter, activation flag or outbound integration was enabled. Saved/accepted still does not mean delivered.

## AI evidence and before/after examples

The fixed [120-case corpus](../../tests/fixtures/ai_quality/product-v2.json) spans24 scenario families across clothing, accessories, skincare, grocery and footwear:80 development cases and40 frozen authored cases. Both valid runs use the same corpus/evaluator and synthetic stock fixture. SHA-256: `667d75b99eaeb088820fe1287c746fed3196b0fc231f3f5b67dcdcc2b74791ab`.

| Measured local check | Before | Final |
| --- | ---: | ---: |
| Cases satisfying all assertions | 84/120 | 120/120 |
| Development / frozen authored | 56/80;28/40 | 80/80;40/40 |
| Intent assertions | 99/120 | 120/120 |
| Retrieval assertions | 85/120 | 120/120 |
| Grounding assertions | 120/120 | 120/120 |
| Appropriate clarification assertions | 30/30 | 30/30 |

These are authored deterministic regression results on actual scoped PG context/retrieval/rendering, not an independently unseen benchmark or an overall quality score. Conciseness/no-false-payment-or-delivery assertions pass120/120 in both runs. Live Gemini, native Khmer fluency, real token consumption/cost and open-ended task success remain unmeasured.

Recorded examples below share prior assistant context: `Lotus silk sampot [B9-LOOM-101]: $24.00`.

| Customer follow-up | Before | After |
| --- | --- | --- |
| `price?` | “Which product or exact SKU would you like? Please confirm the size, color or quantity.” | “Lotus silk sampot” [B9-LOOM-101]: $24.00 · available:12 · Available variants:M Red |
| `size M?` | Same unnecessary product clarification | Same exact product/price; confirms available M Red variant and stock12 |
| `តម្លៃប៉ុន្មាន?` | `បងចង់បានទំនិញ ឬ SKU មួយណាដែរ? ជួយបញ្ជាក់ទំហំ ពណ៌ ឬចំនួនបន្តិចណាបង។` | `"សំពត់ផ្កាឈូក" [B9-LOOM-101]: $24.00 · មានស្តុក: 12 · ជម្រើសមានស្តុក: M Red` |

Exact strings/history are retained in the consolidated evidence. Language preference can override output language; no native-speaker assessment is implied.

## Performance

| Comparable local measurement | Before | Final |
| --- | ---: | ---: |
| Same120-case retrieval/render median | 9.852ms | 13.061ms |
| Same120-case retrieval/render p95 | 21.241ms | 22.359ms |
| Five guarded RAG price requests: mocked generation calls | 5 | 0 |
| Those five RAG requests: local median | 54.739ms | 41.429ms |

The broader final run was slightly slower with added context processing; there is no claim of universal acceleration. The price probe used real policy/DB/RAG with only the SDK stubbed. It establishes avoided model invocation, not real Gemini latency, token or billing savings. These are single local samples, not controlled production capacity benchmarks. No migration/index was justified or applied.

## Verification and screenshots

| Check | Final result and scope |
| --- | --- |
| Selected backend regressions | **411 unique PASS;0 final failures/skips**. Latest test-name union of410 main and40 delta cases, not450; native121 overlaps. |
| Current five-merchant business rehearsal | **55 PASS records;0 FAIL**: real durable checkout, duplicate protection, exact reservations, synthetic owner payment attestations, cancellation/restock, takeover and reporting. External SDK/provider transports mocked. |
| Earlier fresh pilot setup |356 PASS records/90 reused pilot cases; separate from the new120-case evaluation. |
| Frontend | Typecheck, lint,33 regressions and production build PASS with retained pinned Node24.22.3/dependencies. Scoped Python Ruff PASS. |
| Actual-API browser |13 existing flows PASS serially, plus4 new product workflows PASS: preview continuity, variant edit, mobile navigation and loaded/error/retried orders. |
| Fixture browser |13 separate fixture flows PASS; not counted as actual-service flows. |
| Responsive route matrix |14 dashboard routes ×360/390/768/1024/1440/1920 =84 final captures; no global horizontal overflow or recorded runtime faults. Admin route proves owner denial, not administrator operations. |

Existing actual flows cover signup/onboarding, saved settings, catalog/errors, five-tenant views, orders/reporting, channels, inbox/takeover, staff/session isolation and help. Backend coverage includes authorization, tenant isolation, checkout/payment/fulfillment and Redis/worker durability. No selected final critical functional defect or protection regression was observed; the full repository, production and all real-provider paths are not certified.

Actual application screenshots:

- [Desktop assistant preview](../../.venv/tokoai-ci-62xm7mhs/browser-product2/product-preview-desktop.png) · [Mobile preview](../../.venv/tokoai-ci-62xm7mhs/browser-product2/product-preview-mobile.png)
- [Mobile variant editor](../../.venv/tokoai-ci-62xm7mhs/browser-product2/product-variant-editor-mobile.png) · [Mobile navigation](../../.venv/tokoai-ci-62xm7mhs/browser-product2/product-mobile-navigation.png)
- [Desktop orders](../../.venv/tokoai-ci-62xm7mhs/browser-product2/product-orders-loaded-desktop.png) · [Mobile orders](../../.venv/tokoai-ci-62xm7mhs/browser-product2/product-orders-mobile.png)

Full private evidence: [product-quality-evidence.json](../../.venv/tokoai-ci-62xm7mhs/product-quality-evidence.json). Baseline/final route captures are in `browser-baseline` / `browser-final-matrix` under that root. AI runs are `pilot/results/product-baseline2.json` / `product-final.json`; SDK probes `price-baseline2.json` / `price-current2.json`; current business records `current-journeys/summary.json`. Frontend receipts are `frontend-final2-gates.json`; backend union `unique-regression-results.json`; final actual-browser receipt `browser-actual-serial-gate.json`. Private merchant credential files must remain private.

Earlier failed attempts remain retained: invalid depleted-stock/Unicode corpus run (excluded), two tests assuming price invoked generation (moved to model-bearing discovery with a separate no-SDK price test), lint/interaction issues repaired, and unconfirmed CDP prefetch cancellations. Strict cancellation checks remain; the final13-flow serial run passes. The main remote410-case suite completed its JUnit despite the host command timing out at300 seconds. Two visual detector warnings identify selected-tab underlines, not decorative accent cards; no rule was suppressed.

## Preservation and remaining priorities

All167 starting curated container metadata records and53 prior protected development artifacts match. All prior image IDs/volume names remain; original TokoAI resources remain stopped and the named `tokoai_default` network is unchanged. Git HEAD/ref/index, application models/migrations and dependency locks are unchanged. No original data/Docera operation, live provider/model/payment, deployment, cleanup, firewall or WSL configuration change was performed.

**Host-side limitation:** the existing allocation preflight invoked build-history inspection and automatically bootstrapped `/buildx_buildkit_desktop-linux`. Its image was absent from the initial inventory; provenance/download behavior is not established. Application execution used verified cached runtime images, without an explicit application image build/pull. Docker's built-in `bridge` changed ID during this lifecycle; whole-host network identity therefore does not match. No explicit original/network removal was issued; precise causal attribution is unverified. The unlabeled helper was left unmodified. This does not resolve the older unidentified missing network or B6-14/B10-17.

All five newly owned product containers are stopped/exit0/restart=no; two new volumes, one internal network and all evidence are retained. Preview/relay ports are closed. Closing measured C: free41.657GiB; after a further1GiB allowance, projected40.657GiB exceeds the30GiB reserve. Exact bytes/identities are in `preservation-final.json` and consolidated evidence.

Prioritized remaining product work:

1. **High:** separately approved, capped live Gemini evaluation and qualified Khmer merchant review, with an independently authored unseen set. Fluency, open-ended quality and actual cost remain unknown.
2. **High:** verified provider contracts/credentials and sandbox work before real customer messaging. Selection preparation is mock-only; providers remain disabled.
3. **Medium:** measure large catalogs, longer conversations, server pagination and high-volume browser/API performance before capacity claims. Current context is deliberately bounded; budget/comparison/discovery behavior beyond evaluated cases needs broader assessment.
4. **Medium:** real merchant usability feedback; finish separately scoped support/export/deletion requirements. Legacy KHR API estimates are still present internally, although removed from these operational displays.

Infrastructure commissioning, credentials/recovery, hosted CI/adoption, TLS/monitoring/off-site/PITR, consent/privacy ownership and formal release approval remain deferred. Historical release source manifests describe earlier code and are stale after this authorized product change; they were preserved, not regenerated or used to close a gate.

## Changed files

Modified source (26):

```text
app/agent/{context,grounding,language,preferences,rag,retrieval,workflows}.py
app/api/v1/settings.py
app/services/provider_dispatch.py
frontend/src/app/globals.css
frontend/src/app/dashboard/layout.tsx
frontend/src/app/dashboard/{admin,ai-setup,consultant,inbox,knowledge-base,orders,settings}/page.tsx
frontend/src/components/{MerchantOnboarding,MobileBottomNav,Sidebar,Topbar}.tsx
frontend/src/components/ui/design-system.tsx
frontend/tests/{browser-smoke,pilot-browser}.cjs
tests/test_ai_quality_postgres.py
```

New source (6): `frontend/src/components/AssistantPreview.tsx`, `ProductEditor.tsx`; `tests/test_product_intelligence.py`, `test_product_intelligence_postgres.py`, `tests/fixtures/ai_quality/product-v2.json`; `scripts/ai_quality/product_eval.py`. Documentation: this report plus `CURRENT_STATE.md`, `CONTEXT_INDEX.md`, `AI_AGENT_WORKFLOW.md` and `CODEBASE_MAP.md`. Exact paths/hashes are in the consolidated evidence. No older report or acceptance was overwritten.

## Owner: run the improved application locally

The reviewed environment is stopped. For a new isolated rehearsal, use Docker Desktop, retained dependencies/images and enough space for the harness's8GiB forecast plus30GiB reserve. The existing build-history preflight may wake its BuildKit helper as described above. These commands create **fresh synthetic resources**, never resume the retained evidence database. Run from the repository in PowerShell; keep the printed private path:

```powershell
$python = Join-Path (Get-Location) '.venv\Scripts\python.exe'
$previewRoot = & $python -B -c "import sys;sys.path.insert(0,'scripts/ci');from synthetic import private_directory;print(private_directory())"
$previewRoot
& $python -B -m scripts.pilot.runtime --root "$previewRoot\pilot" --keep-running
# Continue only if provisioning/checks succeeded:
& $python -B -m scripts.pilot.runtime --http-api "$previewRoot\pilot\state.json"
& $python -B -m scripts.pilot.http_proxy --state "$previewRoot\pilot\state.json" --stop-file "$previewRoot\pilot\relay-stop-owner" --attempt 1
```

Leave that terminal serving the loopback relay. In another repository-root terminal, set `$previewRoot` to the printed path, then:

```powershell
$state = Get-Content "$previewRoot\pilot\state.json" -Raw | ConvertFrom-Json
$env:NEXT_PUBLIC_API_URL = "http://127.0.0.1:$($state.http_port)/api/v1"
$env:NEXT_TELEMETRY_DISABLED = '1'
$nodeDir = Join-Path (Get-Location) '.venv\node-v24.22.3-isolated-64a3a7613c29\node-v24.22.3-win-x64'
$env:PATH = "$nodeDir;$env:PATH"
# Port3100 must be unused; choose another free loopback port if necessary.
Set-Location frontend
npm.cmd run build
if ($LASTEXITCODE -eq 0) { npm.cmd run start -- --hostname 127.0.0.1 --port 3100 }
```

Open `http://127.0.0.1:3100/login`. Read only the fresh synthetic accounts locally from `$previewRoot\pilot\results\pilot\merchant-state-private.json`; do not publish that file. Try Test assistant with a catalog SKU followed by `price?`/`size M?`, edit variant quantities, open More on mobile, and review orders. Preview history does not create real orders or messages; all providers remain disabled.

To stop: Ctrl+C the frontend; from repository root set `$python` as above and `$previewRoot` to that same new path, create only its relay marker with `Set-Content "$previewRoot\pilot\relay-stop-owner" 'stop'`, then run `& $python -B -m scripts.pilot.runtime --stop "$previewRoot\pilot\state.json"`. Retain resources/evidence; do not prune or operate originals.
