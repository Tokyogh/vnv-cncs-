# Registro de integraciones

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

## Regla

Un mock no certifica un proveedor real. Una aceptación SMTP no equivale a
entrega. `RECIBIDA` no equivale a `AUTORIZADA`. La ausencia de un módulo
opcional no invalida los módulos obligatorios configurados.
