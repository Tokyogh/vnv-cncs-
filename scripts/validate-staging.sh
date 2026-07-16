#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${1:?Uso: validate-staging.sh https://staging.example.com [.env.staging]}"
ENV_FILE="${2:-.env.staging}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT"
"$SCRIPT_DIR/staging-preflight.sh" "$ENV_FILE" "$BASE_URL"
COMPOSE=(docker compose --env-file "$ENV_FILE" -f docker-compose.prod.yml -f docker-compose.staging.yml)
"${COMPOSE[@]}" ps
curl --fail --silent --show-error --location "$BASE_URL/health/live/" >/dev/null
curl --fail --silent --show-error --location "$BASE_URL/health/ready/" >/dev/null
"$SCRIPT_DIR/smoke-staging-read.sh" "$BASE_URL"
echo "Validación de lectura ejecutada. Revise el summary.json antes de aprobar staging."
