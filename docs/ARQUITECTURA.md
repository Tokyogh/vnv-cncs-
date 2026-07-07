# Arquitectura

Cada app debe separar: `models.py`, `views.py`, `forms.py`, `services.py`, `selectors.py`, `permissions.py`, `api/`, `tests/` y `docs/`.

## Roles múltiples

Un usuario puede tener varios roles al mismo tiempo y esos roles pueden ser globales o por sucursal. Esto evita depender de un rol genérico llamado trabajador.

Roles base: superadmin, admin_general, admin_sucursal, gerente_comercial, jefe_inventario, vendedor, asesor_postventa, facturacion, bodega, marketing, soporte_cliente, auditor y cliente.

## Vehículos

El vehículo soporta galería de fotos, modelo 3D opcional, fallback visual cuando no hay 3D, recursos reutilizables y especificaciones por partes con imagen propia.
