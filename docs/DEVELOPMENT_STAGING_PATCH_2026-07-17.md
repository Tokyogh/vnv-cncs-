# Parche de desarrollo — staging local

Fecha: 2026-07-17

## Bloqueo corregido

El contenedor `app_init` agotaba `VINOVA_WAIT_TIMEOUT` porque `.env.staging` tenía contraseñas reales en `POSTGRES_PASSWORD` y `REDIS_PASSWORD`, pero las URLs de conexión todavía conservaban marcadores `PEGA_AQUI...`. PostgreSQL y Redis estaban saludables, pero Django intentaba autenticarse con valores distintos.

## Desarrollo añadido

- `.env.staging` sincronizado para PostgreSQL, Redis y Celery.
- Nuevo `scripts/check_staging_env.py`: detecta marcadores, duplicados y desajustes entre credenciales y URLs sin imprimir secretos.
- Preflight de PowerShell y Bash conectado al nuevo validador.
- `wait_for_dependencies.py` ahora identifica si el fallo viene de PostgreSQL o Redis y muestra un diagnóstico saneado.
- `deploy-staging` ahora muestra automáticamente estado y logs útiles cuando falla.
- `validate-staging` ahora puede tomar la URL desde `.env.staging`, espera los healthchecks y valida los endpoints sin comandos manuales.
- Certificado local para `localhost` incluido y generadores mejorados con duración configurable.
- Cuatro pruebas unitarias nuevas para la validación del entorno.

## Continuación directa en Windows

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\deploy-staging.ps1 -EnvFile .env.staging
.\scripts\validate-staging.ps1 -EnvFile .env.staging
```

El primer comando reconstruye la imagen porque cambió `wait_for_dependencies.py`. En ejecuciones posteriores sin cambios de imagen puede usarse `-SkipBuild`.
