# F21 — Correo SMTP QA

Fecha de verificación: 2026-11-04.

## Resultado

El adaptador Django fue ampliado para producir una parte de texto y una parte
HTML segura. El HTML se deriva del texto administrable, escapa etiquetas y
convierte enlaces detectados; no acepta HTML libre. Cada intento utiliza un
`Message-ID` opaco y estable derivado de la clave de idempotencia, sin exponerla.

La prueba de integración usó el Mailpit local ya incluido en la composición de
desarrollo:

- conexión SMTP real a `127.0.0.1:1025`;
- remitente local configurado;
- destinatario sintético bajo `example.invalid`;
- asunto y cuerpo UTF-8;
- cuerpo de texto y alternativa HTML;
- enlace conservado y etiqueta de prueba escapada;
- confirmación posterior mediante la API local de Mailpit.

El resultado se clasifica como **aceptado por SMTP QA local**. No demuestra
entrega a una bandeja externa, rebote ni autenticación/TLS con un proveedor
comercial. No se envió correo a clientes ni se usaron credenciales externas.

## Evidencia

```text
VINOVA_F21_MAILPIT_INTEGRATION=1
python -m pytest \
  apps/notifications/tests/test_external_delivery_f21.py \
  apps/notifications/tests/test_external_delivery_f20.py -q

8 passed
```

Ruff aprobó el adaptador, su configuración y las pruebas. La prueba viva queda
omitida por defecto y solo se activa con el gate explícito
`VINOVA_F21_MAILPIT_INTEGRATION=1`.

## Pendientes externos

- autenticación y TLS con el SMTP elegido por la concesionaria;
- callback o API del proveedor para entrega final y rebotes;
- política empresarial para adjuntar documentos privados;
- homologación del remitente y revisión de contenido.

El proveedor continúa desactivado por defecto mediante
`VINOVA_NOTIFICATION_EMAIL_PROVIDER=disabled`.
