# Vinova Pro v0.23 — Estabilización previa al release

Vinova Pro es una plataforma empresarial modular para gestión automotriz. La versión `0.23.0` estabiliza la base acumulada hasta v0.22 antes del release v1.0: corrige deuda técnica segura, refuerza rutas, rendimiento, accesibilidad, CSP, documentación y validaciones de entrega. No agrega un módulo empresarial grande ni inicia Postventa.

## Versión actual

- Identificador: `v0.23_release_stabilization`.
- Base de actualización: `v0.22_help_center_documentation`.
- Python objetivo: 3.12.
- Django: `>=5.2,<5.3`.
- Despliegue: Docker Compose con PostgreSQL 16, Redis 7, Celery, Gunicorn y Nginx.

## Cambios principales

- Comando `check_release_readiness` para comprobar rutas críticas, enlaces literales de plantillas, política de scripts, versiones, Celery, Compose, Nginx, archivos de release y separación del storage privado.
- Scripts equivalentes de validación para Bash y PowerShell.
- Constructor de ZIP limpio con verificación de entradas y checksum SHA-256.
- Eliminación de scripts inline y de la dependencia de Alpine en las plantillas base; interacciones cubiertas por JavaScript propio compatible con CSP estricta.
- CSP reforzada sin `script-src 'unsafe-inline'`, scripts externos fijados a versión y nuevos headers defensivos.
- Mejoras de teclado, foco, roles ARIA, enlace para saltar al contenido y comportamiento accesible del modal vehicular.
- Corrección del índice de galería cuando el vehículo contiene recursos no fotográficos.
- Prefetch de roles activos en API de usuarios y aprovechamiento del prefetch de multimedia vehicular para reducir consultas repetidas.
- Normalización segura de formato/imports y eliminación de una clave duplicada en la configuración OpenAPI.
- Campos URL editables con esquema HTTPS asumido explícitamente, sin depender de ajustes transitorios de Django.
- Versión coherente `0.23.0` en Django, OpenAPI, assets, Sentry e imágenes de producción.

El detalle técnico y los límites de la entrega están en `docs/V0_23_RELEASE_STABILIZATION.md`.

## Actualización desde v0.22

Conserva el `.env` real, `media/`, `private/`, certificados y volúmenes. No copies el `.env.example` encima de tu `.env`.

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

No uses `docker compose down -v` durante una actualización normal. Revisa el procedimiento y rollback en `docs/UPGRADE_V0_22_TO_V0_23.md`.

## Validación del release

En un entorno Python local con las dependencias de `requirements/local.txt`:

```bash
./scripts/validate_release.sh
```

En Windows PowerShell:

```powershell
.\scripts\validate_release.ps1
```

Comprobación específica de preparación:

```bash
python manage.py check_release_readiness --strict --settings=config.settings.test
```

Con una base migrada:

```bash
python manage.py check_release_readiness --database --strict --settings=config.settings.test
```

Con Redis y Workers activos:

```bash
python manage.py check_release_readiness --database --with-celery --strict
```

## Operación después de actualizar

```bash
docker compose logs --tail=200 redis
docker compose logs --tail=200 celery_worker
docker compose logs --tail=200 celery_beat
docker compose exec celery_worker celery -A config inspect ping
docker compose exec celery_worker celery -A config inspect registered
docker compose exec celery_worker celery -A config inspect active_queues
docker compose exec web python manage.py check_celery
```

Comprueba además:

```text
/health/live/
/health/ready/
/health/dependencies/
/dashboard/help/
/api/v1/docs/
```

La documentación API puede estar protegida en producción mediante `VINOVA_API_DOCS_PUBLIC=False`.

## Construcción del ZIP limpio

```bash
python scripts/build_release_zip.py
```

El script excluye secretos, repositorios Git, entornos virtuales, cachés, SQLite, logs, backups, certificados y contenido real de `media/` o `private/`; luego vuelve a abrir el ZIP, valida sus rutas y genera `.sha256`.

## Documentación relevante

- `docs/V0_23_RELEASE_STABILIZATION.md`
- `docs/CHECKLIST_V0_23_RELEASE_STABILIZATION.md`
- `docs/UPGRADE_V0_22_TO_V0_23.md`
- `docs/RELEASE_NOTES_V0_23.md`
- `docs/VALIDATION_V0_23.md`
- `docs/INSTALACION.md`
- `docs/PRODUCCION.md`
- `docs/SEGURIDAD.md`
- `docs/API.md`
- `docs/BACKUPS.md`
- `docs/EMERGENCY_RECOVERY.md`

## Alcance pendiente

v0.23 sigue pendiente de validación visual y operativa completa en el Docker Desktop/WSL de destino. No es v1.0 y no incluye Postventa, Taller, Mantenimiento, Agenda técnica ni integración oficial real con el SRI.

## Commit sugerido

```bash
git add .
git commit -m "chore(release): estabilizar Vinova Pro v0.23"
```
