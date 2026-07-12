#!/usr/bin/env bash
set -Eeuo pipefail

PROFILE="${1:-quick}"
case "$PROFILE" in quick|full|release) ;; *) echo "Uso: $0 [quick|full|release]" >&2; exit 2 ;; esac
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
COMPOSE=(docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa)
cleanup(){ "${COMPOSE[@]}" stop qa_db qa_redis >/dev/null 2>&1 || true; }
trap cleanup EXIT

docker info >/dev/null || { echo "Docker Desktop/Engine no responde." >&2; exit 1; }
"${COMPOSE[@]}" config --quiet
"${COMPOSE[@]}" build qa_runner
if ! "${COMPOSE[@]}" up -d --wait qa_db qa_redis; then
  "${COMPOSE[@]}" ps --all || true
  "${COMPOSE[@]}" logs --tail=120 qa_db qa_redis || true
  echo "No se pudo iniciar la infraestructura QA. Revisa el diagnóstico anterior." >&2
  exit 1
fi
export VINOVA_QA_PROFILE="$PROFILE"
"${COMPOSE[@]}" run --rm qa_runner python manage.py run_quality_checks --profile "$PROFILE"
