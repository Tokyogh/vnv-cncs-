#!/usr/bin/env bash
set -euo pipefail

PROFILE="${1:-quick}"
case "$PROFILE" in
  quick|full|release) ;;
  *) echo "Uso: $0 [quick|full|release]" >&2; exit 2 ;;
esac

export VINOVA_QA_PROFILE="$PROFILE"
COMPOSE=(docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa)

# Mantiene el panel, Worker general, Beat y Worker QA con la misma configuración.
"${COMPOSE[@]}" up -d web celery_worker celery_beat qa_worker
"${COMPOSE[@]}" run --rm qa_runner   python manage.py run_quality_checks --profile "$PROFILE"
