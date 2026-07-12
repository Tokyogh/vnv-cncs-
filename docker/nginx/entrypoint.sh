#!/bin/sh
set -eu


TRUSTED_PROXY_CIDR=${NGINX_TRUSTED_PROXY_CIDR:-}
TRUSTED_PROXY_FILE=/etc/nginx/conf.d/00-trusted-proxy.conf
rm -f "$TRUSTED_PROXY_FILE"
if [ -n "$TRUSTED_PROXY_CIDR" ]; then
  case "$TRUSTED_PROXY_CIDR" in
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

TLS_ENABLED=$(printf '%s' "${NGINX_TLS_ENABLED:-false}" | tr '[:upper:]' '[:lower:]')
if [ "$TLS_ENABLED" = "true" ] || [ "$TLS_ENABLED" = "1" ] || [ "$TLS_ENABLED" = "yes" ]; then
  TEMPLATE=/opt/vinova/templates/https.conf.template
  test -r "${NGINX_SSL_CERTIFICATE:-/etc/nginx/certs/fullchain.pem}"
  test -r "${NGINX_SSL_CERTIFICATE_KEY:-/etc/nginx/certs/privkey.pem}"
else
  TEMPLATE=/opt/vinova/templates/http.conf.template
fi

envsubst '${NGINX_SERVER_NAME} ${NGINX_CLIENT_MAX_BODY_SIZE} ${NGINX_PROXY_READ_TIMEOUT} ${NGINX_FORWARDED_PROTO} ${NGINX_SSL_CERTIFICATE} ${NGINX_SSL_CERTIFICATE_KEY}' \
  < "$TEMPLATE" > /etc/nginx/conf.d/default.conf

nginx -t
exec "$@"
