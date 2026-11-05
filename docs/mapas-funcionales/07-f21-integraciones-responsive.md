# Mapa funcional F21 — integraciones y responsive

## Comunicaciones

```text
Staff autorizado
  → formulario y validación backend
  → servicio idempotente
  → NotificationDelivery
  → worker Celery
  → proveedor OFF / SMTP QA / contrato WhatsApp simulado
  → estado y auditoría
```

La aceptación SMTP local no demuestra entrega final. WhatsApp requiere plantilla
aprobada, número E.164, endpoint permitido, credenciales del comprador y
homologación del proveedor antes de activarse.

## Documento tributario SRI

```text
InvoiceRecord interno
  → SriElectronicDocument separado
  → clave y secuencial transaccional
  → XML local
  → XSD oficial configurable, sin red
  → XSD_VALIDATED
  ⇢ XAdES / SOAP / autorización / RIDE: bloqueados
```

La validación XSD no cambia el estado a firmado, recibido ni autorizado.

## Archivos externos

```text
upload validado
  → storage privado y cuarentena
  → integridad SHA-256
  → ClamAV INSTREAM en loopback
  → limpio: liberación según política
  → infectado/error: bloqueo
  → CDR exigido sin motor: fallo cerrado
```

F21 verificó el adaptador con ClamAV oficial, un archivo benigno y el patrón
EICAR de prueba; no utilizó malware real.

## Biblioteca responsive

El inventario reproducible clasifica patrones HTML, API, webhook, health,
descargas, redirecciones y acciones sin GET. Chromium recorre las URLs estáticas
con cuentas sintéticas y conserva en la matriz el rol, viewport, resultado,
captura y bloqueo. Las rutas dinámicas continúan `BLOCKED` mientras no exista
una fixture que proporcione identificadores seguros.

Evidencia y regeneración:

- [índice responsive](../capturas-responsive/README.md);
- [matriz CSV](../capturas-responsive/matriz-cobertura.csv);
- [procedimiento](../capturas-responsive/COMO-ACTUALIZAR.md);
- [informe F21](../f21-integraciones-responsive/INFORME_FINAL.md).
