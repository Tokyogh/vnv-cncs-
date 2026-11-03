# F19.1 — Informe focalizado de reutilización

## Alcance de la inspección

Se revisaron únicamente los componentes relacionados con agendamiento, postventa, CRM, registro de clientes, verificación, notificaciones, políticas de seguridad y aprobaciones. No se repitieron las auditorías generales F0–F18 ni se inspeccionó `web_carros/`.

## Clasificación ejecutiva

| Capacidad | Estado | Evidencia real | Decisión F19 |
|---|---|---|---|
| Test drives internos | **PARCIAL** | `leads.TestDrive`, formulario, servicio, vistas HTML/API y pruebas CRM | Reutilizar como integración CRM, no como núcleo de citas públicas. Falta disponibilidad, ownership del cliente, historial propio y confirmación concurrente. |
| Agenda comercial general | **NO EXISTE** | No hay app, modelos, selectores, rutas ni templates de citas comerciales independientes | Crear un dominio `appointments` separado de postventa y enlazable opcionalmente con vehículos/leads. |
| Postventa programada | **PARCIAL** | `post_sales.ServiceOrder.scheduled_at`, estados, historial y portal de servicios | Conservar sin convertirlo en agenda comercial. Puede originarse después desde una cita, pero los ciclos de vida siguen separados. |
| Descubrimiento público y continuidad contextual | **PARCIAL** | Navegación pública, catálogo, instituciones, contacto, registro y login ya existen | Añadir enlaces discretos y un contexto firmado/validado. No almacenar datos personales en `next`. |
| Activación/verificación de correo | **EXISTE Y FUNCIONA** localmente | `accounts.ClientInvitation` y `client_services`: token CSPRNG, digest SHA-256, vencimiento, bloqueo, uso único, revocación previa y rate limit en la vista | Reutilizar y completar continuidad, reenvío limitado, invalidación por cambio de correo, trazabilidad de entrega y estados de proveedor. La entrega externa sigue siendo un gate. |
| Proveedor de correo real | **REQUIERE PROVEEDOR** | SMTP configurable en settings; QA usa backend `locmem`; F16/F17 dejan el ciclo real pendiente | No afirmar entrega real. Exponer estado operativo seguro y probar con backend aislado salvo configuración autorizada. |
| Validación sintáctica de teléfono | **EXISTE Y FUNCIONA** | Validadores compartidos en cuentas, clientes, leads, perfil y privacidad | Reutilizar solo para formato; nunca equivale a posesión verificada. |
| Verificación de posesión del teléfono | **NO EXISTE** | No hay challenge OTP, digest, expiración, intentos, reenvíos ni marca verificable | Implementar challenge seguro y proveedor intercambiable. |
| Proveedor SMS | **REQUIERE PROVEEDOR** | No existe SDK ni configuración operativa de SMS/WhatsApp en dependencias | Crear contrato de proveedor con backend QA explícito y backend deshabilitado por defecto; no simular entrega productiva. |
| Notificaciones internas a clientes | **EXISTE Y FUNCIONA** | `notifications.create_customer_event_notification`, destinatarios, preferencias y `dedup_key` único | Reutilizar para eventos de citas y aprobaciones. |
| Correo/SMS de eventos de citas | **PARCIAL** | Preferencia `email_enabled` existe, pero el propio modelo advierte que no activa proveedor externo | Mantener internal-first. Añadir correo solo cuando el canal esté operativo y autorizado; SMS queda bloqueado por proveedor. |
| Políticas empresariales de aprobación | **PARCIAL** | `enterprise.ApprovalPolicy` decide si una acción requiere aprobación, pero no persiste solicitudes ni decisiones | Reutilizar su catálogo conceptual donde sea compatible; crear motor transaccional reutilizable para quorum y ejecución. |
| Aprobación temporal de Staff Access | **EXISTE Y FUNCIONA** para su finalidad | `security_center.StaffAccessRequest`, 2FA, rango superior, no autoaprobación, expiración, revocación y auditoría | No reemplazarla. Integrar únicamente el cambio de política global `enforce` con el nuevo motor; la excepción temporal conserva su flujo especializado. |
| Doble autorización genérica | **NO EXISTE** | No hay solicitud vinculada al contenido, múltiples aprobadores, quorum, invalidación material ni ejecución idempotente | Crear un dominio `approvals` reutilizable. |
| MFA/TOTP y autenticación reforzada | **EXISTE Y FUNCIONA** localmente | `security_center.UserSecurityProfile`, TOTP, backup codes y marca de 2FA en sesión | Reutilizar para decisiones críticas y cambios Owner. Añadir comprobación de frescura explícita. |
| Auditoría | **EXISTE Y FUNCIONA** | Servicio `audit_log` usado en cuentas, CRM, seguridad, notificaciones y postventa | Reutilizar en cada transición, verificación, decisión y ejecución. |
| Alcance por sucursal | **EXISTE Y FUNCIONA** en dominios actuales | `accounts.scopes`, permisos con asignación global o por sucursal, selectores y formularios existentes | Aplicar a citas y aprobaciones; añadir pruebas horizontales específicas. |
| Calendario o librería JS | **NO EXISTE** | No se encontró dependencia de calendario ni JavaScript específico | Implementar selección accesible con controles nativos y slots del servidor; no introducir una dependencia pesada sin necesidad. |

## Inventario detallado

### CRM y test drives

