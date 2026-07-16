# Actualización de Vinova Pro v1.0.0 a v1.0.1

## Alcance

Esta actualización es correctiva y no incluye migraciones nuevas. Debe aplicarse como parche superpuesto sobre una instalación v1.0.0 ya validada.

## Antes de actualizar

1. Detén cualquier QA que esté en ejecución.
2. Conserva una copia del código v1.0.0.
3. No reemplaces `.env`, `media/`, `private/`, backups, certificados ni volúmenes Docker.
4. No uses `docker compose down -v`.

## Aplicación

Extrae el ZIP de actualización directamente en la raíz del proyecto y reemplaza los archivos indicados.

## Validación

Ejecuta:

```bat
scripts\qa-full.cmd
scripts\qa-release.cmd
scripts\qa-deployment-smoke-roles-local.cmd
scripts\qa-deployment-smoke-roles-local.cmd
```

Luego ejecuta el smoke local completo de lectura. Para demo local, activa temporalmente:

```powershell
$env:VINOVA_SMOKE_ALLOW_WRITE="true"
```

Ejecuta el modo demo con `--write-tests --cleanup` y confirma `failed=0`, `deployment_ready=true`, `exit_code=0` y todos los recursos con `cleaned=true`.

## Después

Elimina las variables técnicas temporales y conserva los reportes de la validación v1.0.1. El ZIP completo final debe generarse solo después de cerrar todas las comprobaciones.
