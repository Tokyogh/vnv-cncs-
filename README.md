# Vinova Pro v0.20 — Producción y DevOps

Vinova Pro es una plataforma empresarial modular para gestión automotriz. Esta entrega conserva todo lo construido hasta v0.19 y convierte la configuración preliminar de producción en una topología operativa con Django, Gunicorn, Nginx, PostgreSQL, Redis, Celery Worker y Celery Beat.

## Versión actual

`v0.20_production_devops`

Base utilizada: `v0.19_seguridad_avanzada_hardening`.

## Cambios principales

- Dockerfile multi-stage basado en Python 3.12, dependencias de producción, `postgresql-client-16` para compatibilidad con PostgreSQL 16 y usuario no root.
- Compose local con healthchecks reales para PostgreSQL, Redis, web, Worker y Beat.
- Compose de producción con `app_init` único para checks, migraciones y `collectstatic`; evita migraciones concurrentes.
- Gunicorn configurable por entorno, logs a stdout y reciclaje controlado de workers.
- Nginx con modo HTTP detrás de proxy o TLS nativo, redirección HTTPS, rate limiting, static/media y bloqueo explícito de `/private/`.
- Healthchecks separados: liveness, readiness y diagnóstico protegido.
- Logs JSON con redacción de secretos; Sentry opcional y sin PII por defecto.
- Swagger/OpenAPI protegidos por administrador en producción.
- Corrección del enlace de Celery en el proceso web mediante `config.celery_app`.
- Backups con estado en cola, ID de tarea, modo de ejecución y error de publicación saneado.
- Fallback síncrono configurable: permitido localmente y desactivado en producción.
- Celery Beat incluye heartbeat operacional y evaluador de políticas de backup desactivado por defecto.

## Corrección del aviso de backups

La v0.19 tenía `config/__init__.py` vacío. El Worker se iniciaba con `-A config.celery`, pero el proceso web podía no cargar esa misma aplicación Celery; una tarea declarada con `shared_task` podía intentar publicar usando la aplicación/broker por defecto. Además, Compose solo esperaba orden de arranque, no salud real de Redis.

v0.20 corrige ambos puntos:

1. `config/__init__.py` exporta `celery_app`.
2. Web, Worker y Beat usan `-A config` y las mismas variables `CELERY_BROKER_URL`/`CELERY_RESULT_BACKEND`.
3. Redis, Worker y Beat tienen healthchecks.
4. El fallback deja de ser silencioso y queda auditado.
5. Producción falla de forma explícita si no puede encolar, en lugar de bloquear Gunicorn ejecutando un backup pesado.

## Actualización local desde v0.19

Conserva `.env`, `media/`, `private/` y los volúmenes. No copies el `.env.example` sobre tu `.env` sin revisar las variables nuevas.

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose up -d
docker compose ps
```

No uses `docker compose down -v` salvo que quieras eliminar deliberadamente la base y los volúmenes.

## Diagnóstico Celery

```bash
docker compose ps
docker compose logs redis
docker compose logs celery_worker
docker compose logs celery_beat
docker compose exec celery_worker celery -A config inspect ping
docker compose exec celery_worker celery -A config inspect registered
docker compose exec web python manage.py check_celery
```

Tareas que deben aparecer registradas:

```text
apps.common.tasks.system_heartbeat
apps.continuity.tasks.run_backup_task
apps.continuity.tasks.schedule_policy_backups
```

## Rutas operativas

```text
/health/live/
/health/ready/
/health/dependencies/   # requiere usuario staff
/dashboard/continuity/
/api/schema/
/api/docs/
```

En producción, `/api/schema/` y `/api/docs/` requieren un usuario administrador salvo que se configure explícitamente `VINOVA_API_DOCS_PUBLIC=True`.

## Producción

Crea `.env` desde `.env.production.example`, genera secretos reales y coloca certificados fuera del repositorio. El ejemplo activa el perfil `local-db`; para PostgreSQL administrado elimina `COMPOSE_PROFILES=local-db` y configura `DATABASE_URL`.

```bash
cp .env.production.example .env
# editar .env y copiar certificados a docker/nginx/certs/
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d
docker compose -f docker-compose.prod.yml ps
```

La primera inicialización se ejecuta una sola vez mediante `app_init`. Consulte `docs/PRODUCCION.md` para dominio, HTTPS, SMTP, almacenamiento externo, actualización, rollback y recuperación.

## Validaciones

```bash
python manage.py check --settings=config.settings.test
python manage.py makemigrations --check --dry-run --settings=config.settings.test
pytest -q
python manage.py check --deploy --settings=config.settings.production
```

## Documentación

- `docs/V0_20_PRODUCTION_DEVOPS.md`
- `docs/CHECKLIST_V0_20_PRODUCTION_DEVOPS.md`
- `docs/PRODUCCION.md`
- `docs/BACKUPS.md`
- `docs/VARIABLES_ENTORNO.md`
- `docs/EMERGENCY_RECOVERY.md`

## Commit sugerido

```bash
git add .
git commit -m "feat(devops): preparar despliegue de produccion y observabilidad v0.20"
```
