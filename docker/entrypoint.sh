#!/bin/sh
set -eu

umask 027
mkdir -p /app/staticfiles /app/media /app/private /app/logs /app/run

exec "$@"
