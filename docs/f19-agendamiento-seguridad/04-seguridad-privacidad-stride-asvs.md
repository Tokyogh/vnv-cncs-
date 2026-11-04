# F19 — Seguridad, privacidad y trazabilidad afectada

## Modelo STRIDE focalizado

| Amenaza | Escenario F19 | Control implementado | Evidencia |
|---|---|---|---|
| Suplantación | cuenta ajena solicita o modifica una cita | login, cuenta activa, `Customer.account`, verificación de canales y ownership en selector/servicio | pruebas de ownership de `appointments` |
| Suplantación | OTP reutilizado o usado tras cambiar el teléfono | hash, expiración, intentos, consumo único y comparación con el número actual | `test_contact_verification_f19.py` |
| Manipulación | cambiar el contenido después de obtener aprobaciones | JSON canónico, HMAC, snapshot por decisión y revalidación antes de ejecutar | `test_payload_tampering_invalidates_request` |
| Manipulación | cambiar Staff Access concurrentemente | fila bloqueada, modo y `updated_at` aprobados, invalidación material | pruebas de `approvals` y ejecutor Staff |
| Repudio | negar contacto, transición o decisión | historial de cita, decisión individual, actor, fecha y `audit_log` sensible | modelos `AppointmentHistory` y `CriticalApprovalDecision` |
| Divulgación | revelar números, OTP, secretos o datos de otros clientes | OTP nunca se registra en claro, número enmascarado, payload mínimo y consultas por ownership/sucursal | vistas portal, servicios y Gitleaks |
| Denegación | reservas masivas y duplicadas | límites activos configurables, ventana de duplicado, rate limit y pendientes sin retener cupo | servicios y pruebas de límites |
| Denegación | sobreocupación por confirmaciones simultáneas | advisory lock PostgreSQL, `select_for_update` y capacidad transaccional | prueba de concurrencia PostgreSQL de citas |
| Elevación | autoaprobación o misma persona contada dos veces | solicitante excluido, constraint única, permiso vigente, MFA y reautenticación | pruebas de independencia/duplicado |
| Elevación | rol revocado conserva una aprobación | revalidación de solicitante y aprobadores inmediatamente antes de ejecutar | prueba de permiso revocado |
| Elevación | Staff de otra sucursal abre o confirma | permisos con branch y selectores filtrados | pruebas horizontales de citas |

## Controles ASVS afectados

La tabla es trazabilidad de implementación, no certificación ASVS:

| Área ASVS 5.0 | Aplicación F19 | Estado local |
|---|---|---|
| validación de entrada | forms, choices, fechas futuras, relaciones sede/vehículo, longitud y estados | verificado focalmente |
| lógica de negocio | máquina de estados, capacidad, idempotencia, quorum e invalidación | verificado focalmente; carreras de capacidad y quorum aprobadas sobre PostgreSQL |
| archivos y recursos | F19 no incorpora cargas de archivo | no aplica a este cambio |
| autenticación | cuenta activa, activación de correo, contraseña actual y MFA | verificado localmente; proveedor real pendiente |
| sesión | marca MFA de sesión y revalidación de identidad para decisiones | verificado localmente; endurecimiento externo sigue vigente |
| autorización | RBAC, sucursal, ownership, separación solicitante/aprobador | verificado focalmente |
| protección de datos | minimización, OTP con hash, secretos fuera de Git y mensajes no enumerables | verificado focalmente |
| comunicaciones | webhook OTP solo HTTPS y SMTP configurable | configuración verificada; proveedores externos pendientes |
| configuración | teléfono falla cerrado; Staff Access permanece `off` por defecto | verificado |
| logging | auditoría de solicitud, decisión, rechazo, invalidación y ejecución | verificado localmente; sink externo pendiente |

## Privacidad

- no se solicita cédula, biometría, fotografía ni dirección para agendar;
- una cuenta invitada solo conserva IDs públicos allowlisted en `next`;
- el número completo no se incluye en avisos internos ni logs de aplicación;
- el outbox OTP QA es memoria efímera y está bloqueado fuera del setting de pruebas;
- notificaciones externas dependen de proveedor, preferencia, finalidad y base autorizada;
- las capturas F19 usan una empresa y personas sintéticas identificadas como QA.

## Riesgos residuales

1. SMTP y SMS/webhook reales no fueron configurados ni probados en esta misión.
2. La entrega de un mensaje no demuestra que la persona sea titular legal del número o correo.
3. El sink de auditoría externo e inmutable sigue pendiente.
4. Safari iOS y Chrome Android físicos no estuvieron disponibles; solo se emularon viewports en Chromium.
5. La aprobación visual humana y la beta de roles permanecen pendientes.

