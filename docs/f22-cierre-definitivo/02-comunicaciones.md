# F22.2 — Comunicaciones, WhatsApp y citas (revalidación)

Fecha: 2026-11-05.

## Clasificación

**QA LOCAL / MOCK.** Se reejecutaron los contratos existentes sin enviar correo
real, sin llamadas a Meta y sin mensajes a clientes. No se usaron credenciales
externas. Los proveedores siguen deshabilitados por defecto.

## Correo SMTP

- `VINOVA_NOTIFICATION_EMAIL_PROVIDER` continúa en `disabled` por defecto;
  pruebas usan `memory`.
- Se revalidaron cuerpo de texto + HTML seguro, `Message-ID` idempotente,
  plantillas administrables, permisos/consentimiento y clasificación de errores.
- La prueba viva contra Mailpit permanece omitida salvo el gate explícito
  `VINOVA_F21_MAILPIT_INTEGRATION=1`; no se activó en esta sesión.

## WhatsApp Business

- `VINOVA_NOTIFICATION_WHATSAPP_PROVIDER` continúa en `disabled` por defecto.
- Se revalidaron payload de plantilla aprobada, E.164, allowlist de Graph API,
  timeout/transitorios, webhook firmado, challenge, idempotencia y callbacks
  `sent/delivered/read/failed`.
- No existe comunicación bidireccional: solo envío unidireccional y webhooks de
  estado. No se declara operativa la integración.

## Citas y contacto

- Se revalidaron solicitud pendiente, confirmación humana por Staff, rechazo,
  cancelación, reprogramación, disponibilidad por sucursal y antiabuso.
- Sin beta humana no se declara validación de experiencia real.

## Evidencia ejecutada

```text
python -m pytest apps/notifications/tests/test_external_delivery_f21.py \
  apps/notifications/tests/test_external_delivery_f20.py \
  apps/portal/tests/test_notifications.py -q -rs
16 passed, 2 skipped
```

```text
python -m pytest apps/appointments/tests -q
12 passed, 1 skipped
```

Omisiones: Mailpit QA autorizado y prueba de idempotencia concurrente que
requiere PostgreSQL. No son fallos.

## Gates externos

- SMTP comercial: autenticación, TLS, remitente homologado, rebotes y política
  de adjuntos privados.
- Meta: cuenta, versión vigente de Graph API, plantillas/idiomas aprobados,
  número, token, secretos y QA de callbacks reales.
- Consentimiento y revisión de contenido antes de promociones.
- Beta humana de citas y flujo de contacto.

Ningún gate anterior se marca como aprobado en esta sesión.