- **Modelo y migración:** `apps/leads/models.py`, `apps/leads/migrations/0001_initial.py`.
- **Estados:** agendado, confirmado, completado, cancelado y no presentado.
- **Servicio:** `schedule_test_drive()` es atómico para la creación, valida sucursal/asesor y registra actividad/auditoría.
- **Interfaces:** detalle interno de lead y API de creación/lectura.
- **Permisos:** `leads.view`, `leads.manage`, `leads.assign`, `leads.export`.
- **Brechas:** no bloquea solapamientos; no aplica `select_for_update()` a capacidad; no hay historial de transiciones del test drive; el cliente no puede solicitar/consultar; la solicitud nace confirmada como “agendada”; no existe propuesta/aceptación de reprogramación.

El modelo no debe ampliarse hasta convertirlo en una agenda genérica: está acoplado a un lead, vehículo y asesor. F19 conservará la integración mediante referencias opcionales y acciones de negocio explícitas.

### Postventa

- **Modelo:** `ServiceOrder` admite programación y estados operativos.
- **Historial:** `ServiceOrderHistory` registra transiciones.
- **Interfaces:** bandeja Staff y consulta de servicios propios en portal.
- **Feature flag:** `VINOVA_MODULE_POST_SALES_ENABLED` permanece apagado por defecto.

Una orden de postventa representa trabajo operativo, costos, kilometraje, diagnóstico, documentos y líneas. Una solicitud de cita comercial representa intención, disponibilidad y confirmación humana. Mezclarlas dañaría ambos ciclos de vida.

### Registro y correo

El registro crea una cuenta inactiva y un cliente, genera una invitación de activación con `secrets.token_urlsafe(32)`, persiste solo el digest, invalida invitaciones pendientes anteriores, comprueba expiración y bloquea replay mediante estado y bloqueo transaccional. Las vistas tienen rate limiting público y la cuenta solo se activa al consumir el enlace.

Brechas F19:

- no hay reenvío autocontrolado desde la interfaz;
- el envío usa `fail_silently=True` y el resultado no queda reflejado en un estado de entrega;
- el plazo actual de siete días debe hacerse configurable y más específico para verificación;
- la continuidad contextual termina en login genérico;
- un cambio posterior de correo no tiene un ciclo de reverificación explícito.

### Teléfono y OTP

El perfil almacena teléfono y aplica validación contextual, pero no existe una evidencia de posesión. Se necesita un registro separado del challenge, nunca un booleano derivado del formato. El backend QA deberá identificarse como simulación y el backend productivo debe negar el envío si no está configurado.

### Aprobaciones y Staff Access

`enterprise.ApprovalPolicy` configura acciones/umbrales, pero no es un motor de decisiones. `StaffAccessRequest` sí representa una decisión real, aunque deliberadamente solo admite un decisor y está ligada a una excepción temporal de sesión/IP/dispositivo.

Se preserva esta separación:

1. la excepción temporal Staff continúa en `security_center`;
2. el cambio global de modo `off/monitor/enforce` podrá originar una operación crítica;
3. el nuevo motor almacenará contenido canónico, versión, quorum, aprobadores independientes, expiración y ejecución;
4. ningún hash aislado se describirá como firma criptográfica.

### Notificaciones

La infraestructura interna ya proporciona:

- mensajes y destinatarios separados;
- ownership de cliente;
- preferencias por finalidad;
- clave idempotente única;
- publicación tras `transaction.on_commit()`;
- auditoría.

Los eventos F19 reutilizarán este servicio y añadirán avisos a Staff autorizados con claves estables. No se enviará WhatsApp/SMS sin proveedor y autorización reales.

## Arquitectura decidida

```mermaid
flowchart LR
    Publico[Descubrimiento público] --> Cuenta[Cuenta y contacto verificado]
    Cuenta --> Citas[appointments]
    Citas --> CRM[CRM / test drive opcional]
    Citas -. no se fusiona .-> Postventa[post_sales]
    Citas --> Notif[notifications]
    Citas --> Audit[audit]
    Operacion[Operación crítica] --> Aprob[approvals]
    Aprob --> MFA[security_center MFA]
    Aprob --> Notif
    Aprob --> Audit
    Aprob --> Politica[security policy / ejecutor registrado]
```

### Dominio `appointments`

Responsable de tipos, disponibilidad/capacidad, solicitud, máquina de estados, historial, comunicaciones mínimas, ownership y alcance por sucursal. No duplicará clientes, sucursales, vehículos, usuarios, notificaciones ni auditoría.

### Dominio `approvals`

Responsable de políticas críticas, solicitudes vinculadas al contenido, decisiones individuales y ejecución registrada. No sustituirá RBAC, MFA, transacciones ni validaciones del servicio objetivo.

### Extensión de seguridad de cuentas

La verificación de correo seguirá en `accounts`. La verificación telefónica también se ubicará en `accounts`, junto a la identidad de la cuenta y su perfil de seguridad, con proveedor desacoplado.

## Dependencias y proveedores

No se encontró una dependencia de SMS ni un calendario frontend. F19 no añadirá un proveedor comercial concreto ni credenciales. El correo sigue usando la interfaz estándar de Django/SMTP y el teléfono usará un protocolo interno configurable. La evidencia local distinguirá claramente `locmem`/QA, proveedor deshabilitado y proveedor operativo autorizado.

## Riesgos que condicionan la implementación

- PostgreSQL debe verificar la concurrencia real de slots; SQLite no será evidencia de ese gate.
- La continuidad tras login/registro debe usar parámetros permitidos o datos firmados, no redirecciones arbitrarias.
- El teléfono verificado debe invalidarse al cambiar el valor normalizado.
- Las aprobaciones deben fallar cerradas si cambia el contenido, caduca una decisión, se pierde un permiso o no se conserva MFA reciente.
- Activar Staff Access `enforce` no se ejecutará durante QA; solo se probará sobre estados aislados y mocks/servicios controlados.

