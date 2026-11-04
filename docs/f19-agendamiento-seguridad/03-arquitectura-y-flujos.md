# F19 — Arquitectura de citas, contacto y aprobaciones

## Fronteras de dominio

F19 añade dos dominios sin convertir postventa, CRM o Staff Access en módulos duplicados:

| Dominio | Responsabilidad | Reutiliza | No representa |
|---|---|---|---|
| `appointments` | solicitud, disponibilidad, capacidad, confirmación humana, reprogramación e historial de citas comerciales | cuentas, clientes, sucursales, vehículos, notificaciones y auditoría | orden de postventa ni test drive interno del CRM |
| `approvals` | política, quorum, decisiones independientes, integridad, vigencia y ejecución de operaciones críticas | RBAC, MFA, auditoría y notificaciones | excepción temporal de una sesión Staff |
| `accounts` | activación por correo y prueba de posesión telefónica | invitaciones existentes, rate limit, proveedores configurables | verificación de identidad legal |

```mermaid
flowchart LR
    Guest[Invitado] --> Discover[Descubrir agendamiento]
    Discover --> Auth[Registro o login con next local]
    Auth --> Verify[Correo y teléfono verificados]
    Verify --> Request[Solicitud pendiente]
    Request --> Staff[Contacto y revisión Staff]
    Staff -->|capacidad transaccional| Confirmed[Cita confirmada]
    Staff --> Proposal[Reprogramación propuesta]
    Proposal -->|acepta y revalida| Confirmed
    Proposal -->|rechaza| Awaiting[Pendiente de respuesta]
```

La solicitud del cliente nunca ocupa capacidad ni se muestra como confirmada. La confirmación adquiere bloqueo lógico PostgreSQL por sucursal, tipo y día, bloquea las filas concurrentes, comprueba ventana, alineación y capacidad y recién entonces cambia el estado.

## Máquina de estados de citas

Estados persistidos: `pending`, `contacting`, `awaiting_customer`, `confirmed`, `rejected`, `cancelled`, `reschedule_proposed`, `completed` y `no_show`.

- cliente: crea una solicitud, cancela estados permitidos y acepta o rechaza una propuesta propia;
- Staff con `appointments.contact`: registra intentos humanos;
- Staff con `appointments.manage`: asigna, propone, cambia estados operativos y crea solicitudes telefónicas/presenciales;
- Staff con `appointments.approve`: confirma o rechaza bajo alcance de sucursal;
- terminales: rechazo, cancelación, completada y no presentada no se reutilizan.

Cada transición crea `AppointmentHistory` con estado anterior, estado nuevo, actor, nota y snapshot. Los contactos humanos se guardan por separado en `AppointmentContact`.

## Contacto verificable

El correo conserva el flujo `ClientInvitation`: token CSPRNG de un solo uso, solo digest persistido, vencimiento configurable, invalidación previa, protección contra replay, reenvío uniforme y límite temporal. La marca de verificación queda ligada al valor exacto del correo vigente.

El teléfono usa `PhoneVerificationChallenge`: OTP de seis dígitos, hash de contraseña, expiración, intentos, límite de envíos, invalidación por cambio de número y consumo único. El proveedor `memory` está autorizado únicamente en settings de pruebas; producción falla cerrado con `disabled` y `webhook` exige HTTPS y token de despliegue.

La elegibilidad para solicitar exige cuenta y expediente activos, ownership, correo confirmado, teléfono confirmado si la política lo exige, datos mínimos, límite de solicitudes activas y ausencia de duplicado cercano. Ninguno de estos controles afirma identidad oficial.

## Doble autorización

```mermaid
sequenceDiagram
    participant R as Solicitante
    participant A as Motor approvals
    participant P1 as Aprobador 1
    participant P2 as Aprobador 2
    participant E as Ejecutor registrado
    R->>A: contenido + recurso + motivo + idempotency key
    A->>A: política, permiso, HMAC y caducidad
    P1->>A: decisión + MFA + reautenticación
    A->>A: mantiene pending
    P2->>A: decisión independiente
    A->>A: bloquea, revalida contenido/permisos/frescura
    A->>E: ejecución transaccional única
    E-->>A: referencia y resultado no sensible
```

El quorum se congela al crear la solicitud. El HMAC usa la clave del servidor sobre JSON canónico y se describe como etiqueta de integridad, no como firma digital. El ejecutor se selecciona desde un registro cerrado; nunca se importa una función desde datos del usuario.

## Integración Staff Access

El formulario de seguridad guarda ajustes ordinarios, conserva el modo actual y crea una solicitud crítica si cambia `off`, `monitor` o `enforce`. `enforce` exige dos aprobadores y no admite reducción. La relajación hacia `monitor/off` es reducible hasta uno por Owner general, pero conserva MFA, contraseña actual, motivo, auditoría, notificación, integridad y revalidación.

La excepción temporal `StaffAccessRequest` continúa ligada a sesión, IP, señal de dispositivo y vencimiento. No comparte estado ni decisiones con el cambio de política global.

## Proveedores y límites

| Capacidad | Local/QA | Producción |
|---|---|---|
| correo | backend aislado o SMTP configurado | requiere proveedor y evidencia real de entrega |
| OTP teléfono | outbox en memoria explícita | `disabled` por defecto; webhook HTTPS autorizado |
| notificaciones | bandeja interna idempotente | operativa sin afirmar entrega externa |
| concurrencia | SQLite para regresión rápida | dos carreras reales verificadas sobre PostgreSQL: capacidad y quorum final |

