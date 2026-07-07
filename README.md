# Vinova Pro v0.1 Base

Base empresarial Django para Vinova Pro.

## Incluye

- Django, DRF, PostgreSQL, Redis, Celery, Docker Compose, Mailpit y MinIO.
- Estructura modular por apps.
- Usuario personalizado.
- Roles múltiples por usuario mediante `UserRole`.
- Permisos granulares mediante `PermissionCode`.
- Dashboard base.
- Catálogo de vehículos.
- Modal de vehículo con galería, vista 3D opcional, fallback tipo slide y especificaciones por partes con imagen.
- API REST inicial para usuarios, roles y vehículos.
- Auditoría base.

## Inicio local

```bash
cp .env.example .env
docker compose build
docker compose up -d db redis mailpit
docker compose run --rm web python manage.py makemigrations accounts companies branches vehicles audit
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py createsuperuser
docker compose up
```

App: http://localhost:8000  
Swagger: http://localhost:8000/api/docs/  
Mailpit: http://localhost:8025

El ZIP de Vinova base se usa como referencia funcional, no como base directa.


## Vinova Pro v0.2 - Auth & Roles

Esta versión agrega la primera interfaz interna propia para usuarios y roles:

- Login por usuario o correo.
- Bloqueo temporal por intentos fallidos.
- Panel `/accounts/users/`.
- Crear y editar usuarios internos.
- Activar/desactivar usuarios.
- Asignar múltiples roles por usuario.
- Roles globales o por sucursal.
- Restablecer contraseña desde el panel.
- Auditoría base para acciones de usuarios y roles.
- Admin de Django con nombres más profesionales en español.

Después de reemplazar/actualizar el código, ejecuta:

```bash
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose up
```

Más detalles en `docs/AUTH_ROLES.md`.
