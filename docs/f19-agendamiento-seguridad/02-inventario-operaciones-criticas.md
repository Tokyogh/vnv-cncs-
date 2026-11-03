# F19.11 — Inventario de operaciones críticas

## Criterio

El inventario distingue riesgo, reversibilidad, alcance y reglas empresariales ya vigentes. No se añade doble autorización de forma indiscriminada y ninguna prohibición histórica se convierte en una operación permitida.

| Operación evaluada | Clasificación | Estado F19 | Justificación |
|---|---|---|---|
| Activar Staff Access `enforce` | **Requiere doble autorización; no reducible** | Integrada | Puede bloquear el acceso administrativo global. Exige dos personas distintas, MFA, reautenticación, red confiable y ruta independiente de recuperación. |
| Cambiar Staff Access de `enforce` a `monitor` u `off` | **Requiere doble autorización; reducible por Owner** | Integrada | Relaja una defensa global. Conserva integridad, revalidación e idempotencia aunque el Owner reduzca el quorum a uno. |
| Aprobar una excepción temporal de Staff Access | **Autorización simple reforzada especializada** | Se conserva | El flujo existente liga la excepción a cuenta, sesión, IP, señal de dispositivo, vencimiento, rango y MFA. No es una configuración global ni debe duplicarse en el motor genérico. |
| Aprobar o reprogramar una cita ordinaria | **No necesita aprobación adicional** | Se conserva | Ya requiere acción humana de Staff, permiso granular, disponibilidad transaccional, sucursal e historial. Doble quorum dañaría la operación cotidiana sin riesgo proporcional. |
| Otorgar permisos administrativos críticos | **Requiere doble autorización** | Pendiente de política empresarial | Falta definir qué permisos son críticos, quién puede solicitar cada combinación y qué cambios de sucursal son válidos. No se altera RBAC sin esa decisión. |
| Cambiar alcance global o privilegiado | **Requiere doble autorización** | Pendiente de política empresarial | Debe integrarse con el servicio de asignación de roles, jerarquía y alcance; no se permite desde una ruta paralela. |
| Operaciones masivas destructivas | **Prohibida o doble autorización según operación** | Pendiente de inventario por servicio | No existe una autorización genérica para borrar. Cada caso debe conservar retención, soft-delete y restricciones de integridad. |
| Anular ventas cerradas | **Prohibida por integridad salvo flujo empresarial expreso** | No habilitada | F19 no inventa un flujo contable ni modifica registros históricos cerrados. |
| Revertir pagos | **Requiere decisión financiera y doble autorización** | No habilitada | No hay política aprobada sobre conciliación, contrapartida y evidencia; se mantiene fuera de alcance. |
| Cambios relevantes de configuración | **Owner o doble autorización según impacto** | Solo Staff Access integrado | Se evaluarán por configuración concreta; no todo ajuste empresarial es crítico. |
| Restauración o recuperación de continuidad | **Autorización simple reforzada o doble según efecto** | Pendiente de diseño específico | La preparación y la ejecución real tienen riesgos diferentes. No se modifica el flujo de continuidad existente en F19. |

## Motor implementado

El dominio `apps.approvals` aporta:

- política por tipo de operación y ejecutor explícitamente registrado;
- solicitante, recurso, alcance, justificación y contenido JSON canónico;
- etiqueta HMAC con clave del servidor para detectar modificación; no se denomina firma digital;
- quorum congelado al crear la solicitud y una decisión única por persona;
- prohibición de autoaprobación, permisos vigentes, MFA y reautenticación;
- vencimiento de solicitud y frescura de decisiones;
- revalidación del solicitante, cada aprobador y el recurso antes de ejecutar;
- ejecución transaccional, bloqueo de fila, clave de idempotencia y resultado persistido;
- rechazo, cancelación, invalidación material y fallo sin efectos parciales;
- auditoría y notificación interna sin incluir contenido sensible.

## Integración Staff Access

El formulario de política guarda los ajustes no críticos, pero conserva el modo actual y crea una solicitud separada cuando cambia `off/monitor/enforce`. El ejecutor compara el modo y `updated_at` aprobados contra la fila bloqueada. Si existe cualquier cambio material, invalida la solicitud. `enforce` vuelve a comprobar la preparación justo antes de aplicar el cambio.

La aprobación temporal de un acceso Staff permanece en `security_center.StaffAccessRequest`; no se fusionó con el cambio de política global.

## Límites reales

- F19 integra únicamente las operaciones con regla suficientemente definida: los cambios globales de modo Staff Access.
- Las operaciones financieras, de permisos y continuidad necesitan políticas empresariales por operación antes de habilitar ejecutores.
- Las pruebas locales usan MFA marcado en sesión y perfiles controlados. No sustituyen una evaluación externa de resistencia de sesiones.
