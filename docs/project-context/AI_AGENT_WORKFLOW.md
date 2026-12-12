# AI agent workflow

## Product V2 presentation, preferences and evaluation — 2026-12-01

`grounding.py` presents current owned catalog facts as English/Khmer sentences, with machine `Reply.product_ids` separate from buyer prose; unsolicited SKU/exact stock stays hidden. Checkout guidance uses interpreted known choices to ask for missing information, but only existing trusted tool/source/policy services can transact. Model planning remains structured, not arbitrary factual prose. History is not rewritten.

`context.py` carries bounded budget/color/size and catalog references; natural full names/ordinal selections resolve in owner-scoped current SQL, never through historical claimed prices. Duplicate names clarify. Preview24 messages/16k characters is untrusted/nonpersistent/read-only. DB context12 recent messages/9k characters plus12 short extracts keeps tenant/channel/buyer and draft/deletion/status fences; older text has no transaction authority. Public-rule compilation in `language.py` never caches private messages. `retrieval.py` narrows exact SKU queries, filters budgets before64 candidates and refuses automatic alternatives for missing/general taxonomy.

Fixed120-case authored regression still passes on its V2 snapshot; separate12-step development probe8→12 PASS and final targeted guards/19 actual browser flows verify later changes. These do not establish native fluency or live model intelligence. `scripts/ai_quality/live_eval.py` defaults to no SDK/no request; explicit exact-dataset approval/model/prices/caps/dedicated evaluation key are required for live use. Its eight reserved synthetic review scenarios are separate from development catalogs, unscored and awaiting independent/native review; runner output is raw-model review material, not production free-prose adoption. [V2 report](../development/product-excellence-v2-report.md) records source provenance, measurements, limitations and failed attempts. F2–F5 remain paused.

## Product context and deterministic replies — 2026-12-01

`context.contextual_query` resolves bounded price/variant/quantity follow-ups from the latest unambiguous catalog SKU; explicit new/unknown topics cannot fall back to an older product. Raw text is retained and customer dimensions are constraints, never checkout authority. Retrieval returns its interpreted query and preserves tenant/source/variant checks. Language aliases include price Romanized Khmer, delivery fees, hours/returns and cancellation-to-handoff. Grounded price/availability/hours/returns replies avoid generation; exact unique owner-scoped saved FAQ answers are quoted only outside sensitive business/injection/handoff intents.

Assistant identity/hours/return reference live in existing preferences JSON. Settings preview accepts validated eight-turn/5,000-character caller history only through the preview path: untrusted, nonpersistent, no business actions; AI pause still blocks preview. Normal RAG cannot accept caller-supplied history as authority. Existing trusted checkout, turn/outbox, policy/lock/session and current-stock/payment guards remain unchanged. `select_provider_adapter` permits fixture MockTransport only; every real/missing transport remains DisabledAdapter.

New `product-v2.json` corpus/evaluator compares actual scoped PG context/retrieval/rendering:84→120/120 assertions satisfied (80 development/40 frozen authored). It is not independently unseen, native-fluency or live Gemini evidence. Full corpus median9.852→13.061ms; guarded five-request price probe model stubs5→0/median54.739→41.429ms. Actual business completion is measured separately with the existing synthetic worker/pilot. [Product report](../development/product-excellence-report.md) identifies exact evidence, retained failures, limitations and next steps. F2–F5 stay paused.

## Batch 9 discovery and evaluation delta — 2026-11-20

Unknown longer Khmer catalog terms can reach lexical discovery; exact catalog-name matches take priority over broader synonyms. Partial English token scoring can reach the existing relevance threshold, and explicitly supplied unfamiliar colors remain constraints instead of being discarded. Tenant/source/budget/stock/variant checks remain authoritative; no model/prompt contract, tool authorization or provider activation changed. Fixed rendering clarifies unclear quantity instead of disclosing a retrieved candidate as a requested product.

