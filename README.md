# Vinova Pro v0.8 Sales Operations

Base empresarial Django para Vinova Pro.

Vinova Pro se construye como plataforma web empresarial automotriz. Desde v0.4.1.1 queda separada en dos capas:

1. **Página pública tipo concesionaria** para visitantes, clientes y catálogo vehicular.
2. **Área interna empresarial** para staff autorizado: dashboard, usuarios, roles, empresas, sucursales y futuros módulos operativos.

## Incluye

- Django, DRF, PostgreSQL, Redis, Celery, Docker Compose, Mailpit y MinIO.
- Estructura modular por apps.
- Usuario personalizado.
- Roles múltiples por usuario mediante `UserRole`.
- Permisos granulares mediante `PermissionCode`.
- Portada pública en `/`.
- Dashboard interno protegido en `/dashboard/`.
- Perfil del usuario en `/accounts/profile/` sin exponer navegación administrativa a usuarios comunes.
- Catálogo público de vehículos en `/vehicles/`.
- Modal de vehículo con galería, vista 3D opcional, fallback tipo slide y especificaciones por partes con imagen.
- Gestión inicial de empresas y sucursales para staff autorizado.
- API REST inicial para usuarios, roles, empresas, sucursales y vehículos.
- Auditoría base.

## Inicio local

```bash
cp .env.example .env
docker compose build
docker compose up -d db redis mailpit
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_demo_organization
docker compose run --rm web python manage.py createsuperuser
docker compose up
```

App pública: http://localhost:8000  
Dashboard interno: http://localhost:8000/dashboard/  
Admin Django: http://localhost:8000/admin/  
Swagger: http://localhost:8000/api/docs/  
Mailpit: http://localhost:8025

## Rutas principales

- `/` Portada pública de concesionaria.
- `/vehicles/` Catálogo público de vehículos disponibles.
- `/accounts/login/` Login propio del sistema.
- `/accounts/profile/` Perfil del usuario.
- `/dashboard/` Dashboard interno con permiso `dashboard.view`.
- `/accounts/users/` Gestión de usuarios y roles con permiso `accounts.manage_users`.
- `/companies/` Gestión de empresas con permiso `companies.manage`.
- `/branches/` Gestión de sucursales con permiso `branches.manage`.

## Actualizar desde v0.3.1

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_demo_organization
docker compose up
```

No uses `docker compose down -v` salvo que quieras borrar los volúmenes y la base de datos local.

## Pruebas

```bash
docker compose run --rm web python manage.py check
docker compose run --rm web pytest
```

## Notas de producto

- Vinova Lite / web_carros se usa únicamente como referencia funcional.
- El diseño público de v0.4.1.1 deja atrás el estilo futurista y se orienta a una concesionaria formal.
- Los usuarios comunes no ven navegación de staff.
- El panel interno se muestra solo a usuarios con permisos operativos o administrativos.
- Los documentos privados, facturas y archivos sensibles no deben guardarse en `static/`.
- El ZIP entregable no debe incluir `.env`, `.git/`, `venv`, `__pycache__`, bases locales, backups ni archivos privados reales.

Más detalles en `docs/V0_4_PUBLIC_HOME.md`.

## v0.5 Operación interna de vehículos

Esta versión limpia la navegación interna y agrega el módulo operativo de vehículos en `/dashboard/vehicles/`.

Cambios principales:

- Sidebar interno sin enlaces públicos redundantes.
- Catálogo público permanece en `/vehicles/`.
- Dashboard interno permanece en `/dashboard/`.
- Nuevo módulo de vehículos internos con listado, filtros, creación, edición, detalle y cambios de estado.
- Marcas y modelos base en `/dashboard/vehicles/catalog-data/`.
- Nuevo comando demo: `python manage.py seed_demo_vehicles`.

Más detalles en `docs/V0_5_VEHICLE_OPERATIONS.md`.



## v0.6 Clientes

La versión v0.6 agrega el módulo interno de clientes en `/dashboard/customers/`, separado de la web pública.

Comando demo opcional:

```bash
python manage.py seed_demo_customers
```

Rutas nuevas:

```txt
/dashboard/customers/
/api/customers/
/api/customer-notes/
/api/customer-interests/
```


## v0.7 Inventario empresarial

La versión v0.7 agrega el módulo interno de inventario en `/dashboard/inventory/`.

Incluye:

- categorías de inventario;
- artículos y servicios con SKU único;
- stock por sucursal;
- stock mínimo y alertas de reposición;
- entradas, salidas y ajustes;
- transferencias entre sucursales;
- historial de movimientos;
- auditoría de creación, edición y movimientos;
- API REST de inventario.

Comando demo opcional:

```bash
python manage.py seed_demo_inventory
```

Rutas nuevas:

```txt
/dashboard/inventory/
/dashboard/inventory/low-stock/
/dashboard/inventory/movements/
/api/inventory-categories/
/api/inventory-items/
/api/inventory-stock/
/api/inventory-movements/
```

Más detalles en `docs/V0_7_INVENTORY_OPERATIONS.md`.


## v0.8 Ventas, cotizaciones y reservas

La versión v0.8 agrega el módulo interno de ventas en `/dashboard/sales/`.

Incluye:

- cotizaciones;
- reservas;
- ventas confirmadas;
- líneas de artículos, accesorios, servicios o repuestos;
- pagos y anticipos;
- cálculo de subtotal, descuentos, IVA, total, pagado y saldo;
- historial de estados;
- validación de vehículo disponible;
- reserva de stock por sucursal;
- descuento de inventario al confirmar venta;
- auditoría de acciones comerciales;
- API REST de ventas.

Comando demo opcional:

```bash
python manage.py seed_demo_sales
```

Rutas nuevas:

```txt
/dashboard/sales/
/dashboard/sales/new/
/dashboard/sales/attention/
/api/sales/
/api/sale-lines/
/api/sale-payments/
/api/sale-status-history/
```

Más detalles en `docs/V0_8_SALES_OPERATIONS.md`.


## v0.9 Documentos, multimedia y uploads

Agrega biblioteca documental privada, recursos reutilizables, uploads de multimedia para vehículos, permisos documentales y API REST para documentos y assets. Ver `docs/V0_9_DOCUMENTS_MEDIA_UPLOADS.md`.
