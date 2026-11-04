# F20 — Citas y correo QA

Fecha de corte: 2026-11-04.

## Integración realizada

Los eventos dirigidos al cliente pueden solicitar canales externos
transaccionales al crear su aviso de portal. Citas solicita correo para:

- solicitud recibida;
- confirmación;
- propuesta de reprogramación;
- aceptación de propuesta;
- cambios de estado realizados por personal autorizado;
- registro de seguimiento, cuando existe una gestión real registrada.

La entrega solo se crea si el cliente habilitó correo y conserva un destino. La
preferencia se revalida inmediatamente antes del proveedor. El mismo evento y
destinatario no generan entregas duplicadas.

## Semántica de estados

El backend QA de Django devuelve aceptación local, por lo que la entrega queda
en `ACCEPTED`. No se asigna `DELIVERED` sin callback autenticado o evidencia
equivalente. El correo de QA no se presenta como contacto telefónico ni como
confirmación humana; esas acciones conservan sus propios registros.

## Evidencia ejecutada

```text
python -m pytest apps/appointments/tests/test_appointments.py \
  apps/notifications/tests/test_external_delivery_f20.py \
  apps/portal/tests/test_notifications.py -q
24 passed, 2 skipped

scripts\qa-e2e.cmd f19
2 passed in 74.90s
```

La prueba de integración recorrió solicitud → confirmación → propuesta de
reprogramación → aceptación. El buzón `locmem` recibió cuatro mensajes
sintéticos y las cuatro entregas quedaron aceptadas, no entregadas. También
confirmó que no se creó un `contact_recorded` ficticio.

El recorrido Chromium generó desde la interfaz un correo para la solicitud y
otro para la confirmación Staff, comprobó ambos asuntos y verificó los dos
estados persistidos.

Resumen E2E:
`private/qa_reports/e2e-targeted-20261104-015857-814/summary.json`.

Los dos skips de la ejecución local corresponden a carreras que exigen
PostgreSQL. Deben ejecutarse en el gate PostgreSQL de cierre; no representan un
resultado aprobado en SQLite.

## Límites externos

- No se usó SMTP, Mailpit de red, WhatsApp ni destinatarios reales.
- No se verificó entrega en un proveedor real.
- No se simuló una llamada o conversación humana.
- Rechazo, cancelación, capacidad agotada, ownership, scope de sucursal y
  duplicación cuentan con regresiones de servicio; no todos poseen una captura
  de correo independiente.
