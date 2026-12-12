# Roles y permisos

> **Propósito.** Describe RBAC, alcance por sucursal, vigencia y ownership para
> administradores, desarrollo, QA y Seguridad. La fuente ejecutable prevalece;
> ocultar controles en UI no concede ni revoca acceso. **Estado:** vigente.

Fuente ejecutable: `apps/accounts/management/commands/seed_roles.py`. El corte
actual contiene 13 roles y 75 `PermissionCode`.

Vinova Pro combina usuario, uno o más roles, sucursal, vigencia temporal, ownership, estado y permisos por código. Un permiso visible en la interfaz no sustituye la autorización del backend.

## Administración

- Login: `/accounts/login/`.
- Trabajadores: `/accounts/users/`; lista nombre, identificador interno,
  contacto, cargo/roles, sucursal, estado y último acceso, con filtros de rol,
  sucursal y estado. Las cuentas solo cliente no aparecen.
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

## Alcance efectivo

Un permiso solo es efectivo si cuenta, rol y asignación están activos y la
ventana `starts_at`/`expires_at` está vigente. Una asignación con sucursal solo
cubre esa sede; `branch=NULL` es global. Recursos cliente agregan ownership por
expediente. Cuentas inactivas no conservan bypass de dominio, incluso si tienen
el flag Django de superusuario.

## Acceso Staff basado en riesgo

RBAC sigue siendo obligatorio aunque la política adaptativa permita una sesión.
En modo `enforce`, una cuenta Staff fuera de las CIDR confiables no entra a
paneles ni APIs privilegiadas hasta obtener una aprobación temporal para su
sesión, IP y señal de navegador. La decisión requiere una cuenta distinta, de
rango superior, con 2FA verificado y permiso global
`security.approve_staff_access`; se impiden autoaprobaciones y rangos iguales.

La política se entrega en `off`. Antes de activar `enforce` deben probarse red o
VPN, aprobadores, expiración/revocación y el comando de recuperación documentado
en [acceso Staff adaptativo](seguridad-avanzada/08-acceso-staff-adaptativo.md).

## Agendamiento y aprobaciones críticas F19

Las citas separan lectura, gestión, contacto humano, confirmación, configuración
y reporte mediante `appointments.view`, `appointments.manage`,
`appointments.contact`, `appointments.approve`, `appointments.configure` y
`appointments.report`. Todos aplican alcance global o por sucursal. El cliente
solo usa `portal.access` y ownership sobre `Customer.account`.

El motor crítico añade `approvals.view`, `approvals.request`,
`approvals.review`, `approvals.execute` y `approvals.configure_quorum`. Estos
permisos no se intercambian: solicitar no permite aprobar, revisar no permite
configurar quorum y ningún permiso permite autoaprobar. Cada política vuelve a
validar su permiso específico antes de ejecutar.

El cambio global de Staff Access usa `security.manage` para solicitar y
`approvals.review` para dos decisiones independientes. Solo un `admin_general`
global o superusuario con `approvals.configure_quorum`, MFA, contraseña actual y
motivo puede reducir una política expresamente reducible dentro de su mínimo.
La matriz focal está en
[`f19-agendamiento-seguridad/05-matriz-permisos.md`](f19-agendamiento-seguridad/05-matriz-permisos.md).

## Capacidades F20/F21

- `sri.manage` es global y permite administrar únicamente la base SRI cuando
  el flag de instalación está activo; la validación XSD de F21 no habilita
  firma, transporte ni producción.
- `notifications.view`, `notifications.send` y
  `notifications.manage_templates` separan lectura, envío y administración de
  plantillas. El worker revalida preferencia y alcance antes de salir.
  El adaptador SMTP QA y el contrato WhatsApp F21 reutilizan estos permisos y
  no crean una vía alternativa de entrega.
- `analytics.view` y `analytics.export` conservan el alcance de sucursal para
  indicadores de inventario; exportar no permite modificar stock.
- `branches.manage` habilita la lectura del onboarding calculado para las sedes
  accesibles, no concede permisos sobre cada módulo faltante.
- `documents.manage` permite iniciar el ciclo documental, pero una descarga
  privada continúa exigiendo el permiso correspondiente y una inspección
  liberada cuando la política de cuarentena aplica.
  ClamAV confirma limpieza técnica, pero no sustituye autorización, ownership
  ni `documents.download_private`.

Los datos tributarios y las comunicaciones externas son sensibles: pertenecer
a Staff o ver un enlace no sustituye estos permisos ni su alcance.

La matriz exhaustiva rol × permiso × operación × módulo × recurso × sucursal,
incluidas pruebas y ambigüedades conservadas, está en
[`auditoria-integral/04-matriz-rbac.md`](auditoria-integral/04-matriz-rbac.md).
