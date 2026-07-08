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
