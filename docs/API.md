# API REST

Endpoints iniciales: `/api/users/`, `/api/roles/`, `/api/vehicles/`. Documentación Swagger en `/api/docs/`.


## Clientes v0.6

Endpoints internos protegidos por permisos:

```txt
/api/customers/
/api/customer-notes/
/api/customer-interests/
```

Permisos requeridos:

```txt
customers.view para listar/ver clientes.
customers.manage para crear, editar, notas e intereses.
```

## v0.7 Inventario

Endpoints internos protegidos por sesión y permisos:

```txt
/api/inventory-categories/
/api/inventory-items/
/api/inventory-stock/
/api/inventory-stock/low-stock/
/api/inventory-movements/
```

Permisos:

- Lectura: `inventory.view` o `inventory.manage_stock`.
- Escritura: `inventory.manage_stock`.

Los movimientos creados por API actualizan stock mediante servicios de negocio; no deben insertarse directamente en la base porque se perdería trazabilidad.

## Auditoría v0.16

Endpoints de solo lectura protegidos por autenticación y `audit.view`:

- `GET /api/audit-logs/`
- `GET /api/audit-logs/<event_uuid>/`
- `GET /api/security-alerts/`
- `GET /api/security-alerts/<alert_uuid>/`

Filtros principales: acción, categoría, severidad, resultado, usuario, sucursal, tipo de objeto y estado de alerta. No existen operaciones POST/PATCH/DELETE para logs o alertas en la API v0.16.

## CRM y analítica v0.17

Endpoints CRM protegidos por sesión:

```text
GET/POST /api/leads/
GET/PATCH /api/leads/<id>/
GET/POST /api/lead-activities/
GET/POST /api/test-drives/
GET /api/vehicle-interactions/
```

Permisos:

- lectura CRM: `leads.view`;
- escritura CRM: `leads.manage`;
- analítica: `analytics.view`;
- dataset BI: `analytics.export`.

Endpoints analíticos:

```text
GET /api/commercial-analytics/summary/
GET /api/commercial-analytics/leads-dataset/
```

El dataset BI evita correo, teléfono, WhatsApp, mensajes y notas internas. Para exportar información de contacto se usa el módulo CRM con `leads.export`.

## v0.18 Continuidad y protección de datos

Endpoints de solo lectura protegidos por permisos:

- `GET /api/backup-policies/`
- `GET /api/backups/`
- `GET /api/restore-drills/`
- `GET /api/privacy-consents/`
- `GET /api/data-subject-requests/`
- `GET /api/data-exports/`
- `GET /api/retention-policies/`

Los archivos de backup y exportaciones personales no se exponen mediante estos endpoints. Las descargas utilizan vistas privadas con permisos específicos y auditoría.

## v0.19 Seguridad y hardening

Endpoints de solo lectura protegidos por `security.view`:

- `GET /api/security-policies/`
- `GET /api/security-sessions/`

Las referencias de sesión e IP se devuelven truncadas o transformadas; no se expone la clave real de sesión ni la dirección IP en texto claro. La API aplica throttling global por usuario y por cliente anónimo.

## v0.20 Producción y DevOps

Endpoints operativos:

- `GET /health/live/`: liveness público y mínimo.
- `GET /health/ready/`: readiness público sin detalles.
- `GET /health/dependencies/`: diagnóstico para usuarios staff.

En producción, `GET /api/schema/` y `GET /api/docs/` requieren usuario administrador cuando `VINOVA_API_DOCS_PUBLIC=False`.
