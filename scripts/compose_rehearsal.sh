#!/bin/sh
# Shared local/hosted rehearsal; retain private evidence and uniquely owned resources.
set -eu
test "${APP_ENV:-}" = test
test "${TOKOAI_SYNTHETIC_ONLY:-}" = 1
exec python scripts/ci/runtime.py "$@"
