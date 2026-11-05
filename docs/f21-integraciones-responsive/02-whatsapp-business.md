# F21 — Contrato WhatsApp Business

Fecha de revisión: 2026-11-04.

## Clasificación

**PARCIAL / DEPENDIENTE DE PROVEEDOR.** Existe un adaptador Meta Cloud API,
configuración cerrada por defecto, plantillas aprobadas y webhooks firmados. No
se usaron credenciales de comprador, no hubo llamadas a Meta y no se enviaron
mensajes reales.

La documentación primaria de Meta no pudo recuperarse durante esta ejecución
por respuestas HTTP 429. Por ello, el contrato se cubre con simulador local y
debe reconfirmarse contra la documentación oficial vigente antes de activar una
versión de Graph API en una cuenta empresarial.

## Controles implementados

- `VINOVA_NOTIFICATION_WHATSAPP_PROVIDER=disabled` continúa como valor seguro;
- el código `meta` exige versión de API, identificador de teléfono y token;
- solo admite `https://graph.facebook.com`; loopback requiere un gate QA
  separado;
- solo transmite el nombre y lenguaje de una plantilla aprobada configurada en
  `NotificationTemplate`;
- no envía el cuerpo interno como texto libre;
- exige destino internacional E.164;
- limita timeout y clasifica HTTP 408, 429 y 5xx como transitorios;
- no registra tokens ni cuerpos de respuesta;
- valida `X-Hub-Signature-256` con el secreto independiente de la aplicación;
- valida el challenge de suscripción con comparación constante;
- registra solo la huella del callback y evita replay;
- procesa `sent`, `delivered`, `read` y `failed` sin degradar un estado ya
  entregado por callbacks fuera de orden.

## Pruebas

El contrato simulado comprueba payload, endpoint permitido, plantilla,
destinatario, aceptación, challenge, firma, entrega e idempotencia. Los valores
usados son sintéticos y la llamada HTTP se intercepta antes de salir a red.

## Gates externos

- seleccionar/configurar cuenta Meta y versión vigente de Graph API;
- aprobar plantillas y sus idiomas;
- configurar número, token, secreto y verify token fuera de Git;
- revisar límites, costes, calidad de número y política de retención;
- ejecutar QA autorizado y validar callbacks reales;
- registrar el consentimiento aplicable antes de habilitar campañas.

Hasta cerrar esos gates, la integración no se declara operativa.
