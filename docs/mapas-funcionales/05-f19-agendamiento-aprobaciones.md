# F19 — Agendamiento y aprobaciones críticas

Fecha de evidencia automatizada: 2026-11-03

Escenario: `tests/e2e/test_13_f19_scheduling_approvals.py`

## Alcance

Este mapa documenta pantallas reales ejecutadas con Chromium, servidor Django y
datos sintéticos aislados. El recorrido verifica continuidad segura, ownership,
permisos, ausencia de desbordamiento horizontal y errores de consola. No prueba
entrega mediante proveedores externos ni sustituye la validación beta humana.

## Recorrido cliente

| Evidencia | Pantalla y ruta | Origen y transformación | Autorización y actualización |
|---|---|---|---|
| [F19-01](capturas/f19-01-agendamiento-publico.png) | Descubrimiento público, `/citas/` | `AppointmentType` y `AppointmentAvailability` activos se filtran por sucursal, tipo y fecha | Lectura pública acotada; no expone cupos internos ni datos personales |
| [F19-02](capturas/f19-02-registro-contextual.png) | Registro con continuidad, `/accounts/register/?next=…` | El contexto de cita se conserva como un destino local validado | El enlace solo aparece si `CompanyPublicSettings.allow_public_registration` está activo |
| [F19-02b](capturas/f19-02b-invitado-continuidad.png) | Invitado enviado a autenticación | El destino se codifica en `next` y se rechazan destinos externos | No crea una cita anónima ni confirma disponibilidad |
| [F19-03](capturas/f19-03-contexto-recuperado.png) | Solicitud autenticada, `/mi-cuenta/citas/nueva/` | `PortalAppointmentCreateView` reconstruye el tipo, sucursal y horario permitido | Requiere cuenta activa y `portal.access`; la mutación pasa por el servicio transaccional |
| [F19-04](capturas/f19-04-verificacion-contacto.png) | Verificación de contacto | Estado de correo y teléfono; OTP telefónico almacenado como hash con expiración e intentos | Reenvíos limitados, invalidación al cambiar el dato y respuestas uniformes anti-enumeración |
| [F19-05](capturas/f19-05-mis-citas.png) | Listado propio, `/mi-cuenta/citas/` | `AppointmentRequest` filtrado por `client` y cuenta | Ownership obligatorio; no admite consultar citas de otra cuenta |
| [F19-06](capturas/f19-06-solicitud-pendiente.png) | Detalle de solicitud | Estado, propuesta, historial y acciones disponibles se derivan del ciclo de vida | Cancelar o aceptar/rechazar propuesta exige ownership y transición válida |

## Recorrido Staff y Owner

| Evidencia | Pantalla y ruta | Origen y transformación | Autorización y actualización |
|---|---|---|---|
| [F19-07](capturas/f19-07-panel-staff.png) | Bandeja Staff, `/dashboard/appointments/` | Selector filtra por permiso y alcance de sucursal | `appointments.view`, `manage` o `approve`, según la acción |
| [F19-08](capturas/f19-08-confirmacion-humana.png) | Confirmación de cita | Servicio bloquea la capacidad del día, valida transición y registra historial | `appointments.approve` en la sucursal; la confirmación no es automática |
| [F19-09](capturas/f19-09-aprobacion-critica.png) | Solicitud crítica, `/dashboard/approvals/<uuid>/` | `CriticalApprovalRequest`, contenido íntegro y decisiones independientes | Aprobador distinto del solicitante, permiso vigente, MFA y reautenticación reciente |
| [F19-10](capturas/f19-10-configuracion-owner.png) | Políticas, `/dashboard/approvals/policies/` | `CriticalApprovalPolicy` define quorum, caducidad y ejecutor registrado | Solo Owner autorizado con `approvals.configure_quorum`; no reduce políticas no reducibles |

## Estados y efectos

```mermaid
stateDiagram-v2
    [*] --> pending: cliente solicita
    pending --> confirmed: Staff confirma capacidad
    pending --> rejected: Staff rechaza con motivo
    pending --> cancelled: cliente o Staff cancela
    pending --> proposed: Staff propone otro horario
    proposed --> confirmed: cliente acepta
    proposed --> pending: cliente rechaza propuesta
    confirmed --> completed: atención realizada
    confirmed --> no_show: inasistencia registrada
```

Las mutaciones de citas crean `AppointmentHistory` y las interacciones humanas
crean `AppointmentContact`. La operación crítica mantiene su payload firmado,
quorum, decisiones y resultado; ejecutar no equivale a aprobar y es idempotente.

## Reproducción

En Windows, el perfil PostgreSQL/Redis/Chromium se inicia mediante:

```powershell
.\scripts\qa-e2e.cmd f19 chromium
```

El escenario crea datos exclusivamente sintéticos, guarda el reporte técnico en
`private/qa_reports/` y deja las capturas de la ejecución bajo sus artefactos.
Para regenerar deliberadamente las imágenes documentales desde un host con el
repositorio escribible, defina `VINOVA_F19_MAP_ROOT` con la ruta absoluta de
`docs/mapas-funcionales/capturas/`. No debe ejecutarse contra producción ni con
cuentas o contactos reales.
