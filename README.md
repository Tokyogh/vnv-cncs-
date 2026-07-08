# Vinova Pro v0.3.1 Functional Core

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


## v0.3 Functional Core

Esta versión agrega gestión funcional de empresas y sucursales, corrige la ruta principal para que `/` sea dashboard y separa el perfil en `/accounts/profile/`.

También ajusta la regla de sucursal: la sucursal principal del usuario es opcional, pero los roles operativos deben asignarse con sucursal para mantener trazabilidad en ventas, facturación, inventario y atención.

Comandos recomendados al actualizar desde v0.2:

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_demo_organization
docker compose up
```

Rutas principales:

- `/` Dashboard operativo
- `/accounts/profile/` Perfil
- `/accounts/users/` Usuarios y roles
- `/companies/` Empresas
- `/branches/` Sucursales
- `/vehicles/` Catálogo vehicular interno

Más detalles en `docs/V0_3_FUNCTIONAL_CORE.md`.

## v0.3.1 Corrección de paquete

Esta revisión corrige detalles detectados al revisar el ZIP de v0.3:

- Las pruebas automatizadas quedan alineadas con la regla nueva: los roles operativos requieren sucursal al asignarse.
- `config.settings.test` usa caché local en memoria para que las pruebas no dependan de Redis.
- Las pruebas pueden ejecutarse sin servicios externos usando `pytest`.
- La API de empresas y sucursales valida permisos internos antes de permitir acceso.
- El paquete entregable no debe incluir `.env`, `.git/`, `celerybeat-schedule`, cachés, bases locales, notas con credenciales ni archivos privados reales.

Verificación rápida:

```bash
docker compose run --rm web python manage.py check
docker compose run --rm web pytest
```
