# Rollback de Vinova Pro v1.0.1

## Condición

v1.0.1 no incluye migraciones nuevas ni cambios destructivos de base de datos. El rollback consiste en restaurar los archivos de código de v1.0.0 desde una copia verificada.

## Procedimiento

1. Detén los procesos de aplicación y cualquier QA en ejecución.
2. Restaura la copia del código v1.0.0.
3. Conserva `.env`, `media/`, `private/`, backups, certificados y volúmenes.
4. No uses `docker compose down -v`.
5. Reconstruye o reinicia los servicios según el procedimiento operativo existente.
6. Ejecuta `scripts\qa-full.cmd` y el smoke de lectura para comprobar el rollback.

## Datos

No se requiere reversión de migraciones. Los registros SMOKE neutralizados se conservan por trazabilidad y auditoría; no deben eliminarse físicamente.

## Verificación

Confirma que el identificador de producto, OpenAPI, imágenes Docker, assets y Sentry hayan vuelto de forma coherente a `1.0.0`.
