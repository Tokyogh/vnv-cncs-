# Registro de integraciones

> **Propósito.** Distingue configuración, pruebas locales, proveedor real y
> bloqueo externo para producto, Seguridad y Operaciones. Un módulo habilitado
> o un mock aprobado no demuestra disponibilidad productiva. **Estado:** vigente.

Clasificación: PASS REAL, PASS QA LOCAL, PASS CONTRACTUAL, BLOCKED EXTERNAL,
OFF INTENCIONAL, FAIL. Todas permanecen desactivadas por defecto.

| Integración | Estado | Evidencia existente | Límite | Condición de activación |
|---|---|---|---|---|
| SRI XML/XSD | PASS QA LOCAL | F21 validó XML sintético contra XSD oficial privado; test oficial R0 `1 passed` en 59.56 s | XSD no versionado | Configuración empresarial y paquete oficial |
| SRI XAdES/SOAP/RIDE | PASS QA LOCAL | F22: firma PKCS#12, simulador SOAP, estados y RIDE | Sin certificado ni SRI oficial | Certificado QA autorizado y pruebas oficiales |
| SRI producción | BLOCKED EXTERNAL | Proveedores `disabled` | Sin autorización tributaria | Configuración, pruebas y aprobación |
| SMTP | PASS QA LOCAL | Mailpit real en loopback; texto/HTML UTF-8 | Sin entrega externa | SMTP empresarial autorizado y destinatario controlado |
| WhatsApp | PASS CONTRACTUAL / BLOCKED EXTERNAL | Adaptador Meta, firma, replay y estados con mocks | Sin cuenta, token ni tráfico real | Cuenta Meta, plantillas y consentimiento |
| ClamAV | PASS QA LOCAL | Daemon 1.5.4, limpio/EICAR, 11 regresiones F21 | No repetido aún en candidato actual | Runtime candidato autorizado |
| CDR | OFF INTENCIONAL / BLOCKED EXTERNAL | Fail-closed `cdr_provider_unavailable` | Sin motor homologado | Proveedor evaluado y autorizado |
| Strix | BLOCKED EXTERNAL | Evaluación F21, no ejecución | Sin LLM/presupuesto/autorización | Misión ofensiva autorizada |
| GA4 público | PASS QA LOCAL / OFF INTENCIONAL | RCT-01: consentimiento y carga pública interceptada en Chromium, Firefox y WebKit | Sin propiedad real ni validación jurídica | Identificador empresarial válido, consentimiento, revisión jurídica y autorización |
| MapLibre/MapTiler | PASS CONTRACTUAL / OFF INTENCIONAL | Carga pública condicionada a `external_media` | Sin token/dominio productivo verificado | Proveedor y transferencia de datos aprobados |
| Cloudinary / S3 compatible | PASS CONTRACTUAL / OFF INTENCIONAL | Adaptadores y fallbacks controlados | Sin ciclo real sobre infraestructura candidata | Storage, credenciales, retención y egreso aprobados |
| Webhooks salientes | PASS QA LOCAL | Firma HMAC, SSRF, idempotencia, lease y reintentos verificados sin endpoint real | TLS/destino externo pendientes | Endpoint autorizado y smoke de entrega controlado |

## Regla

Un mock no certifica un proveedor real. Una aceptación SMTP no equivale a
entrega. `RECIBIDA` no equivale a `AUTORIZADA`. La ausencia de un módulo
opcional no invalida los módulos obligatorios configurados.
