#!/usr/bin/env bash
set -euo pipefail

ENV_FILE="${1:-.env.staging}"
BASE_URL="${2:-}"
COMPOSE=(-f docker-compose.prod.yml -f docker-compose.staging.yml --env-file "$ENV_FILE")

fail() { echo "ERROR: $*" >&2; exit 1; }
read_env() {
  local key="$1"
  local value
  value="$(grep -E "^[[:space:]]*${key}=" "$ENV_FILE" | tail -n 1 | cut -d= -f2- | tr -d '\r' || true)"
  printf '%s' "$value"
}
require_value() {
  local key="$1" value
  value="$(read_env "$key")"
  [[ -n "$value" ]] || fail "Falta $key en $ENV_FILE."
  case "$value" in *CHANGE_ME*|*example.com*|*GENERATE-*) fail "$key conserva un marcador inseguro.";; esac
}

[[ -f "$ENV_FILE" ]] || fail "No existe $ENV_FILE."
command -v docker >/dev/null 2>&1 || fail "Docker no está disponible."
docker compose version >/dev/null 2>&1 || fail "Docker Compose v2 no está disponible."

for key in SECRET_KEY ALLOWED_HOSTS CSRF_TRUSTED_ORIGINS DATABASE_URL REDIS_URL VINOVA_API_TOKEN_PEPPER VINOVA_HEALTHCHECK_HOST NGINX_SERVER_NAME; do
  require_value "$key"
done
[[ "$(read_env DEBUG)" == "False" ]] || fail "DEBUG debe ser False."
[[ "$(read_env VINOVA_API_DOCS_PUBLIC)" == "False" ]] || fail "VINOVA_API_DOCS_PUBLIC debe ser False."
[[ "$(read_env VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS)" == "False" ]] || fail "VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS debe ser False."
secret_key="$(read_env SECRET_KEY)"
token_pepper="$(read_env VINOVA_API_TOKEN_PEPPER)"
[[ ${#secret_key} -ge 32 ]] || fail "SECRET_KEY debe tener al menos 32 caracteres."
[[ ${#token_pepper} -ge 32 ]] || fail "VINOVA_API_TOKEN_PEPPER debe tener al menos 32 caracteres."
[[ "$secret_key" != "$token_pepper" ]] || fail "SECRET_KEY y VINOVA_API_TOKEN_PEPPER deben ser distintos."

docker compose "${COMPOSE[@]}" config --quiet

if [[ -n "$BASE_URL" ]]; then
  python - "$BASE_URL" <<'PYURL'
from urllib.parse import urlparse
import sys
u=urlparse(sys.argv[1])
if u.scheme != 'https' or not u.hostname:
    raise SystemExit('BASE_URL debe ser HTTPS y contener hostname.')
print(u.hostname)
PYURL
  host="$(python -c 'from urllib.parse import urlparse; import sys; print(urlparse(sys.argv[1]).hostname)' "$BASE_URL")"
  if command -v getent >/dev/null 2>&1; then getent hosts "$host" >/dev/null || fail "DNS no resuelve $host."; fi
  if command -v openssl >/dev/null 2>&1; then
    echo | openssl s_client -connect "$host:443" -servername "$host" -verify_return_error >/dev/null 2>&1 || fail "La validación TLS falló para $host."
  fi
fi

echo "Preflight de staging aprobado para $ENV_FILE."
