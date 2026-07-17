# Vinova Pro v1.0.1

Vinova Pro es una plataforma web empresarial para gestión automotriz construida con Django, PostgreSQL, Redis, Celery, HTMX y Docker Compose. La versión 1.0.1 es una actualización correctiva centrada en estabilidad responsive, validación de permisos y robustez del Deployment Smoke Bot.

## Estado de la versión

- Actualización correctiva sin migraciones nuevas ni cambios incompatibles de base de datos.
- Validación local previa al cambio de versión: QA completo, QA de release, smoke de lectura y demo con escritura/cleanup.
- Smoke local de lectura: 13 aprobados, 3 advertencias locales, 0 fallidos, `deployment_ready=true`.
- Smoke demo local: 20 aprobados, 1 advertencia local, 0 fallidos; 7 recursos neutralizados correctamente.
- La validación local final bajo v1.0.1 quedó aprobada: smoke de lectura con 13 controles aprobados y demo de escritura con 20 controles aprobados; los 7 recursos creados quedaron neutralizados correctamente. Staging real y producción permanecen pendientes.

## Instalación y actualización

- Instalación: `docs/INSTALACION.md`
- Producción: `docs/PRODUCCION.md`
- Actualización desde v1.0.0: `docs/UPGRADE_V1_0_0_TO_V1_0_1.md`
- Rollback: `docs/ROLLBACK_V1_0_1.md`
- Release notes: `docs/RELEASE_NOTES_V1_0_1.md`
- Evidencia de validación: `docs/VALIDATION_V1_0_1.md`

Los documentos históricos de v1.0.0 se conservan sin sobrescribirse.


## Entrega maestra y staging

- Staging: `docs/STAGING_DEPLOYMENT_V1_0_1.md`
- Validación staging: `docs/STAGING_VALIDATION_V1_0_1.md`
- Producción: `docs/PRODUCTION_READINESS_V1_0_1.md`
- Operaciones y seguridad: `docs/OPERATIONS_V1_0_1.md`, `docs/SECURITY_CONFIGURATION_V1_0_1.md`
- Escaneo Trivy: `docs/SECURITY_SCANNING_TRIVY.md`
- Proyectos posteriores: `docs/NEXT_PROJECTS_ROADMAP.md`

Use `docker-compose.prod.yml` junto con `docker-compose.staging.yml`; no use el override de staging de forma aislada.

## QA

Windows:

```bat
scripts\qa-e2e.cmd documents
scripts\qa-e2e.cmd all
scripts\qa-full.cmd
scripts\qa-release.cmd
scripts\qa-deployment-smoke-roles-local.cmd
```

Linux/WSL:

```bash
./scripts/qa-e2e.sh documents
./scripts/qa-e2e.sh all
./scripts/qa-full.sh
./scripts/qa-release.sh
```

Escenarios permitidos: `public`, `tls`, `assets`, `health`, `auth`, `navigation`, `security`, `roles`, `customers`, `vehicles`, `inventory`, `sales`, `documents`, `accessibility`, `cleanup`, `demo` y `all`.

### Escaneo de seguridad opcional con Trivy

Windows:

```powershell
.\scripts\security-scan-trivy.ps1 -Target filesystem
```

Linux/WSL:

```bash
./scripts/security-scan-trivy.sh filesystem
```

Para validar específicamente la imagen NGINX con build sin caché, UID 101 y gates Trivy:

```powershell
.\scripts\validate-nginx-security.ps1
```

```bash
./scripts/validate-nginx-security.sh
```

La base está fijada a `ghcr.io/nginx/nginx-unprivileged:1.30.4-alpine3.24@sha256:dcea25a6593307a74b09e59a47f8695c4d56943750e45add532ae0bf8b24bfd6`. Los reportes se guardan en `security-reports/`, ruta ignorada por Git y excluida del ZIP de entrega. El archivo local `nd.txt` se conserva en el proyecto de trabajo, pero el empaquetador lo excluye de la entrega. El build y los resultados Trivy solo se consideran aprobados cuando exista salida real del host Docker.

## Seguridad de actualización

Conserva siempre `.env`, `media/`, `private/`, backups, certificados y claves externas. No uses `docker compose down -v` durante una actualización. No cambies `SECRET_KEY` ni `VINOVA_API_TOKEN_PEPPER` sin un procedimiento de rotación.

## QA post-despliegue

El runner externo `scripts/qa-deployment-smoke.*` valida instalaciones reales en modos `production`, `staging` y `demo` sin mezclarse con los E2E aislados. Consulta `docs/DEPLOYMENT_SMOKE_BOT.md`.
