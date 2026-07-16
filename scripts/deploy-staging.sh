#!/usr/bin/env bash
set -euo pipefail
ENV_FILE="${1:-.env.staging}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT"
"$SCRIPT_DIR/staging-preflight.sh" "$ENV_FILE"
COMPOSE=(docker compose --env-file "$ENV_FILE" -f docker-compose.prod.yml -f docker-compose.staging.yml)
"${COMPOSE[@]}" build --pull
"${COMPOSE[@]}" up -d
"${COMPOSE[@]}" ps
printf '%s\n' "Despliegue de staging iniciado. Ejecute validate-staging.sh antes de declararlo aprobado."
