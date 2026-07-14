#!/usr/bin/env bash
set -Eeuo pipefail
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"
PYTHON_BIN="${VINOVA_SMOKE_PYTHON:-python3}"
exec "$PYTHON_BIN" scripts/run_deployment_smoke.py "$@"
