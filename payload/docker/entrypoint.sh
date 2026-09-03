#!/bin/sh
set -eu

# Los archivos privados conservan una umask restrictiva. Los directorios
# servidos por Nginx usan un grupo compartido y setgid para que UID 101 pueda
# leer CSS, JavaScript e imágenes sin permisos globales.
umask 027
SHARED_GID="${VINOVA_SHARED_ASSETS_GID:-101}"

mkdir -p /app/staticfiles /app/media /app/private /app/logs /app/run

for directory in /app/staticfiles /app/media; do
  chgrp "$SHARED_GID" "$directory"
  chmod 2750 "$directory"
done

exec "$@"
