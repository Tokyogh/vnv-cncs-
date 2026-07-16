#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${1:?Uso: smoke-staging-read.sh https://staging.example.com}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
"$SCRIPT_DIR/qa-deployment-smoke.sh" "$BASE_URL" \
  --mode staging \
  --scenario tls --scenario public --scenario auth --scenario health \
  --scenario assets --scenario navigation --scenario security --scenario accessibility \
  --timeout "${VINOVA_SMOKE_TIMEOUT:-30}" --retries "${VINOVA_SMOKE_RETRIES:-1}"
