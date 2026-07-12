# Manual del QA Bot y preparación de release

## Objetivo

Ejecutar las validaciones técnicas de Vinova Pro mediante perfiles cerrados, repetibles y auditables, evitando una lista manual de comandos.

## Perfiles

- **quick:** Django check, Ruff, migraciones pendientes, rutas críticas y pruebas esenciales.
- **full:** añade OpenAPI, dependencias y Pytest completo.
- **release:** añade PostgreSQL temporal, migraciones reales, seeds idempotentes, Nginx, JavaScript y construcción de un ZIP limpio.

## Uso desde Windows

```powershell
.\scripts\vinova-qa.ps1 -Profile quick
.\scripts\vinova-qa.ps1 -Profile full
.\scripts\vinova-qa.ps1 -Profile release
```

## Uso desde Linux o WSL

```bash
./scripts/vinova-qa.sh quick
./scripts/vinova-qa.sh full
./scripts/vinova-qa.sh release
```

## Panel empresarial

Inicia el worker aislado:

```bash
docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa up -d web celery_worker celery_beat qa_worker
```

Después abre `/dashboard/quality/`. Solo los permisos `quality.view` y `quality.run` permiten consultar o ejecutar controles.

## Seguridad

El panel y la API interna aceptan únicamente `quick`, `full` o `release`. No reciben comandos del sistema. El perfil release crea una base PostgreSQL temporal cuyo host debe estar incluido en `VINOVA_QA_ALLOWED_DB_HOSTS`, y la elimina al finalizar salvo que se habilite expresamente su conservación para diagnóstico.

Los reportes se guardan en almacenamiento privado, se sanea la salida y Nginx no expone `/private/`.
