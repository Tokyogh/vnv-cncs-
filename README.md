# Vinova Pro v1.0.0

Vinova Pro es una plataforma web empresarial para gestión automotriz construida con Django, PostgreSQL, Redis, Celery, HTMX y Docker Compose. La versión 1.0.0 consolida el alcance funcional desarrollado hasta v0.23.2.8 y cierra la estabilización QA/E2E.

## Estado de la versión

- Release QA aprobado: 17 controles, 0 advertencias y 0 fallos.
- E2E: 30 aprobados, 0 fallidos y 0 omitidos.
- Navegadores: Chromium, Firefox y WebKit.
- Pytest general: 228 aprobados; los 10 E2E se omiten allí de forma intencional y se ejecutan por separado.
- PostgreSQL y Redis de QA aislados.
- Migraciones, seeds, OpenAPI, Nginx, JavaScript y empaquetado limpio aprobados.

## Instalación y actualización

- Instalación: `docs/INSTALACION.md`
- Producción: `docs/PRODUCCION.md`
- Actualización desde v0.23.2.8: `docs/UPGRADE_V0_23_2_8_TO_V1_0_0.md`
- Rollback: `docs/ROLLBACK_V1_0_0.md`
- Release notes: `docs/RELEASE_NOTES_V1_0_0.md`
- Evidencia de validación: `docs/VALIDATION_V1_0_0.md`

## QA

Windows:

```bat
scripts\qa-e2e.cmd documents
scripts\qa-e2e.cmd all
scripts\qa-full.cmd
scripts\qa-release.cmd
```

Linux/WSL:

```bash
./scripts/qa-e2e.sh documents
./scripts/qa-e2e.sh all
./scripts/qa-full.sh
./scripts/qa-release.sh
```

Escenarios permitidos: `public`, `auth`, `vehicles`, `customers`, `inventory`, `sales`, `documents`, `security`, `roles`, `accessibility` y `all`.

## Seguridad de actualización

Conserva siempre `.env`, `media/`, `private/`, backups, certificados y claves externas. No uses `docker compose down -v` durante una actualización. No cambies `SECRET_KEY` ni `VINOVA_API_TOKEN_PEPPER` sin un procedimiento de rotación.

## QA post-despliegue

El runner externo `scripts/qa-deployment-smoke.*` valida instalaciones reales en modos `production`, `staging` y `demo` sin mezclarse con los E2E aislados. Consulte `docs/DEPLOYMENT_SMOKE_BOT.md`.
