# Vinova Pro v1.0.1

Vinova Pro es una plataforma web empresarial para gestión automotriz construida con Django, PostgreSQL, Redis, Celery, HTMX y Docker Compose. La versión 1.0.1 es una actualización correctiva centrada en estabilidad responsive, validación de permisos y robustez del Deployment Smoke Bot.

## Estado de la versión

- Actualización correctiva sin migraciones nuevas ni cambios incompatibles de base de datos.
- Validación local previa al cambio de versión: QA completo, QA de release, smoke de lectura y demo con escritura/cleanup.
- Smoke local de lectura: 13 aprobados, 3 advertencias locales, 0 fallidos, `deployment_ready=true`.
- Smoke demo local: 20 aprobados, 1 advertencia local, 0 fallidos; 7 recursos neutralizados correctamente.
- La validación final posterior al cambio nominal a v1.0.1 debe repetirse antes de crear el ZIP completo de release.

## Instalación y actualización

- Instalación: `docs/INSTALACION.md`
- Producción: `docs/PRODUCCION.md`
- Actualización desde v1.0.0: `docs/UPGRADE_V1_0_0_TO_V1_0_1.md`
- Rollback: `docs/ROLLBACK_V1_0_1.md`
- Release notes: `docs/RELEASE_NOTES_V1_0_1.md`
- Evidencia de validación: `docs/VALIDATION_V1_0_1.md`

Los documentos históricos de v1.0.0 se conservan sin sobrescribirse.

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

## Seguridad de actualización

Conserva siempre `.env`, `media/`, `private/`, backups, certificados y claves externas. No uses `docker compose down -v` durante una actualización. No cambies `SECRET_KEY` ni `VINOVA_API_TOKEN_PEPPER` sin un procedimiento de rotación.

## QA post-despliegue

El runner externo `scripts/qa-deployment-smoke.*` valida instalaciones reales en modos `production`, `staging` y `demo` sin mezclarse con los E2E aislados. Consulta `docs/DEPLOYMENT_SMOKE_BOT.md`.
