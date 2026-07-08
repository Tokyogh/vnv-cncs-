# Vinova Pro v0.3 Functional Core

Esta versión prioriza funcionalidad y reglas de negocio antes del rediseño visual definitivo.

## Correcciones incluidas

- `/` queda como dashboard operativo.
- `/accounts/profile/` queda como perfil del usuario autenticado.
- La sucursal principal del usuario es opcional.
- Los roles operativos requieren sucursal específica al asignarse:
  - Administrador de sucursal
  - Jefe de inventario
  - Vendedor
  - Asesor de postventa
  - Facturación
  - Bodega / stock
- Se agrega helper `user_operational_branch(user)` para que ventas, facturas e inventario puedan determinar la sucursal operativa del usuario.

## Nuevo bloque funcional

### Empresas

Rutas:

- `/companies/`
- `/companies/new/`
- `/companies/<id>/`
- `/companies/<id>/edit/`

Incluye creación, edición, listado, búsqueda, datos legales, RUC, logo, colores corporativos y estado.

### Sucursales

Rutas:

- `/branches/`
- `/branches/new/`
- `/branches/<id>/`
- `/branches/<id>/edit/`

Incluye concesionarias, centros de atención, bodegas y oficinas.

Las sucursales se usarán para trazabilidad de:

- ventas,
- facturación,
- inventario,
- stock por sede,
- atención al cliente,
- vehículos asignados.

## API REST agregada

- `/api/companies/`
- `/api/branches/`

## Datos demo opcionales

Para cargar empresa y sucursales demo:

```bash
docker compose run --rm web python manage.py seed_demo_organization
```

## Comandos de actualización

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_demo_organization
docker compose up
```

## Pruebas manuales recomendadas

1. Entrar a `/` y confirmar que carga el dashboard, no el perfil.
2. Entrar a `/accounts/profile/`.
3. Crear una empresa.
4. Crear una sucursal ligada a esa empresa.
5. Crear un usuario sin sucursal principal.
6. Asignarle un rol global como auditor sin sucursal.
7. Intentar asignarle rol vendedor sin sucursal: debe fallar.
8. Asignarle rol vendedor con sucursal: debe funcionar.
9. Revisar auditoría en el admin.

## Decisión de producto

El diseño visual final se deja para una fase posterior. En esta etapa se prioriza que la arquitectura, permisos, trazabilidad y módulos base funcionen correctamente.
