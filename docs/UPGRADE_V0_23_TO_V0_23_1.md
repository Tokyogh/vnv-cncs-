# Actualización de Vinova Pro v0.23 a v0.23.1

## Antes de actualizar

1. Verifica un backup reciente y su SHA-256.
2. Conserva `.env`, `media/`, `private/`, certificados y volúmenes.
3. No reemplaces tu `.env` con `.env.example`.
4. No ejecutes `docker compose down -v`.

## Comandos

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose run --rm web python manage.py seed_help_center
docker compose up -d --remove-orphans
docker compose ps
```

La migración nueva crea únicamente las tablas de historial QA. No modifica los modelos empresariales anteriores.

## Primera validación automática

Linux o WSL:

```bash
./scripts/vinova-qa.sh quick
./scripts/vinova-qa.sh full
```

PowerShell:

```powershell
.\scripts\vinova-qa.ps1 -Profile quick
.\scripts\vinova-qa.ps1 -Profile full
```

Para validar un release:

```bash
./scripts/vinova-qa.sh release
```

## Habilitar el panel

```bash
docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa up -d web celery_worker celery_beat qa_worker
```

Comprueba:

```bash
docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa ps
docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa logs --tail=200 qa_worker
```

## Producción

El ejecutor permanece desactivado por defecto. En producción, prepara primero el `.env` real a partir del ejemplo correspondiente y mantén el Worker QA solo durante la ventana de validación:

```bash
docker compose \
  -f docker-compose.prod.yml \
  -f docker-compose.qa.yml \
  --profile qa up -d web celery_worker celery_beat qa_worker
```

Para dejar el QA Bot implementado permanentemente, conserva `qa_worker` activo. Si decides deshabilitarlo, primero establece `VINOVA_QA_AUTOMATED_ENABLED=False` y después recrea `web`, `celery_worker` y `celery_beat` únicamente con `docker-compose.prod.yml`; así el panel no anunciará un ejecutor inexistente. No elimines el volumen `qa_reports` si deseas conservar evidencia dentro del período de retención.

## Rollback

1. Detén los servicios sin `-v`.
2. Restaura el código v0.23.
3. Conserva la base y datos.
4. Las tablas `quality_*` pueden permanecer sin afectar v0.23; no las elimines salvo procedimiento de rollback de esquema revisado.
5. Reconstruye y levanta v0.23.

No reviertas migraciones en producción sin backup verificado y ventana de mantenimiento.
