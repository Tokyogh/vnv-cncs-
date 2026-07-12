# Vinova Pro v0.22 — Ayuda interna y documentación final

Vinova Pro es una plataforma empresarial modular para gestión automotriz. Esta entrega conserva todo lo construido hasta v0.21 e incorpora un Centro de ayuda integrado, manuales por rol, ayuda contextual, modo capacitación, checklists operativos y documentación versionada.

## Versión actual

`v0.22_help_center_documentation`

Base utilizada: `v0.21_api_integrations_bi`.

## Cambios principales

- Nueva app `apps/help_center/`.
- Centro interno en `/dashboard/help/`.
- 9 categorías, 16 artículos y 8 checklists iniciales.
- Manuales de administrador, vendedor, inventario, facturación, importaciones, CRM, seguridad, auditoría, privacidad, backups e integraciones.
- Búsqueda que respeta permisos y roles.
- Ayuda contextual conectada a nombres de URL reales.
- Modo capacitación individual.
- Progreso de checklists independiente por usuario.
- Auditoría de preferencias y progreso.
- Vista imprimible para guardar manuales como PDF desde el navegador.
- Documentación Markdown en `docs/manuals/`.
- Permisos `help.view` y `help.manage`.
- Actualización idempotente mediante `seed_help_center`.

## Actualización local desde v0.21

Conserva `.env`, `media/`, `private/`, certificados y volúmenes:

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

No uses `docker compose down -v` salvo que quieras borrar deliberadamente la base y los volúmenes.

## Pruebas iniciales

```bash
docker compose exec web python manage.py check
docker compose exec web python manage.py check_celery
docker compose exec web python manage.py seed_help_center
```

Abre:

```text
/dashboard/help/
/dashboard/help/search/
```

Activa el modo capacitación y visita alguno de estos módulos:

```text
/dashboard/vehicles/
/dashboard/leads/
/dashboard/inventory/
/dashboard/invoices/
/dashboard/security/
/dashboard/continuity/
/dashboard/integrations/
```

## Permisos

- `help.view`: consultar el Centro de ayuda.
- `help.manage`: administrar contenido editorial.

Los roles internos reciben `help.view` mediante `seed_roles`. El rol `cliente` no recibe acceso. Además, cada artículo puede exigir permisos funcionales y códigos de rol específicos.

## Contenido y edición

```bash
docker compose exec web python manage.py seed_help_center
```

El comando es idempotente y puede ejecutarse después de cada actualización. Los administradores pueden adaptar artículos y checklists desde Django Admin; una ejecución posterior del seed restablece el contenido base de los slugs incluidos en la versión.

## Producción

```bash
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d --remove-orphans
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml exec web python manage.py seed_roles
docker compose -f docker-compose.prod.yml exec web python manage.py seed_api_scopes
docker compose -f docker-compose.prod.yml exec web python manage.py seed_help_center
```

`app_init` ejecuta checks, migraciones y `collectstatic` una sola vez antes de Web, Worker y Beat. Los seeds se ejecutan de forma explícita y son idempotentes.

## Validación

```bash
python manage.py check --settings=config.settings.test
python manage.py makemigrations --check --dry-run --settings=config.settings.test
pytest -q
python manage.py check --deploy --settings=config.settings.production
```

## Documentación

- `docs/V0_22_HELP_CENTER_DOCUMENTATION.md`
- `docs/CHECKLIST_V0_22_HELP_DOCUMENTATION.md`
- `docs/manuals/README.md`
- `docs/INSTALACION.md`
- `docs/PRODUCCION.md`
- `docs/SEGURIDAD.md`
- `docs/API.md`
- `docs/BACKUPS.md`

## Commit sugerido

```bash
git add .
git commit -m "feat(help): agregar centro de ayuda y documentacion v0.22"
```
