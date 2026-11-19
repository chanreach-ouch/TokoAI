# Batch 7B review manifest

Branch feature/v7-development; HEAD 2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab.
No files are staged by this manifest. Do not use blanket git add. Review incident
document privacy and historical-default rotation requirements before approving a push.
Ignored .venv/env/private scanner/fixture artifacts are excluded and must stay excluded.

## This batch: 36 changed/new paths

- `.github/workflows/ci.yml`
- `AGENTS.md`
- `Dockerfile`
- `Dockerfile.backend`
- `Dockerfile.frontend`
- `README.md`
- `alembic.ini`
- `app/core/runtime_config.py`
- `app/main.py`
- `app/ops/bootstrap_test.py`
- `app/worker/worker.py`
- `compose.ci.yml`
- `docker-compose.yml`
- `docs/project-context/ARCHITECTURE.md`
- `docs/project-context/BATCH_7B_IMAGE_FINDINGS.json`
- `docs/project-context/BATCH_7B_REPORT.md`
- `docs/project-context/BATCH_7B_REVIEW_MANIFEST.md`
- `docs/project-context/CODEBASE_MAP.md`
- `docs/project-context/CONTEXT_INDEX.md`
- `docs/project-context/CURRENT_STATE.md`
- `docs/project-context/DEVELOPMENT_GUIDELINES.md`
- `docs/project-context/FEATURES_AND_STATUS.md`
- `docs/project-context/OPERATIONS_RUNBOOK.md`
- `docs/project-context/TECHNICAL_AUDIT.md`
- `frontend/tests/browser-smoke.cjs`
- `scripts/ci/compose_policy.py`
- `scripts/ci/image_scan.py`
- `scripts/ci/pins.json`
- `scripts/ci/runtime.py`
- `scripts/ci/runtime_probe.py`
- `scripts/ci/synthetic.py`
- `scripts/ci/workflow_policy.py`
- `scripts/compose_rehearsal.sh`
- `scripts/prepare_infra_test.py`
- `tests/test_ci_security.py`
- `tests/test_runtime_guards.py`

## Complete pending review versus HEAD: 71 paths

Includes preserved simulator/recovery and Batch7A work. Paths absent from the
first list were already pending before7B; do not attribute them to this batch.

- `.dockerignore`
- `.github/workflows/ci.yml`
- `AGENTS.md`
- `Dockerfile`
- `Dockerfile.backend`
- `Dockerfile.ci`
- `Dockerfile.frontend`
- `README.md`
- `alembic.ini`
- `app/core/runtime_config.py`
- `app/main.py`
- `app/ops/bootstrap_test.py`
- `app/worker/worker.py`
- `compose.ci.yml`
- `docker-compose.yml`
- `docs/api_testing_tutorial.md`
- `docs/project-context/ARCHITECTURE.md`
- `docs/project-context/BATCH_7A_REPORT.md`
- `docs/project-context/BATCH_7B_IMAGE_FINDINGS.json`
- `docs/project-context/BATCH_7B_REPORT.md`
- `docs/project-context/BATCH_7B_REVIEW_MANIFEST.md`
- `docs/project-context/CODEBASE_MAP.md`
- `docs/project-context/CONTEXT_INDEX.md`
- `docs/project-context/CREDENTIAL_EXPOSURE_ASSESSMENT.md`
- `docs/project-context/CURRENT_STATE.md`
- `docs/project-context/DEVELOPMENT_GUIDELINES.md`
- `docs/project-context/FEATURES_AND_STATUS.md`
- `docs/project-context/GIT_SECURITY_REMEDIATION.md`
- `docs/project-context/OPERATIONS_RUNBOOK.md`
- `docs/project-context/SECURITY_RECOVERY_PLAN.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2A.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2B.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2C.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2D.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2E.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2F.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2G.md`
- `docs/project-context/SECURITY_RECOVERY_STEP_2H.md`
- `docs/project-context/TECHNICAL_AUDIT.md`
- `frontend/.npmrc`
- `frontend/package-lock.json`
- `frontend/package.json`
- `frontend/tests/browser-interception.cjs`
- `frontend/tests/browser-interception.test.cjs`
- `frontend/tests/browser-smoke.cjs`
- `pyproject.toml`
- `requirements-bootstrap.txt`
- `requirements-tools.txt`
- `requirements.txt`
- `scripts/ci/actionlint.py`
- `scripts/ci/audit.py`
- `scripts/ci/compose_policy.py`
- `scripts/ci/frontend.mjs`
- `scripts/ci/image_scan.py`
- `scripts/ci/inside.py`
- `scripts/ci/locks.py`
- `scripts/ci/node-network.cjs`
- `scripts/ci/pins.json`
- `scripts/ci/runtime.py`
- `scripts/ci/runtime_probe.py`
- `scripts/ci/sitecustomize.py`
- `scripts/ci/synthetic.py`
- `scripts/ci/workflow_policy.py`
- `scripts/compose_rehearsal.sh`
- `scripts/prepare_infra_test.py`
- `simulate_tiktok_chat.py`
- `tests/test_ci_security.py`
- `tests/test_runtime_guards.py`
- `tests/test_simulator_security.py`
- `uv.lock`

## Proposed sequence requiring separate authorization

1. Review this manifest, each diff and operational-document privacy. Confirm historical exposed credentials have a controlled remediation plan; clean scanner output alone is insufficient.
2. Selectively stage approved paths; never stage .venv, environment files, dumps or raw evidence. Inspect cached diff and whitespace and rescan staged contents.
3. Recheck the branch, HEAD, migration head0006 and required workflow gates. Create only explicitly approved commits.
4. After separate push approval: git push --set-upstream origin feature/v7-development. No history rewrite or deployment.
5. Observe the actual hosted run; image HIGH findings currently block CI. Do not mark it passed or weaken the gate.
