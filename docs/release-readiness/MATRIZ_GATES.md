# Matriz de gates — Release Readiness

Criterios: PASS, FAIL, BLOCKED, SKIP, NOT APPLICABLE. Un gate solo pasa con
evidencia reproducible en el commit indicado.

| Gate | Subbloque | Estado | Evidencia | Límite / próximo paso |
|---|---|---|---|---|
| R0 | Estabilización | PASS QA LOCAL | HEAD `80dc0a0a`; regresión, estáticos, Chromium, cross-browser focalizado, concurrencia y secretos | Gates externos R1+ |
| R0.1 | Dependencias | PASS QA LOCAL | Candidato `vinova-pro:2.0.0` reconstruido desde `production.lock`; Django 5.2.18, cryptography 50.0.2, psycopg 3.3.6, Celery 5.6.3, redis 8.1.0; digest `sha256:835da77d…` | QA usa rangos dev (D-014, aceptado) |
| R0.2 | Regresión integral | PASS QA LOCAL | `2819 passed, 42 skipped`; estáticos OK; Chromium 38/38 + 2/2; Firefox 1/1; WebKit 8/8; 11 E2E focalizadas persistidas | Rerun cross-browser completo opcional; perfil release pendiente |
| R0.3 | Concurrencia PostgreSQL 16 | PASS QA LOCAL | `17 passed, 116 deselected`, 50,67 s, base `vinova_r03` | — |
| R0.4 | Auditoría documental/secretos | PASS QA LOCAL | Auditor bilingüe `--strict` EXIT 0; Gitleaks 0 hallazgos en árbol y 336 commits con `.gitleaks.toml` acotado | Rotación operativa de `.env` locales fuera de Git |
| R1 | Staging e infraestructura | PENDIENTE | Compose staging existente sin desplegar | Requiere entorno autorizado/TLS |
| R1.1 | Despliegue reproducible | PENDIENTE | Imagen de candidato construida con lock | Falta despliegue/staging autorizado |
| R1.2 | Configuración segura | PASS QA LOCAL | `check --deploy` con `config.settings.production` y entorno representativo: sin issues | No sustituye verificación en staging |
| R1.3 | TLS y redes | BLOCKED EXTERNAL | — | Dominio/certificado autorizado |
| R1.4 | Operación y monitorización | PENDIENTE | — | Health, logs, alertas |
| R1.5 | Backups/restore | PASS QA LOCAL | Backup full verificado, restore compatible y restauración en base aislada: 92/92 migraciones, marcador 1/1 (`private/qa_reports/r0-r15-drill.log`) | Repetir sobre infraestructura real |
| R2 | Integraciones | PENDIENTE | Ver registro de integraciones | Clasificación individual |
| R2.1 | SRI | BLOCKED EXTERNAL | XSD oficial validado (`1 passed`); F22 QA local | Certificado, autorización y paquete XSD versionado |
| R2.2 | SMTP | PASS QA LOCAL | Mailpit F21 | Proveedor externo pendiente |
| R2.3 | WhatsApp | BLOCKED EXTERNAL | Mocks F21 | Cuenta Meta/credenciales |
| R2.4 | ClamAV/CDR | BLOCKED EXTERNAL | ClamAV F21; CDR ausente | Runtime candidato y motor CDR |
| R3 | Seguridad/resiliencia/capacidad | PENDIENTE | F22 82 pruebas; regresión R0 | Strix/capacidad/recuperación |
| R3.1 | Seguridad | EN CURSO | F22 QA local; regresión integral R0 | Revisión ofensiva y cierre de hallazgos |
| R3.2 | Pentesting | BLOCKED EXTERNAL | Strix no autorizado | Entorno, LLM y presupuesto |
| R3.3 | Secretos históricos | PASS QA LOCAL | Gitleaks: 0 hallazgos reales en 336 commits; falsos positivos verificados (hashes, fixtures, assets vendorizados) | `.env` locales ignorados: rotación operativa si se compartieron |
| R3.4 | Capacidad | PENDIENTE | — | Carga representativa acordada |
| R3.5 | Recuperación | PENDIENTE | — | Fallos controlados en QA |
| R4 | Beta humana | BLOCKED EXTERNAL | — | Personas y aceptación externa |
| R5 | Candidato de liberación | PARCIAL | Imagen `vinova-pro:2.0.0` verificada contra lock; hashes y manifiesto en `CANDIDATO_R5.md` | Firma/publicación y gates externos |

## Regla de cierre

La misión puede cerrar documentalmente con gates externos abiertos, pero no
puede declarar producción apta sin las evidencias aplicables y aprobación
empresarial.
