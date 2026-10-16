# Testeo beta — módulo Cuentas y seguridad

## Objetivo

Validar autenticación, recuperación, 2FA, sesiones, usuarios y vigencia RBAC.

## Roles y permisos

Administradores para gestión; cualquier cuenta para funciones propias. Permisos: `accounts.manage_users`, `accounts.assign_roles`, `security.view`, `security.manage`.

## Requisitos previos

- Cuenta administrativa autorizada, cuenta operativa sintética, correo QA y aplicación TOTP de prueba.
- Entorno y commit registrados en la plantilla individual.
- Datos sintéticos identificables y evidencia sin secretos.

## Casos

| ID | Módulo | Precondiciones | Pasos numerados | Resultado esperado observable | Resultado obtenido | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|---|---|
| AS-001 | Inicio y cierre de sesión | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Iniciar con usuario/correo válido, visitar una página privada, cerrar por el control POST y reabrirla. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Se crea sesión segura; después del logout la URL exige autenticación y Atrás no revela contenido privado. |  | pendiente |  |  |
| AS-002 | Credenciales inválidas y rate limit | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Enviar intentos inválidos controlados sin superar el límite acordado y luego usar credenciales válidas. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | El mensaje no enumera cuentas; bloqueo/rate limit es controlado y la cuenta válida recupera acceso conforme a política. |  | pendiente |  |  |
| AS-003 | Recuperación de contraseña | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Solicitar reset en Mailpit/QA, abrir una vez el enlace y establecer una contraseña conforme. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | No se revela si el correo existe; el token no se reutiliza y la sesión usa la nueva contraseña. |  | pendiente |  |  |
| AS-004 | 2FA y códigos de respaldo | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Activar TOTP, completar challenge, consumir un respaldo y probar un código inválido. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Sólo códigos vigentes permiten acceso; el respaldo consumido no funciona de nuevo. |  | pendiente |  |  |
| AS-005 | Sesiones activas | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Abrir dos sesiones, revisar dispositivos y revocar una desde la otra. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | La sesión revocada pierde acceso y la sesión actual conserva trazabilidad. |  | pendiente |  |  |
| AS-006 | Gestión de usuario | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Crear/editar una cuenta sintética, cambiar estado activo y revisar detalle. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Campos validan unicidad/formato; al desactivar se pierde acceso y permisos de dominio. |  | pendiente |  |  |
| AS-007 | Asignación de rol | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Asignar rol con sucursal, inicio y expiración; revisar detalle. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | La asignación persiste exactamente y no permite un alcance prohibido para roles de sucursal. |  | pendiente |  |  |
| AS-008 | Rol futuro, expirado o revocado | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Probar la misma URL antes de inicio, después de expiración y con asignación desactivada. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | En los tres estados el permiso efectivo desaparece sin borrar historial. |  | pendiente |  |  |
| AS-009 | URL directa y CSRF | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Abrir una ruta no autorizada y enviar una mutación sin token CSRF. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | La ruta queda denegada y la mutación CSRF no cambia datos. |  | pendiente |  |  |
| AS-010 | Política e historial de contraseña | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Intentar una contraseña débil/reutilizada y luego una válida. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | La política e historial se aplican en servidor sin registrar la contraseña en logs o auditoría. |  | pendiente |  |  |

## Checklist

- [ ] `AS-001` ejecutado.
- [ ] `AS-002` ejecutado.
- [ ] `AS-003` ejecutado.
- [ ] `AS-004` ejecutado.
- [ ] `AS-005` ejecutado.
- [ ] `AS-006` ejecutado.
- [ ] `AS-007` ejecutado.
- [ ] `AS-008` ejecutado.
- [ ] `AS-009` ejecutado.
- [ ] `AS-010` ejecutado.
- [ ] Validaciones de servidor comprobadas, no sólo controles visuales.
- [ ] Alcance/ownership y URL directa comprobados cuando aplican.
- [ ] Responsive revisado en la pantalla principal.

## Integraciones, bloqueos y conformidad

No usar correos, teléfonos, contraseñas ni factores de personas reales.

- Incidencias:
- Bloqueos externos:
- Observaciones:
- Conformidad: `conforme` / `con reservas` / `no conforme`.

