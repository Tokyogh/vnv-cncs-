# Vinova Pro 2.0.0

Vinova Pro es una plataforma empresarial de gestión automotriz para una organización con múltiples sucursales, usuarios, roles y departamentos. Incluye CRM, clientes, vehículos, inventario, ventas, pagos, facturación, documentos, reportes, analítica, auditoría, continuidad y módulos opcionales.

## Stack

Python 3.12, Django, Django REST Framework, PostgreSQL, Redis, Celery, Gunicorn, Nginx, Docker Compose, HTMX y Alpine.js.

## Inicio rápido

```bash
cp .env.example .env
# Configure secretos únicos antes de cargar datos reales.
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose run --rm web python manage.py seed_help_center
docker compose run --rm web python manage.py createsuperuser
docker compose up -d
```

Aplicación local: `http://localhost:8000`.

## Documentación

El índice oficial está en [`docs/README.md`](docs/README.md).

- Instalación: [`docs/INSTALACION.md`](docs/INSTALACION.md)
- Producción: [`docs/PRODUCCION.md`](docs/PRODUCCION.md)
- Configuración: [`docs/CONFIGURACION.md`](docs/CONFIGURACION.md)
- Roles y permisos: [`docs/ROLES_PERMISOS.md`](docs/ROLES_PERMISOS.md)
- Módulos opcionales: [`docs/MODULOS.md`](docs/MODULOS.md)
- Operación: [`docs/OPERACION.md`](docs/OPERACION.md)
- Seguridad: [`docs/SECURITY.md`](docs/SECURITY.md)
- Backups y recuperación: [`docs/BACKUPS.md`](docs/BACKUPS.md)
- Actualización: [`docs/ACTUALIZACION.md`](docs/ACTUALIZACION.md)
- Cambios: [`docs/CHANGELOG.md`](docs/CHANGELOG.md)

## Verificación

```bash
docker compose exec web python manage.py check
docker compose exec web python manage.py check_celery
docker compose run --rm --no-deps web python manage.py check_release_readiness --strict
```

No use `docker compose down -v` durante una actualización. Nunca incorpore `.env`, credenciales, certificados, datos, media, almacenamiento privado o backups reales al repositorio.
