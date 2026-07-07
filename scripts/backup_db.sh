#!/usr/bin/env bash
set -euo pipefail
mkdir -p backups
STAMP=$(date +%Y%m%d_%H%M%S)
docker compose exec -T db pg_dump -U vinova vinova_pro > "backups/vinova_pro_${STAMP}.sql"
echo "Backup creado: backups/vinova_pro_${STAMP}.sql"
