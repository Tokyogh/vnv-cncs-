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
