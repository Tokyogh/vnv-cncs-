# Vinova Pro v0.10 — Notificaciones internas y UX de búsqueda

Vinova Pro es una plataforma web empresarial modular para gestión automotriz: vehículos, clientes, inventario, ventas, documentos, multimedia, usuarios, roles, permisos y operación interna.

## Versión actual

`v0.10_notifications_search_ux`

Incluye todo lo anterior hasta `v0.9` y agrega:

- módulo interno de notificaciones;
- bandeja de mensajes para usuarios internos;
- envío de mensajes a usuarios y clientes;
- plantillas reutilizables administrables desde la web;
- lectura y archivado trazables;
- API REST de notificaciones;
- endpoints internos de búsqueda;
- mejora progresiva de selects grandes con buscador;
- permisos nuevos para notificaciones.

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
docker compose up
```

## Rutas principales

- `/` — portada pública.
- `/vehicles/` — catálogo público.
- `/dashboard/` — dashboard interno.
- `/dashboard/vehicles/` — gestión interna de vehículos.
- `/dashboard/customers/` — gestión de clientes.
- `/dashboard/inventory/` — inventario.
- `/dashboard/sales/` — ventas, cotizaciones y reservas.
- `/dashboard/documents/` — documentos y recursos multimedia.
- `/dashboard/notifications/` — bandeja de notificaciones.
- `/dashboard/notifications/compose/` — enviar notificación.
- `/dashboard/notifications/templates/` — plantillas.

## Nota sobre datos

Los datos operativos se guardan en PostgreSQL. Los comandos `seed_demo_*` crean registros demo en base de datos. No son tablas HTML estáticas.


## Versiones

- **v0.11 Role Dashboards:** separación de dashboards por rol, enrutador `/dashboard/` y navegación interna por permisos.