New corpus `scripts/pilot/fixtures/v1.json` supplies90 independent authored pilot cases, with raw candidates and disclosed requested-product IDs recorded separately. [Per-case report](../development/batch9-scenario-results.json) preserves original70/90 baseline, five checker mistakes (retrospective75/90) and final90/90. Top4 complete retrieval31/40→40/40 excludes cases with no expected product. These are deterministic/source-oracle and mocked-planner results; live Gemini accuracy/tokens/cost and native Khmer fluency are unverified. No Batch8 fixture counts are reused. Real service checkout/takeover/payment/worker guards remain intact; uncertain delivery/effects require review. See [Batch9 scope](../development/batch9-report.md).

## Batch 8 current AI path — 2026-11-20

This section supersedes older RAG/prompt/model behavior below. Read [Batch8 report](../development/batch8-report.md) and [offline evaluation](../../scripts/ai_quality/README.md). Language rules and fixed templates are locally verified; live Gemini quality and native Khmer fluency are unverified. Providers remain disabled; no new schema/dependency/model ID.

`language.py` preserves original text and constructs bounded NFC/script-aware search representations, curated equivalents/explicit typo provenance, intent/quantity/variant/budget and ambiguity. No blind Romanized transliteration or KHR exchange rate. `context.py` loads only current tenant/channel/buyer nondeleted received/sent messages (24max, eight recent within5000 chars and short source-ID snippets). Caller memory, drafts, deleted and unverified sends are excluded. Extractive summaries have no payment/inventory authority.

`retrieval.py` resolves active shop/owner first, then lexical eligibility, exact SKU/duplicate checks, USD budget and actual available variants. Top4 results need lexical evidence; existing pgvector can add a small advisory rerank inside materialized tenant candidates, with finite768-vector validation and nested-transaction failure isolation. Legacy embedding provenance is unverified. No newest-unrelated-products fallback. Unavailable variants may expose separately labeled same-tenant alternatives, never substitution.

`rag.py` retains the existing durable automation entry point. A current fenced PolicyTicket is mandatory outside local owner preview. Handoff/bulk requests precede embedding/generation, and policy is checked around calls and before tools. The fixed system contract does not interpolate merchant text. Product descriptions, bargaining floors and unrelated CRM data are not facts; persona/policy references are quoted lower-trust fields. Context max14,000 characters, source8000, output512 tokens; embedding3s/generation12s, SDK attempts1, at most one generation, explicit function declarations and automatic function execution disabled. No implicit Python callable dispatch or second model rewrite after committed checkout.

`grounding.py` accepts only a bounded structured ReplyPlan with known product IDs and enum actions; rejects duplicate keys, extra claims/NaN/foreign IDs; renders Khmer/English templates from source snapshots. Free-form model prose cannot establish prices, discounts, specs, delivery, payment or tool success. Invalid plans use safe source rendering; provider timeouts/errors raise ModelUnavailable for existing durable uncertainty handling, never fake success. Unknown specifications/policies defer to the owner. Exact catalog snapshots are advisory; transaction services recheck current state.

`tools_contract.py` requires explicit current buyer order intent and source SKU/quantity/phone/address/payment/variant selectors before trusted Checkout. Offers must match a source amount and bargain intent. Current server action IDs, locks, sessions, inventory, amounts, reservations and outbox rules remain the business authority. `workflows.py` reads order_state only through an exact shop/channel/buyer join, never treats legacy PAID/shipping flags as evidence. Payment acknowledgments have no financial mutation; handoff pauses without promising a staff response.

`preferences.py` validates bounded nested `Shop.escalation_rules.ai_preferences`; this reuses the existing JSON field. Owner settings/persona/escalation writes recheck revocation and fence automation epochs. `ai_budget.py` atomically reserves merchant extraction/embedding work and rejects stale policy results; manual catalog writes can proceed without optional embedding when paused/exhausted. Vision returns descriptive drafts with null prices; persona failure preserves existing state. The historical work counter is not provider-token billing. Planner metrics are bounded process aggregates with actual returned metadata, no customer labels or prompt content; no comprehensive durable billing ledger is claimed.

The owner simulator is deterministic catalog/rules preview, one independent question at a time, saved preferences only, no embedding/model/quota/checkout/send. Do not reintroduce fake live labels, default image prices, automatic paid/slip confirmation or free shipping. Preserve original Khmer prompt bans, Inter/Kantumruy and existing merchant shell.

## Batch 6 operational evidence - 2026-11-10

