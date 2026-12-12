# Offline AI quality evaluation, version 1

`tests/fixtures/ai_quality/v1.json` is a curated **synthetic** catalog and conversation dataset: 67 cases, 43 with expected retrieval results, two tenants, seed 20261120. Preserve this version; add a new version for new expectations. It is a regression set, not an independent held-out language benchmark.

`evaluate.py` measures real PostgreSQL retrieval plus local normalization, routing and rendering. Embedding requests are mocked unavailable; live generation is forbidden. `legacy_v0.py` freezes the original retrieval function for reproducible baseline comparison. It is evaluation-only. Its AST was verified against the source captured **before** implementation; its original whole-file SHA is recorded in that module. The initial baseline was measured before changes and then reproduced with identical case results.

Use only a newly provisioned, private synthetic PostgreSQL/pgvector server. Never point this harness at an application, original merchant, staging, production or retained earlier-batch database. It requires an explicit loopback `postgresql+asyncpg` URL whose database is `tokoai_payment_test`. It creates a unique retained schema; it does not clean up or migrate application data. Seeded ORM tables are evaluation fixtures, not a substitute for migration validation. Separate Linux regression evidence bootstraps the actual head0007/22-table migration.

Run from a new private directory with **no `.env`**, using existing approved dependencies. Set `APP_ENV=test`, `TOKOAI_SYNTHETIC_ONLY=1`, a synthetic `GEMINI_API_KEY` and `JWT_SECRET_KEY`, `DATABASE_URL`/`REDIS_URL` to unreachable fixture endpoints, and `TOKOAI_TEST_POSTGRES_URL` to the **new** private server. Set `PYTHONPATH` to the repository, `tests`, and `scripts/ci` so `sitecustomize` blocks external Python networking. Do not copy a merchant environment or credentials.

```text
python -B <repo>/scripts/ai_quality/evaluate.py --mode baseline --dataset <repo>/tests/fixtures/ai_quality/v1.json --fixture-state <private>/fixture-state.json --output <private>/baseline.json
python -B <repo>/scripts/ai_quality/evaluate.py --mode final --dataset <repo>/tests/fixtures/ai_quality/v1.json --fixture-state <private>/fixture-state.json --output <private>/final.json
```

Use the same fixture-state file and dataset for both commands. Outputs are exclusive: choose new output names for reruns. The fixture state binds dataset SHA, schema and server data directory. Retain all schemas, private state and logs. Normal shutdown applies only to the new owned server.

Metrics: macro Recall@4 and MRR over the 43 nonempty expected sets; exact product-set correctness over all67; variant correctness against expected available variants and unavailable IDs; no-match accuracy over empty expected sets; intent/quantity/handoff routing; language policy and script compliance; local wall-clock latency. An independent fixture oracle checks card names/SKU/price/stock and selected prohibited claims; it is deliberately limited and does not establish broad semantic truth. Tool validity is seven explicit source-consent probes, not Gemini tool-selection quality. Source-grounded plan/parser and real guarded-tool regressions supply separate adversarial coverage.

The original baseline field `no_match_precision` was misnamed: it measured correct empty-result rejection, now called `no_match_accuracy`. The original artifact is retained unchanged. Baseline metrics without corresponding implemented behavior are null. Token counts, cost, live model quality, native Khmer fluency, provider latency, generalized recall and semantic vector quality remain unmeasured. Do not infer those from perfect curated fixture scores. Timing includes local retrieval/rules/rendering only and is not an inbound SLA measurement.

Implementation references: [Google GenAI Python SDK](https://googleapis.github.io/python-genai/), [native SDK structured outputs and explicit function calling](https://github.com/googleapis/python-genai), [pgvector filtered and hybrid search](https://github.com/pgvector/pgvector), [Unicode Khmer guidance, chapter16](https://www.unicode.org/versions/Unicode16.0.0/UnicodeStandard-16.0.pdf). Existing model IDs are retained, not upgraded or verified live.
