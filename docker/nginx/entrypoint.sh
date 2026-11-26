#!/bin/sh
# ES: Ejecuta el flujo operativo «entrypoint» con fallos controlados y sin ocultar errores.
# EN: Runs the «entrypoint» operational flow with controlled failures and visible errors.
# Renders the selected HTTP/HTTPS Nginx template from explicit environment values.
set -eu


TRUSTED_PROXY_CIDR=${NGINX_TRUSTED_PROXY_CIDR:-}
TRUSTED_PROXY_FILE=/etc/nginx/conf.d/00-trusted-proxy.conf
rm -f "$TRUSTED_PROXY_FILE"
if [ -n "$TRUSTED_PROXY_CIDR" ]; then
  case "$TRUSTED_PROXY_CIDR" in
# ES: La sección siguiente define precondiciones, límites y propagación explícita de fallos.
# EN: The following section defines preconditions, limits, and explicit failure propagation.
    *[!0-9A-Fa-f:./]*)
      echo "NGINX_TRUSTED_PROXY_CIDR debe ser una IP o CIDR literal." >&2
      exit 1
      ;;
  esac
  cat > "$TRUSTED_PROXY_FILE" <<EOF
set_real_ip_from $TRUSTED_PROXY_CIDR;
real_ip_header X-Forwarded-For;
real_ip_recursive on;
EOF
fi

NGINX_SERVER_NAME=${NGINX_SERVER_NAME:-_}
NGINX_CLIENT_MAX_BODY_SIZE=${NGINX_CLIENT_MAX_BODY_SIZE:-25m}
NGINX_PROXY_READ_TIMEOUT=${NGINX_PROXY_READ_TIMEOUT:-120s}
NGINX_FORWARDED_PROTO=${NGINX_FORWARDED_PROTO:-http}
NGINX_LOGIN_RATE=${NGINX_LOGIN_RATE:-10r/m}
NGINX_LOGIN_BURST=${NGINX_LOGIN_BURST:-10}
NGINX_SSL_CERTIFICATE=${NGINX_SSL_CERTIFICATE:-/etc/nginx/certs/fullchain.pem}
NGINX_SSL_CERTIFICATE_KEY=${NGINX_SSL_CERTIFICATE_KEY:-/etc/nginx/certs/privkey.pem}

# ES: Las variables interpoladas se validan como datos, nunca como directivas Nginx.
# EN: Interpolated variables are validated as data, never as Nginx directives.
if ! printf '%s' "$NGINX_SERVER_NAME" | grep -Eq '^(_|[A-Za-z0-9.-]+)$' \
  || printf '%s' "$NGINX_SERVER_NAME" | grep -Eq '(^[.-]|[.-]$|\.\.)'; then
  echo "NGINX_SERVER_NAME debe ser un nombre DNS literal o _." >&2
  exit 1
fi
if ! printf '%s' "$NGINX_CLIENT_MAX_BODY_SIZE" | grep -Eq '^[1-9][0-9]*(k|m|g)?$'; then
  echo "NGINX_CLIENT_MAX_BODY_SIZE debe ser un tamano positivo como 25m." >&2
  exit 1
fi
if ! printf '%s' "$NGINX_PROXY_READ_TIMEOUT" | grep -Eq '^[1-9][0-9]*(ms|s|m|h)$'; then
  echo "NGINX_PROXY_READ_TIMEOUT debe ser una duracion positiva como 120s." >&2
  exit 1
fi
if [ "$NGINX_FORWARDED_PROTO" != "http" ] && [ "$NGINX_FORWARDED_PROTO" != "https" ]; then
  echo "NGINX_FORWARDED_PROTO debe ser http o https." >&2
  exit 1
fi
if ! printf '%s' "$NGINX_LOGIN_RATE" | grep -Eq '^[1-9][0-9]*r/(s|m)$'; then
  echo "NGINX_LOGIN_RATE invalido: use un valor como 10r/m o 5r/s." >&2
  exit 1
fi
if ! printf '%s' "$NGINX_LOGIN_BURST" | grep -Eq '^[1-9][0-9]*$'; then
  echo "NGINX_LOGIN_BURST debe ser un entero positivo." >&2
  exit 1
fi

export NGINX_SERVER_NAME NGINX_CLIENT_MAX_BODY_SIZE NGINX_PROXY_READ_TIMEOUT
export NGINX_FORWARDED_PROTO NGINX_LOGIN_RATE NGINX_LOGIN_BURST
export NGINX_SSL_CERTIFICATE NGINX_SSL_CERTIFICATE_KEY

TLS_ENABLED=$(printf '%s' "${NGINX_TLS_ENABLED:-false}" | tr '[:upper:]' '[:lower:]')
case "$TLS_ENABLED" in
  true|1|yes)
    for CERTIFICATE_PATH in "$NGINX_SSL_CERTIFICATE" "$NGINX_SSL_CERTIFICATE_KEY"; do
      if ! printf '%s' "$CERTIFICATE_PATH" | grep -Eq '^/[A-Za-z0-9_./-]+$' \
        || printf '%s' "$CERTIFICATE_PATH" | grep -Eq '(^|/)\.\.(/|$)'; then
        echo "Las rutas TLS deben ser absolutas y no contener segmentos .." >&2
        exit 1
      fi
    done
    TEMPLATE=/opt/vinova/templates/https.conf.template
    test -r "$NGINX_SSL_CERTIFICATE"
    test -r "$NGINX_SSL_CERTIFICATE_KEY"
    ;;
  false|0|no)
    TEMPLATE=/opt/vinova/templates/http.conf.template
    ;;
  *)
    echo "NGINX_TLS_ENABLED debe ser true/false, 1/0 o yes/no." >&2
    exit 1
    ;;
esac

envsubst '${NGINX_SERVER_NAME} ${NGINX_CLIENT_MAX_BODY_SIZE} ${NGINX_PROXY_READ_TIMEOUT} ${NGINX_FORWARDED_PROTO} ${NGINX_LOGIN_RATE} ${NGINX_LOGIN_BURST} ${NGINX_SSL_CERTIFICATE} ${NGINX_SSL_CERTIFICATE_KEY}' \
  < "$TEMPLATE" > /etc/nginx/conf.d/default.conf

if grep -Eq '[$][{]NGINX_[A-Z0-9_]+[}]' /etc/nginx/conf.d/default.conf; then
  echo "La configuracion Nginx contiene variables NGINX sin resolver." >&2
  grep -En '[$][{]NGINX_[A-Z0-9_]+[}]' /etc/nginx/conf.d/default.conf >&2 || true
  exit 1
fi

nginx -t
exec "$@"