Buyer agent checkpoints/tools/policy/session/tenant/payment/stock/fulfillment logic is unchanged. A real ARQ worker was killed after the PostgreSQL generation checkpoint, using a test-only generator that never calls a model/provider. Expired-lease recovery requires owner review/takeover and does not generate or replay business actions. Redis AOF restart and atomic limiter/debounce checks pass; PostgreSQL still owns completion. Worker startup validates schema/head, emits sanitized JSON and uses a >300-second drain period; pool shutdown is async.

The existing Gemini helper now reads centralized secret-file-capable settings; raw provider exception prints were removed. This does not fix historical synchronous embedding/persona SDK paths or prove live model readiness. Current worker heartbeat/metrics support the single Compose worker, not fleet health. [Provider readiness](PROVIDER_READINESS.md) keeps distinct TikTok API product families and missing bank/carrier contracts explicit; no adapter was enabled. On restoration/cutover keep AI paused while reconciling uncertain generation/business/submission outcomes. See [OPERATIONS_RUNBOOK.md](OPERATIONS_RUNBOOK.md) and [BATCH_6_REPORT.md](BATCH_6_REPORT.md).

## Batch 5 reporting truth (2026-11-10)

Buyer-agent generation/tool/send/lease/session/tenant/trust/takeover guards are unchanged. Native Google GenAI remains; no orchestration framework or provider is enabled. Exact stock, payment and manual fulfillment services remain the authority. Head 0006 is unchanged.

Merchant BI and consultant tools now reuse services/merchant_reporting.py: only exact owner-attested receipt evidence is funds received. AI-assisted checkout requires Order.action_key=turn:<UUID hex> plus a matching generated AUTOPILOT InboundTurn in the same shop/channel/buyer identity. Unknown provenance stays unattributed; accepted/saved/delivered are never inferred. Receipt dates, not order creation dates, group funds. Missing historical cost/drop-off evidence remains NULL; tool/model failures return an unavailable response rather than pretending analysis succeeded.

New products without an explicit cost no longer receive a fabricated 55% cost. Existing defaults are retained and catalog margin is labeled an estimate; historical P&L remains unavailable. No prompt can turn these reports into payment verification. Onboarding's fabricated sale animation and the live inbox's unsigned sample injection controls are removed. The separate simulator keeps prior no-trusted-action/no-checkout safeguards. Report and regression evidence: [BATCH_5_REPORT.md](BATCH_5_REPORT.md).

## Batch 4 C/D operational boundary (2026-11-10)

AI sales tools still cannot book parcels, verify payment or collect COD. Keep all A10 turn/run/lease/quota/policy and outbox guards; direct messaging and courier calls remain disabled. Current staff perform explicit manual logistics through the fulfillment service. Only a current owner can attest actual received full USD COD funds after delivery; delivery text/status alone has no financial authority.

Preparation, handover, delivery, failure and collection have distinct durable receipts. Unknown booking/parcel outcomes require reconciliation and cannot trigger automatic rebooking, stock release or collection. No model response or trust mode can bypass these checks. New order_state is independent of compatibility status; legacy shipping/payment assertions remain unverified.

Frontend build recovery preserves ProductImage and per-session idempotent manual replies. A built standalone browser test double-clicks a saved reply, verifies disabled-delivery copy and header-authenticated image blobs, and keeps COD unpaid through handover/delivery until explicit receipt. All provider responses in these tests are fixtures. Supported dependency migration and official integration contracts remain launch work; [BATCH_4_REPORT.md](BATCH_4_REPORT.md).


## Batch 4 Sub-batch B - durable generation and sending (2026-11-09)

Inbound messages are persisted exactly once through tenant/channel/buyer-qualified event identities, then assigned to immutable durable turns. Per-buyer PostgreSQL advisory locks serialize processing; Redis is a wake-up hint. Each turn has a stable action_id (turn:<UUID hex>), run claim, five-minute lease, quota reservation and policy capture. PolicyTicket carries the turn/run fence into RAG/tools and transactional mutations. An expired/replaced turn cannot mutate inventory or queue a reply.

