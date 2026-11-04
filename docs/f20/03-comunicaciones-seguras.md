# F20 — Comunicaciones externas seguras

## Resultado

El centro de notificaciones conserva el mensaje interno como fuente principal y
registra cada salida externa en `NotificationDelivery`. La interfaz permite una
vista previa que no persiste ni envía, y muestra por destinatario el canal, la
finalidad, los intentos y el estado real.

Estados relevantes:

- **En cola:** registrada y pendiente de trabajador.
- **Aceptada por proveedor:** el adaptador aceptó la solicitud; no prueba entrega.
- **Entregada:** solo se establece mediante callback HMAC autenticado.
- **Reintento/Fallida:** error transitorio o definitivo con número acotado de
  intentos.
- **Cancelada:** falta destino, preferencia o consentimiento vigente.

## Controles

- idempotencia por mensaje, destinatario, canal y finalidad;
- alcance por sucursal heredado del formulario y servicio existentes;
- preferencia separada para correo y WhatsApp;
- consentimiento de marketing obligatorio para finalidad promocional;
- revalidación de preferencia, destino y consentimiento antes de salir a red;
- recuperación periódica de colas y reintentos por Celery;
- firma HMAC comparada en tiempo constante y evento único anti-replay;
- pista de destino enmascarada y errores normalizados sin tokens ni payloads;
- proveedor desactivado por defecto y adaptador `memory` restringido a QA.

## Configuración

| Variable | Valor seguro inicial | Uso |
|---|---|---|
| `VINOVA_NOTIFICATION_EMAIL_PROVIDER` | `disabled` | `django` requiere backend SMTP autorizado; `memory` solo QA |
| `VINOVA_NOTIFICATION_WHATSAPP_PROVIDER` | `disabled` | aún no existe integración homologada de red; `memory` solo QA |
| `VINOVA_NOTIFICATION_ALLOW_SIMULATED_PROVIDER` | `false` | habilita explícitamente el adaptador de prueba |
| `VINOVA_NOTIFICATION_MAX_ATTEMPTS` | `3` | límite persistido por entrega |
| `VINOVA_NOTIFICATION_WEBHOOK_SECRET` | vacío | sin secreto el endpoint responde como no configurado |

Los eventos transaccionales de citas solicitan el canal correo, pero solo se
crea una entrega si el cliente activó `email_enabled` y existe un destino. El
proveedor sigue deshabilitado por defecto; la verificación F20 usa el backend
`locmem` de Django y no realiza tráfico de red.

No se incorporaron credenciales, destinatarios reales ni una llamada a Meta,
SMTP externo u otro proveedor. La homologación de WhatsApp Business continúa
como gate externo; el contrato local no equivale a integración certificada.

## Evidencia ejecutada

- `python -m pytest apps/notifications/tests apps/portal/tests/test_notifications.py -q`
  — 27 aprobadas, 1 omitida.
- `python manage.py check` — sin problemas.
- `python manage.py makemigrations --check --dry-run` — sin cambios pendientes.
- `python -m ruff check ...` sobre los módulos modificados — sin hallazgos.

La prueba cubre vista previa no persistente, aceptación distinta de entrega,
proveedor desactivado, revocación previa al envío, falta de consentimiento
promocional, firma inválida, callback válido e idempotencia del evento.
