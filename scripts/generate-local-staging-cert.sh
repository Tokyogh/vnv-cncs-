#!/usr/bin/env bash
set -euo pipefail
HOST="${1:-staging.localhost}"
OUT_DIR="${2:-docker/nginx/certs}"
command -v openssl >/dev/null 2>&1 || { echo "OpenSSL es obligatorio." >&2; exit 1; }
mkdir -p "$OUT_DIR"
openssl req -x509 -nodes -newkey rsa:3072 -days 7 \
  -keyout "$OUT_DIR/privkey.pem" -out "$OUT_DIR/fullchain.pem" \
  -subj "/CN=$HOST" -addext "subjectAltName=DNS:$HOST,DNS:localhost,IP:127.0.0.1"
chmod 600 "$OUT_DIR/privkey.pem"
echo "Certificado temporal creado para $HOST. No reutilizar en staging real o producción."