Incoming history/CRM commits before policy decisions, but pause/takeover/suspension still prevents STT/model/tool execution. Quota is reserved once before STT. A generation_started checkpoint commits before generation; interruption afterwards is review_required and pauses AI instead of re-running sales actions. Pre-generation failures retry the same immutable batch at most five times with backoff. Legacy raw jobs have unknown historical effects and enter review without model/tool execution. Separate media-bearing events are kept in separate turns rather than silently dropping later media. Transcripts update only their own incoming message.

CAUTIOUS remains draft-only; BALANCED queues only an exact unique current stored FAQ, otherwise drafts; AUTOPILOT uses existing validated sales tools. finish atomically persists draft/outbox and turn completion. No send occurs inside it. Dispatcher independently revalidates tenant, current account/shop/membership/session, policy epochs, takeover and stored FAQ before adapter invocation. Unknown submission outcomes pause for owner review, never automatic resend. Production has only DisabledAdapter; owner review does not assert delivery. Buyer memory excludes drafts, pending, failed and legacy-unverified submissions.

No trust mode can verify bank funds, bypass stock/tenant checks or automatically book a courier. See [BATCH_4_REPORT.md](BATCH_4_REPORT.md); provider contract, pre-ledger reconciliation and production latency/operations remain unverified.

## Batch 4 Sub-batch A - persistence guarantees (2026-11-09)

**A10 approval boundary:** the official TikTok send acknowledgment/idempotency contract could not be verified with the available public documentation. The user's Batch 4 rule requires approval before proceeding: choose a provider-disabled/mock-tested outbox or provide a readable verified official contract. A07 is complete; no A10 sender behavior was changed. See BATCH_4_REPORT.md for evidence and the precise resume point.

Buyer automation, trust modes, pause/takeover epochs, session authorization and deterministic tool gates from batches 1-3 are preserved. Schema head 0004 now provides the complete tables/columns they require on a real fresh installation.

Checkout binds integer User to the exact UUID Customer selected by shop/channel/platform. The database also rejects cross-shop order/user and payment/order links, conversation owner/shop contamination and foreign-owner bargain-product references. Legacy unknown channels remain NULL; no CRM join may infer identity from phone/name or cast a UUID into an order user integer. Manual settlement validates any existing explicit CRM link before crediting LTV.

RAG/worker processing and sender behavior were not changed in Sub-batch A. A10 outbox/retry/recovery, provider-supported acknowledgment semantics and A13 shipping/COD behavior still require implementation; no new delivery guarantee is implied. Read [BATCH_4_REPORT.md](BATCH_4_REPORT.md) before continuing with Sub-batch B.

## Batch 3 execution policy ? authoritative (2026-11-09)

The policy below supersedes the older worker chronology and safeguard gaps described later. Native Gemini/FastAPI/PostgreSQL/Redis remains unchanged. See [BATCH_3_REPORT.md](BATCH_3_REPORT.md).

| Mode/state | Generation and allowed effects |
|---|---|
| AI paused, takeover, inactive seller/shop, invalid membership/channel | Stop before STT or sales generation/tools/send; in-flight results are discarded after current-policy recheck |
| CAUTIOUS | Generate text drafts with no tool declarations or automatic sends |
| BALANCED | Exact normalized current unique stored FAQ match may submit its stored answer without LLM; other inputs generate text drafts without tools |
| AUTOPILOT | Existing validated sales tools; deterministic checkout enforces SKU/quantity/stock/action/policy; receipt acknowledgment is evidence only; negotiation records an unapproved offer; escalation stops generation |

Inbound TikTok payloads are processed only through the signed channel/page binding. Redis dedup keys include channel/page/buyer/event and SET NX EX is atomic; debounce is channel-qualified. Worker stores tenant/channel incoming history/CRM, obtains PolicyTicket (owner+conversation epochs/mode/identity), handles escalation, reserves quota under locks before STT, transcribes approved remote media, and rechecks policy. Exact FAQs are revalidated before send; generated turns check again before tools/final generation and finish. RAG buyer memory excludes drafts and failed sends. Product query embedding now uses the async SDK.

services/automation.py centralizes policy/check/take_over/record_bargain/finish. Checkout revalidates the ticket inside its existing inventory transaction. Actual outbound submission and takeover/pause/suspension share owner -> shop -> conversation locks. Once takeover is acknowledged/committed, an older turn cannot start another send or mutate through an old ticket, including pause/resume and mode round trips. A model/provider request submitted before takeover cannot be recalled; later results are rejected. TikTok send has a ten-second total deadline and no global development token fallback. submitted means HTTP transport submission, not delivered or independently verified provider acceptance.

