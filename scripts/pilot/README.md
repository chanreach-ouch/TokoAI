# Batch 9 simulated pilot

This harness creates **five synthetic primary merchant tenants**, uses the actual application APIs, PostgreSQL, Redis, RAG/business services and durable worker/outbox, and mocks only external SDK/transport responses. It is not a real merchant pilot. No live model, provider, payment network or production deployment is authorized.

`fixtures/v1.json` fixes five profiles, their catalogs/variants/USD prices/policies and90 independent conversation cases at seed20261120. It does not reuse the Batch8 cases. Runtime resource IDs, account UUIDs and private keys remain randomly generated; assertions bind returned IDs to fixed logical merchant/SKU identities. Quality evaluation reuses the Batch8 source-fact oracle, with candidates distinguished from actually disclosed requested-product cards. Corpus language scores measure deterministic/default language interpretation, not native fluency or live model quality.

Use existing approved dependencies and cached images only. The runtime requires Docker's local `desktop-linux` context, a **new** path inside a newly created private `.venv/tokoai-ci-*` directory, and at least30GiB projected C: headroom after8GiB planned growth. Use `scripts.ci.synthetic.private_directory()` to establish the private directory before generating credentials. Do not copy `.env`, old credentials, DBs, queues, media, volumes or existing source evidence. Do not rerun provisioning against retained data.

```text
python -B -m scripts.pilot.runtime --root <new-private-directory>/pilot --keep-running
python -B -m scripts.pilot.runtime --http-api <new-private-directory>/pilot/state.json
python -B -m scripts.pilot.http_proxy --state <new-private-directory>/pilot/state.json --stop-file <new-private-directory>/pilot/relay-stop --attempt 1
```

The first command migrates only the brand-new empty server to head0007/22 application model tables, adds an explicit test-only ownership guard table and executes all five merchant journeys. It normally stops owned resources unless `--keep-running` is selected. Files are exclusive and every failed run is retained. A tiny unused internal subnet is checked against existing Docker networks and host routes; no old network, host route, firewall or WSL setting is changed. The HTTP helper is a separate, labeled test-only API container; no data port is published.

Docker Desktop does not publish the API port from this internal network. The final command supplies a **loopback transport relay** using a persistent `docker exec` HTTP client to the real Uvicorn server. It does not mock API/auth/database responses, and it clears its cookie jar before each request so browser cookies remain the sole authority. Read the selected `http_port` from private state; do not print environment/key files. Stop the relay via its specified new stop file.

For browser checks, build the actual frontend with `NEXT_PUBLIC_API_URL=http://127.0.0.1:<http_port>/api/v1` and `NEXT_TELEMETRY_DISABLED=1`, using the repository's cached pinned Node and existing `node_modules`. Run separate types/lint/tests/build gates. Start a new frontend bound to127.0.0.1:3100 only after verifying that port is unused. Configure:

```text
TOKOAI_PILOT_BROWSER_URL=http://127.0.0.1:3100
TOKOAI_PILOT_API_URL=http://127.0.0.1:<http_port>/api/v1
TOKOAI_PILOT_MERCHANT_STATE=<private pilot>/results/pilot/merchant-state-private.json
TOKOAI_PILOT_BROWSER_ARTIFACTS=<new private browser directory>
TOKOAI_PILOT_BROWSER_ATTEMPT=<new integer>
TOKOAI_BROWSER_BINARY=<existing approved Chromium executable>
node --test tests/pilot-browser.cjs
```

Run Node from `frontend`. Normal positive requests reach the real API; external browser traffic is denied. The deliberate catalog network outage checks error/retry handling rather than simulating business success. Each full browser attempt creates one separate **auxiliary** synthetic signup/onboarding owner; these are not additional primary profiles or real merchants. Keep that data. A focused modal check can reuse the last support account with `TOKOAI_PILOT_FOCUS_MODAL=1` and the same attempt value, then `node --test --test-name-pattern "mobile modal remains" tests/pilot-browser.cjs`. It uses actual pointer hit testing and saves a reviewed support product. The historical13 fixture-only browser flows accept `TOKOAI_BROWSER_API_URL` for this compiled endpoint and remain a separate regression group.

`redis_fault.py --stage prepare|outage|recover` is a bounded normal-restart drill inside the owned runner, between separately verified normal stop/start of its exact Redis container. It proves fail-closed login, PostgreSQL input durability, retained AOF transaction/ARQ job and real worker completion without replay. It does not control Docker, flush queues or establish power-loss/PITR guarantees. Never point it at an original service. Current-source regression tests also kill isolated ARQ children after the generation checkpoint to prove review-only recovery.

Support: `python -B -m scripts.pilot.support --state <private state> health|issue|resolve`. The health command summarizes retained artifacts, not live production uptime. Issue/resolution records are local append-only metadata with evidence hashes; no notification is sent and a local resolution never grants release approval. See the [operations runbook](../../docs/development/batch9-operations-runbook.md).

Teardown: gracefully close the owned Chromium/preview/relay first, then `python -B -m scripts.pilot.runtime --stop <private pilot>/state.json`. Containers, volumes, network, media, test schemas and logs are retained. No cleanup or automatic resume of retained work is part of this harness. Source-mounted cached images do not certify a production image or hosted CI. Use the final report's limits before making any readiness claim.
