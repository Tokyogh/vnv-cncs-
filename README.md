# Vinova Pro v0.23.1 — Automatización QA empresarial

Vinova Pro es una plataforma empresarial modular para gestión automotriz. La versión `0.23.1` conserva la estabilización de v0.23 e incorpora un QA Bot seguro para automatizar las verificaciones previas a una actualización o release. No agrega un módulo empresarial grande, no inicia Postventa y no avanza a v1.0.

## Versión actual

- Identificador: `v0.23.1_qa_automation`.
- Base de actualización: `v0.23_release_stabilization`.
- Python objetivo: 3.12.
- Django: `>=5.2,<5.3`.
- Despliegue: Docker Compose, PostgreSQL 16, Redis 7, Celery, Gunicorn y Nginx.
- QA: contenedores aislados, PostgreSQL temporal, Redis temporal y cola Celery `qa`.

## QA Bot

La automatización ofrece tres perfiles cerrados:

- `quick`: Django check, Ruff, migraciones no generadas, rutas/preparación estática y pruebas esenciales.
- `full`: añade OpenAPI, dependencias instaladas y Pytest completo.
- `release`: añade `check --deploy`, PostgreSQL temporal, migraciones reales, seeds idempotentes, Nginx HTTP/HTTPS, JavaScript y ZIP limpio con SHA-256.

El panel y la API interna no aceptan comandos personalizados. Los resultados se sanean antes de almacenarse y los reportes JSON/HTML permanecen en `private/qa_reports` mediante un volumen dedicado.

## Un solo comando

Windows PowerShell:

```powershell
.\scripts\vinova-qa.ps1 -Profile quick
.\scripts\vinova-qa.ps1 -Profile full
.\scripts\vinova-qa.ps1 -Profile release
```

Linux o WSL:

```bash
./scripts/vinova-qa.sh quick
./scripts/vinova-qa.sh full
./scripts/vinova-qa.sh release
```

Los scripts preparan la instalación local con el overlay QA, levantan el panel y los Workers requeridos, crean una base PostgreSQL temporal autorizada, ejecutan el perfil y eliminan la base temporal al finalizar.

## Panel empresarial

Para habilitar ejecuciones desde el panel:

```bash
docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa up -d web celery_worker celery_beat qa_worker
```

Después abre:

```text
/dashboard/quality/
```

Permisos:

- `quality.view`: consulta historial y evidencia.
- `quality.run`: inicia perfiles predefinidos.

El auditor recibe solo lectura. El administrador general y superadmin pueden ejecutar. Cada solicitud y resultado relevante queda auditado. Las ejecuciones abandonadas se cierran automáticamente y la evidencia detallada tiene retención configurable sin eliminar el historial resumido.

## API interna

La API es exclusivamente de sesión, requiere CSRF en escritura y no admite clientes API de servicio:

```text
GET  /api/v1/quality/runs/
POST /api/v1/quality/runs/execute/
GET  /api/v1/quality/runs/<uuid>/
```

El único cuerpo aceptado para ejecución es:

```json
{"profile": "quick"}
```

También se aceptan `full` y `release`.

## Actualización desde v0.23

Conserva `.env`, base PostgreSQL, `media/`, `private/`, certificados y volúmenes:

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

No uses `docker compose down -v` en una actualización normal. El procedimiento completo y rollback están en `docs/UPGRADE_V0_23_TO_V0_23_1.md`.

## Controles heredados de v0.23

- `check_release_readiness` para rutas, plantillas, CSP, versiones, Celery, Compose, Nginx, documentación y almacenamiento privado.
- ZIP limpio con verificación de entradas y SHA-256.
- CSP sin scripts inline, accesibilidad de teclado y foco.
- OpenAPI versionado, API segura, webhooks con protección SSRF y colas separadas.
- Backups privados, Celery, Redis, healthchecks y hardening de producción.

## Documentación relevante

- `docs/V0_23_1_QA_AUTOMATION.md`
- `docs/CHECKLIST_V0_23_1_QA_AUTOMATION.md`
- `docs/UPGRADE_V0_23_TO_V0_23_1.md`
- `docs/RELEASE_NOTES_V0_23_1.md`
- `docs/VALIDATION_V0_23_1.md`
- `docs/manuals/manual-qa-bot-release.md`
- `docs/V0_23_RELEASE_STABILIZATION.md`
- `docs/PRODUCCION.md`
- `docs/SEGURIDAD.md`
- `docs/API.md`

## Alcance pendiente

v0.23.1 sigue siendo una versión previa al release empresarial. El siguiente hito continúa siendo v1.0, después de validar esta base en Docker Desktop/WSL. Postventa, Taller, Mantenimiento y Agenda técnica permanecen posteriores a v1.0 y requieren autorización explícita.

## Commit sugerido

```bash
git add .
git commit -m "chore(qa): automatizar validaciones empresariales en Vinova Pro v0.23.1"
```
