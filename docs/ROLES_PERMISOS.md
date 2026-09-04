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

`seed_roles` mantiene los roles oficiales: administrador general, administrador de sucursal, gerente comercial, jefe de inventario, vendedor, asesor de postventa, facturación, bodega, marketing, soporte al cliente, auditor y cliente.

No asigne privilegios por nombre del rol desde código nuevo. Use los códigos de permiso definidos en `apps/accounts/management/commands/seed_roles.py` y aplique alcance de sucursal en selectores, vistas, API, tareas, reportes y exportaciones.

## Operación

```bash
docker compose run --rm web python manage.py seed_roles
```

El comando es idempotente. Revise periódicamente asignaciones vencidas, cuentas inactivas y roles globales. Los cambios críticos quedan registrados en auditoría.
