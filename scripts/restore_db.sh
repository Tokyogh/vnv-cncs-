#!/usr/bin/env bash
set -euo pipefail
if [ $# -ne 1 ]; then echo "Uso: ./scripts/restore_db.sh backups/archivo.sql"; exit 1; fi
docker compose exec -T db psql -U vinova vinova_pro < "$1"