Persisted drafts may be reviewed/edited and explicitly sent through the authorized manual reply path, which takes over the conversation. This is text review only: no unimplemented order/discount/payment/logistics approval authority is implied. The UI no longer invents draft text. Merchant-driven catalog/persona/consultant requests remain separately authenticated manual workflows; trust modes govern buyer automation, not financial authority.

Unsafe historical follow-up cron functions are disabled until channel-qualified order association, approval/expiry and a durable once-only send ledger exist. Unverified social-comment ingress returns 503. Unsupported channels never use the TikTok sender. A10 dedup crash recovery, retry/delivery guarantees and provider-contract validation remain open.

## Batch 2 checkout/media update

The former inline order mutation/fuzzy fallback has been removed. Checkout is a validated Checkout model plus services/orders.py transaction. Tool schema requires phone/address/city; exact parent SKU and optional sub-SKU/size/color select one variant. Other option dimensions are supported by the service's variant_options mapping. Parent and selected variant stock are checked/decremented together. Currency/fees use Decimal and a known city matrix; no generic Province/default Phnom Penh substitution.

Only a server-derived action_id from the worker can authorize an automated checkout attempt. Same request/action returns the original order; changed details and cancelled actions reject. No simulator action ID is fabricated. Current AUTOPILOT, active owner, one shop and unpaused conversation are required before mutation. This does not implement a complete draft approval system or pre-STT pause enforcement.

Unvalidated negotiation state cannot authorize a discounted checkout: price mismatches or a pending below-list negotiation require merchant review. Tenant QR identity is passed explicitly; fabricated QR fallback is removed. CRC/TLV byte lengths are tested, not bank acceptance or image delivery.

Receipt safety from batch 1 is unchanged. Neither receipt calls nor the simulator can settle payments. Checkout failure returns a deterministic Khmer non-success response without allowing another generation to claim tool success. General generated text quality, multi-tool orchestration, retrieval, quotas and long-term retention still need evaluation.

Updated 2026-11-09 after Phase 1 batch 2; baseline commit `ab7facd` plus working-tree changes. This describes actual control flow, including remaining unsafe behavior, not an approved production specification.

## Models, orchestration, and context

`app/agent/rag.py` uses the official `google.genai` client with API version `v1beta`. There is no autonomous planner, multi-agent runtime, LangChain, or LangGraph. One generation is followed by at most one selected tool branch and (except receipt acknowledgment) one final generation. Receipt acknowledgment returns fixed pending-verification wording without another model call. Only `response.function_calls[0]` is executed; further calls in the same response and tool requests in the final response are not dispatched. Generation is not streamed.

| Purpose | Model string and implementation |
|---|---|
| Sales replies/tool selection | `gemini-2.5-flash`; `rag.py:run_agent`, async generation |
| Product query embeddings | `gemini-embedding-001`, explicit 768 output dimensions; `retrieve_relevant_products`, **sync** SDK call inside async code |
| Product document embeddings | Same model/dimensions; `services/gemini.py:embed_text`, sync wrapper |
| Product image extraction | `gemini-2.5-flash`; `extract_vision_data`, sync JSON MIME output |
| Persona extraction | `gemini-2.5-flash`; `persona_learner.py`, async JSON output |
| Persona summary embedding | `text-embedding-004`; synchronous, no explicit output dimension, vector stored but not used for persona retrieval |
| Voice STT | `gemini-2.5-flash`; `voice_service.py:transcribe_khmer_voice_note` |
| Business consultant | `gemini-2.5-flash`; separate tools in `api/v1/consultant.py` |
| Legacy seed/live scripts | Other embedding strings and separate mock tool pipelines; not authoritative production execution |

Model availability, external response quality, cost, and provider contracts were not tested. Old comments referring to Gemini 1.5 or embedding-004 do not describe active product embedding behavior.

`prompts.py:get_system_prompt` builds a system instruction from seller tone, shop name, and optional persona summary/hooks/tactics. It enforces short spoken Khmer, Romanized Khmer comprehension, English replies when appropriate, banned literary filler, dual USD/KHR prices at a hardcoded 4,100 conversion, delivery fees, bargaining, stock alternatives, order capture, and escalation.

