# Roles y permisos

Vinova Pro combina usuario, uno o más roles, sucursal, vigencia temporal, ownership, estado y permisos por código. Un permiso visible en la interfaz no sustituye la autorización del backend.

## Administración

- Login: `/accounts/login/`.
- Usuarios: `/accounts/users/`.
- Roles: `/accounts/roles/`.
- Los roles pueden ser globales o limitarse a una sucursal.
- Las asignaciones pueden tener inicio, fin y estado activo.
- Solo permisos globales autorizados administran configuración transversal, seguridad, continuidad, SRI y QA.

## Roles base

`seed_roles` mantiene estos 13 códigos de rol oficiales: `superadmin`, `admin_general` (administrador general), `admin_sucursal` (administrador de sucursal), `gerente_comercial`, `jefe_inventario`, `vendedor`, `asesor_postventa`, `facturacion`, `bodega`, `marketing`, `soporte_cliente`, `auditor` y `cliente`. `superadmin` es un rol sembrado distinto del indicador Django `is_superuser`; no se deben tratar como equivalentes sin revisar el control de autorización de cada operación.

No asigne privilegios por nombre del rol desde código nuevo. Use los códigos de permiso definidos en `apps/accounts/management/commands/seed_roles.py` y aplique alcance de sucursal en selectores, vistas, API, tareas, reportes y exportaciones.

## Operación

```bash
docker compose run --rm web python manage.py seed_roles
```

El comando es idempotente. Revise periódicamente asignaciones vencidas, cuentas inactivas y roles globales. Los cambios críticos quedan registrados en auditoría.
