#!/bin/sh
# Fresh disposable CI only. Keep volumes on shutdown for inspection/recovery.
set -eu
test_root=$(python scripts/prepare_infra_test.py)
project="tokoai-test-${GITHUB_RUN_ID:-local}-$(date +%s)"
compose() { docker compose --project-name "$project" --env-file "$test_root/compose.env" "$@"; }
cleanup() { compose down --timeout 45; }
trap cleanup EXIT
compose config --quiet
compose build
compose up -d --wait postgres redis
# No migration at server startup. This explicit command refuses non-test DBs.
compose run --rm --no-deps backend python -m app.ops.bootstrap_test
compose up -d --wait --wait-timeout 180
compose exec -T backend python -m app.ops.probe
compose exec -T worker python -m app.ops.probe worker
# Exercise authenticated Redis and persisted private media without customer data.
compose exec -T backend python -c 'import asyncio; from pathlib import Path; from app.core.redis import redis_pool; asyncio.run(redis_pool.set("infra:disposable-restart", "retained", ex=600)); Path("/app/var/media/.disposable-restart").write_text("retained")'
compose restart postgres redis worker backend frontend
compose up -d --wait --wait-timeout 180
compose exec -T backend python -m app.ops.probe
compose exec -T backend python -c 'import asyncio; from pathlib import Path; from app.core.redis import redis_pool; assert asyncio.run(redis_pool.get("infra:disposable-restart")) == "retained"; assert Path("/app/var/media/.disposable-restart").read_text() == "retained"'
compose stop --timeout 45 frontend backend
compose stop --timeout 330 worker
compose stop --timeout 60 postgres redis
compose up -d --wait --wait-timeout 180
compose exec -T backend python -m app.ops.probe