`run_agent` adds a user-content block containing shop ID, CRM profile, retrieved catalog, up to six seller FAQs, image instructions, history, and the buyer message. Product context exposes name/SKU, price, bargaining floor, total stock, variants, and description. It has no catalog image embeddings or catalog-image comparison input: visual recommendations rely on buyer image plus textual product descriptions.

Persona hooks are capped at three and tactics at four. Training analyzes 12,000 transcript characters and saves up to 20,000 from the ingest route. Generated JSON is parsed without a typed response schema. No per-turn token limit, usage metadata recording, prompt token budget, output text validator, or application-level model timeout/retry policy is configured. SDK defaults may apply; their effective behavior was not measured.

## Representative end-to-end interaction

Example: a buyer asks about a shirt and then confirms a size/COD purchase. This is a source trace; no real buyer or live transaction was used.

| Step | Exact location | Effect |
|---|---|---|
| Receive | `api/v1/tiktok_webhook.py:tiktok_webhook` | Read bytes, compute HMAC-SHA256, constant-time compare, enqueue `process_tiktok_message`, return Enqueued |
| Decode/dedup | `worker/tasks.py:process_tiktok_message` | Read flat IDs/text/media; SETNX `msg:{message_id}`, then separate 24-hour EXPIRE |
| Burst grouping | `core/debouncer.py:push_and_debounce` | Redis buffer/timestamp, 2.5-second sleep, elected worker reads/deletes batch |
| Audio | `services/voice_service.py:transcribe_khmer_voice_note` | Download/read audio and transcribe before shop/takeover/quota checks |
| Resolve tenant | `worker/tasks.py` shop resolution block | Match TikTok or Facebook recipient page to Shop; UUID fallback currently lacks an import |
| Persist inbound | Same task, conversation/customer synchronization | Find/create owner+platform conversation and shop+platform CRM record, store message/media, commit |
| Gate automation | Same task, takeover/escalation/quota blocks | Abort on existing takeover, trigger keyword handoff, compare and increment message usage |
| Load history | Same task, session memory block | Redis LRANGE six strings; fallback to eight durable messages |
| Load business context | `agent/rag.py:run_agent` | Fetch shop, seller, persona, conversation, CRM, FAQs |
| Retrieve catalog | `retrieve_relevant_products` | Embed buyer text; owner-filtered cosine-distance top four; recent in-stock products on empty/error fallback |
| Select response/action | `run_agent` first `generate_content` | Send system/context/image plus four function declarations to Gemini |
| Create order | run_agent -> services/orders.py:create_order | Typed exact SKU/variant/contact checks, fresh owner/takeover/AUTOPILOT checks, action dedup, tenant locks, atomic order/reservation/CRM transaction |
| Payment data | Same order branch; `tools/khqr_generator.py` | COD stores no QR; KHQR uses global merchant settings to generate a string |
| Final text | Same branch, second `generate_content` | Feed function response to Gemini and return text; mutation already committed |
| Store/send | Worker persistence and outbound blocks | Commit AI message, update six-string Redis history for one hour, attempt TikTok text send |

```mermaid
sequenceDiagram
    participant B as Buyer event
    participant A as Webhook
    participant W as ARQ worker
    participant D as PostgreSQL / Redis
    participant G as Gemini
    B->>A: Signed flat event
    A->>D: Enqueue bytes
    A-->>B: HTTP 200
    W->>D: Dedup, debounce, chat and CRM
    W->>D: Check handoff and quota
    W->>G: Query embedding and generation
    G-->>W: create_order arguments
    W->>D: Product lock, stock change, order commit
    W->>G: Tool result
    G-->>W: Final text
    W->>D: Store reply and history
    W-->>B: Attempt TikTok text send
```

## Tool implementation and limitations

