# F19 — Matriz de permisos y alcance

## Citas comerciales

| Permiso | Operación | Alcance |
|---|---|---|
| `appointments.view` | listar y abrir solicitudes | sucursal global o asignada |
| `appointments.manage` | crear por teléfono/presencial, asignar, proponer y cambiar estados | sucursal global o asignada |
| `appointments.contact` | registrar intento y resultado de contacto | sucursal global o asignada |
| `appointments.approve` | confirmar o rechazar | sucursal global o asignada |
| `appointments.configure` | disponibilidad por sede; tipos requieren alcance global | sucursal o global según recurso |
| `appointments.report` | consultar métricas/reportes previstos | sucursal global o asignada |
| `portal.access` | crear y consultar citas propias | ownership `Customer.account` |

La creación del cliente no omite verificación de contacto. Aprobar una cita ordinaria no requiere doble autorización.

## Operaciones críticas

| Permiso | Operación | Control adicional |
|---|---|---|
| `approvals.view` | ver solicitudes revisables | sucursal o global |
| `approvals.request` | capacidad nominal de solicitar | la política exige además su permiso específico |
| `approvals.review` | aprobar o rechazar | persona distinta, MFA, contraseña actual, vigencia y scope |
| `approvals.execute` | reservado para políticas que separen ejecución manual | el ejecutor actual se dispara al completar quorum |
| `approvals.manage` | administración conceptual existente | no concede automáticamente revisión ni quorum Owner |
| `approvals.configure_quorum` | cambiar mínimo permitido | solo `admin_general` global o superusuario, MFA, reautenticación y motivo |
| `security.manage` | solicitar cambio del modo Staff Access | debe ser global |

`admin_general` recibe el catálogo completo mediante `seed_roles`; `superadmin` recibe todos los permisos sembrados. Los demás roles no reciben permisos críticos nuevos de forma implícita.

## Separación de responsabilidades

- solicitante y aprobadores son distintos;
- cada aprobador cuenta una sola vez por constraint de base de datos;
- la política define permiso del solicitante y permiso de los aprobadores;
- permisos, cuenta activa y alcance se revalidan antes de ejecutar;
- el Owner solo puede reducir políticas con `is_reducible_by_owner=True` y nunca por debajo de `owner_minimum`.

