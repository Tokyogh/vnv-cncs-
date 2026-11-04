# Testeo beta F19 — Agendamiento y aprobaciones críticas

Copie esta guía antes de ejecutarla. Mantenga cada caso en `pendiente` hasta que
una persona complete los pasos y adjunte evidencia segura. Use únicamente datos
sintéticos; no registre contraseñas, OTP, correos o teléfonos reales.

## Datos de la ejecución

| Campo | Registro |
|---|---|
| Entorno y commit | |
| Fecha y responsable | |
| Navegador y dispositivo | |
| Sucursal sintética | |
| Proveedor de correo/teléfono | deshabilitado / QA / staging autorizado |

## Invitado

| ID | Precondiciones | Pasos | Resultado esperado | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|
| F19-B01 | Existe un tipo público con disponibilidad; registro público habilitado | 1. Abrir `/citas/`. 2. Elegir sucursal, tipo y horario. 3. Pulsar crear cuenta. | El formulario de registro aparece y conserva un `next` local hacia la solicitud elegida; no crea una cita todavía. | pendiente | | |
| F19-B02 | Igual al anterior | Alterar `next` con una URL externa e iniciar autenticación. | La aplicación no redirige fuera del sitio y usa un destino interno seguro. | pendiente | | |
| F19-B03 | Registro público deshabilitado | Abrir `/citas/` y seleccionar un horario como invitado. | Se ofrece iniciar sesión, no se muestra un enlace de registro roto y se explica la restricción. | pendiente | | |

## Cliente no verificado y cliente verificado

| ID | Precondiciones | Pasos | Resultado esperado | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|
| F19-B04 | Cuenta cliente activa con contacto sin verificar | Recuperar el contexto elegido y enviar la solicitud. | La pantalla indica qué contacto requiere verificación; no confirma automáticamente una cita. | pendiente | | |
| F19-B05 | Canal telefónico QA habilitado | 1. Solicitar OTP. 2. Probar un valor incorrecto. 3. Usar el OTP QA custodiado fuera de Git. | El error no revela datos; se descuentan intentos; el valor correcto verifica el teléfono; nunca se muestra el hash. | pendiente | | |
| F19-B06 | Contacto verificado y cupo disponible | Crear una solicitud y abrir `/mi-cuenta/citas/`. | Se crea una sola solicitud `pendiente`, aparece en “Mis citas” y conserva tipo, sede y horario. | pendiente | | |
| F19-B07 | Dos clientes sintéticos con citas distintas | Con el cliente A, intentar abrir el UUID de la cita del cliente B. | La cita ajena no se expone ni se puede modificar. | pendiente | | |
| F19-B08 | Cita pendiente o propuesta | Cancelar la pendiente; en otra cita, aceptar o rechazar una propuesta Staff. | Solo aparecen transiciones válidas; cada acción deja historial y un mensaje comprensible. | pendiente | | |

## Staff de atención y gestor de sucursal

| ID | Precondiciones | Pasos | Resultado esperado | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|
| F19-B09 | Staff con `appointments.view` y `appointments.contact` limitado a sucursal A | Abrir bandeja, revisar detalle y registrar un contacto humano. | Solo ve citas de A; el contacto registra canal, resultado, actor y fecha sin cambiar el estado por sí solo. | pendiente | | |
| F19-B10 | Staff con `appointments.approve`; cupo disponible | Confirmar una solicitud con motivo. | El servicio vuelve a comprobar capacidad, cambia a `confirmed`, registra historial y notifica de forma idempotente. | pendiente | | |
| F19-B11 | Dos solicitudes compiten por el último cupo | Confirmarlas casi simultáneamente desde dos sesiones autorizadas. | Solo una consume el cupo; la otra recibe un conflicto controlado. Ejecutar este caso únicamente sobre PostgreSQL. | pendiente | | |
| F19-B12 | Gestor con `appointments.manage` | Reprogramar, rechazar y cancelar solicitudes separadas, indicando motivo. | Se aplican solo transiciones permitidas, el motivo queda auditado y el cliente ve el estado actualizado. | pendiente | | |
| F19-B13 | Gestor con `appointments.configure` en A, sin permiso en B | Crear/editar tipo y disponibilidad en A e intentar hacerlo en B. | La configuración válida persiste en A; el intento sobre B se deniega. | pendiente | | |

## Aprobador crítico y Owner

| ID | Precondiciones | Pasos | Resultado esperado | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|
| F19-B14 | Cambio global de Staff Access solicitado; dos aprobadores independientes con MFA y `approvals.review` | 1. Verificar que el modo no cambió. 2. Aprobar con la primera cuenta. 3. Aprobar con la segunda. | Una aprobación no ejecuta; al completar quorum se verifica integridad y permisos vigentes, se ejecuta una sola vez y se audita. | pendiente | | |
| F19-B15 | Solicitud propia visible para el solicitante | Intentar autoaprobar; repetir decisión; decidir con permiso revocado o sin reautenticación reciente. | Todas las variantes se deniegan sin sumar quorum ni ejecutar. | pendiente | | |
| F19-B16 | Solicitud crítica pendiente | Rechazar con motivo desde un aprobador autorizado. | La solicitud queda rechazada, no ejecuta el cambio y conserva decisión y auditoría. | pendiente | | |
| F19-B17 | Owner con MFA, contraseña actual y `approvals.configure_quorum` | Intentar reducir una política no reducible por debajo de dos y una política expresamente reducible dentro de su mínimo. | La primera se deniega; la segunda exige motivo y reautenticación, persiste y queda auditada. | pendiente | | |

## Responsive, accesibilidad y privacidad

| ID | Precondiciones | Pasos | Resultado esperado | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|
| F19-B18 | Flujos anteriores disponibles | Revisar público, portal, bandeja Staff, aprobación y políticas a 320, 360, 375, 390, 430, 768, 1024 y 1440 px. | No hay scroll horizontal del documento, superposición ni acciones inaccesibles; foco, etiquetas y mensajes siguen legibles. | pendiente | | |
| F19-B19 | Herramientas de navegador disponibles | Completar los recorridos usando teclado y revisar consola/red. | Controles tienen nombre accesible; no hay errores JS; respuestas no incluyen OTP, hash, secreto ni datos de otra cuenta. | pendiente | | |

## Cierre humano

La ejecución automatizada aporta una base de regresión, pero no cambia estos
estados. El cierre requiere que una persona registre resultados, incidencias y
evidencia en la plantilla maestra. Proveedores reales, dispositivos físicos y
pruebas de carga son gates separados.