| Tool | Deterministic behavior | Important boundary gaps |
|---|---|---|
| `create_order` | Delegates to deterministic transactional checkout with trusted event key, strict bounded quantity, exact SKU/variant, contact/price validation and atomic reservation | Only AUTOPILOT can create automatically; unapproved negotiated prices stop checkout. No approved-quote/draft workflow exists yet |
| `negotiate_price` | Compare offered price to stored floor, accept or counter; persist conversation bargain timestamp/product/bid | Accepted price is not carried into order; bid, not allowed counterprice, is stored for win-back; delivery/step settings not enforced |
| `confirm_payment_slip` | Acknowledge unverified receipt evidence with deterministic Khmer wording; no financial writes or additional generation | Name retained for existing tool references; incoming worker message/media is the evidence record, not a verified ledger entry. Owner independently checks funds through the manual confirmation API |
| `escalate_to_human` | Sets existing conversation takeover/reason, inserts system message | No external manager notification; a missing conversation produces an escalated tool result without persistent handoff; final model call still occurs |

`tools/inventory_check.py:check_inventory` exists but is not among the four active declarations. It permits omitted seller scope. `generate_agent_reply` is a thin wrapper around `run_agent`; its session parameter is ignored. `services/gemini.py:generate_chat_reply` is an older parallel text-generation helper and is not the worker's agent path.

## Memory and knowledge

- Redis memory key: `session:{shop.id}:{sender_id}`. LPUSH stores newest first; `run_agent` reverses it to chronological text. Entries have no structured roles or message IDs.
- DB fallback queries eight messages newest first, reverses them, then `run_agent` reverses again. Cold-cache ordering is backwards and the just-persisted inbound message may be repeated as the current turn. System and human messages are flattened to Agent labels.
- Customer CRM contains tier/LTV, preferences, past SKUs, contact/address fields, and communication notes. This is explicit profile memory, not learned model memory. New checkout synchronizes User, Order and shop-scoped Customer contact information in the same transaction; legacy records have not been backfilled.
- Conversations lack shop/channel identity; two shops under one seller can share a conversation even though Redis and CRM are shop scoped. DB uniqueness does not protect concurrent conversation creation.
- Retrieval always returns up to four nearest products, without a confidence threshold, query task typing, null-vector exclusion, or relevance verification. Fallback is recency rather than lexical matching. Zero-vector ingestion and errors are hidden.
- No HNSW index is declared in ORM or the versioned migration. One ad hoc local setup script creates it; actual deployed indexing is unverified.

## Guardrails, performance, and failure behavior

Prompts describe intended stock, price, language, and escalation rules. Customer text, FAQs, descriptions, history, and learned persona are inserted without strong data/instruction separation. Persona text reaches system instructions. There is no explicit injection filter or server-side approval state for sensitive tools; model assertions must not establish payment truth or authorization.

Worker checks takeover before sales generation, but STT occurs earlier, and takeover is not rechecked immediately before a tool commit or send. Worker generation still lacks complete seller activity/trust gates; deterministic checkout independently rechecks current active owner, AUTOPILOT and takeover. Simulator has no trusted checkout ID and cannot create orders, but full isolation/quota/history behavior remains incomplete.

Active image/STT downloads now share default-deny approved-HTTPS-host validation, pinned public DNS/TLS, response byte/type limits and no redirects/proxies/local paths. Sanitized internal images require matching owner identity. Filesystem/image work is thread-offloaded; other synchronous SDK calls remain debt. Product retrieval can silently degrade to catalog recency; model exceptions return generic sales text, including after a successful database mutation. Plain prints can include reply/customer data in logs.

No token/cost accounting exists: `ai_token_usage` counts one worker turn before success, excluding model tokens and other AI endpoints. The default debounce alone consumes 2.5 seconds, so old sub-3-second reply claims are not demonstrated. Streaming, voice synthesis/cloning output, vector conversation memory, bank reconciliation, safe multi-step tool loops, and robust retries remain missing. See [TECHNICAL_AUDIT.md](TECHNICAL_AUDIT.md).

Payment boundary after batch 1: neither receipt/model arguments nor callbacks can set PAID. The new `services/payments.py` service is not exposed as a Gemini tool. An API-authenticated active shop owner must explicitly attest received funds with exact USD amount, buyer/order/shop/merchant and immutable bank reference; idempotent settlement updates ledger/order/CRM atomically. Generic status PATCH cannot set PAID or SHIPPED. New order inventory validation is enforced in the service. Remaining worker/cost/approval and other subsystem issues still block release.
