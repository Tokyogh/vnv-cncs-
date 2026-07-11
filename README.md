# Vinova Pro v0.13 — Reportes empresariales

Vinova Pro es una plataforma web empresarial modular para gestión automotriz: página pública, vehículos, clientes, inventario, ventas, documentos, multimedia, notificaciones, facturación, reportes, usuarios, roles, permisos y operación interna.

## Versión actual

`v0.13_reportes_empresariales`

Incluye todo lo anterior hasta `v0.12` y agrega:

- centro interno de reportes en `/dashboard/reports/`;
- reportes de ventas, sucursales, vehículos, inventario, movimientos de stock, facturación, clientes, productos y actividad;
- filtros por fecha, sucursal y búsqueda;
- exportación CSV;
- exportación Excel `.xlsx`;
- vista imprimible para guardar como PDF desde el navegador;
- API REST básica de reportes;
- registro auditable de exportaciones con `ReportExportJob`;
- punto preparado para reportes pesados con Celery.

## Aplicación local con Docker

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_demo_organization
docker compose run --rm web python manage.py seed_demo_vehicles
docker compose run --rm web python manage.py seed_demo_customers
docker compose run --rm web python manage.py seed_demo_inventory
docker compose run --rm web python manage.py seed_demo_sales
docker compose run --rm web python manage.py seed_demo_documents
docker compose run --rm web python manage.py seed_demo_notifications
docker compose run --rm web python manage.py seed_demo_invoices
docker compose up
```

## Rutas principales

- `/` — portada pública.
- `/vehicles/` — catálogo público.
- `/accounts/profile/` — perfil del usuario.
- `/dashboard/` — entrada interna por rol.
- `/dashboard/admin/` — dashboard administrador.
- `/dashboard/billing/` — dashboard facturación.
- `/dashboard/vehicles/` — gestión interna de vehículos.
- `/dashboard/customers/` — gestión de clientes.
- `/dashboard/inventory/` — inventario.
- `/dashboard/sales/` — ventas, cotizaciones y reservas.
- `/dashboard/documents/` — documentos y recursos multimedia.
- `/dashboard/notifications/` — bandeja de notificaciones.
- `/dashboard/invoices/` — facturación y comprobantes.
- `/dashboard/reports/` — reportes empresariales.
- `/api/reports/summary/` — resumen API de reportes.

## Nota sobre datos

Los datos operativos se guardan en PostgreSQL. Los comandos `seed_demo_*` crean registros demo en base de datos. No son tablas HTML estáticas.


## Versión actual

`v0.12_invoices_billing` agrega facturación interna, comprobantes, pagos aplicados, vista imprimible, numeración por sucursal y corrige `/dashboard/` + estilos de perfil.

## Versiones

- **v0.11 Role Dashboards:** separación de dashboards por rol, enrutador `/dashboard/` y navegación interna por permisos.
