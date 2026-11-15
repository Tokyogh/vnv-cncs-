# Matriz de gates — Release Readiness

Actualizada: 2026-11-15. Criterios: PASS, FAIL, BLOCKED, SKIP y NOT
APPLICABLE. Un gate solo pasa con evidencia reproducible en el commit indicado.

| Gate | Subbloque | Estado | Evidencia | Límite / próximo paso |
|---|---|---|---|---|
| R0 | Estabilización | PASS QA LOCAL | `release` 17/17; 2.838 pruebas; 114/114 E2E; quick 5/5 | Gates R1+ y riesgo base |
| R0.1 | Dependencias | PASS QA LOCAL | Lock con DRF 3.18.3, Pillow 13.0.0, certifi 2026.10.23; `pip-audit` 0; runtime sin `pip` | Repetir auditoría en cada rebuild |
| R0.2 | Regresión integral | PASS QA LOCAL | PostgreSQL: 2.838 passed, 42 skipped; Chromium/Firefox/WebKit 38/38 cada uno | 2 warnings esperados por host inválido |
| R0.3 | Concurrencia PostgreSQL 16 | PASS QA LOCAL | Línea base R0: 17 passed, 116 deselected | Repetir en staging si cambia infraestructura |
| R0.4 | Documentación/secretos | PASS QA LOCAL | Auditor bilingüe; Gitleaks 0 en 343 commits | Evidencia privada ignorada no se publica |
| R1 | Staging e infraestructura | BLOCKED EXTERNAL | Compose y candidato locales verificados | Requiere entorno autorizado |
| R1.1 | Despliegue reproducible | PASS QA LOCAL | Imagen exacta `e353a24a`, digest `sha256:a09fc81d…`; topología app validada | Borde real pendiente |
| R1.2 | Configuración segura | PASS QA LOCAL | `check --deploy` y aislamiento del `.env` empresarial aprobados | Repetir con secretos de staging |
| R1.3 | TLS y redes | BLOCKED EXTERNAL | — | Dominio/certificado autorizado |
| R1.4 | Operación/monitorización | PASS QA LOCAL | Health live/ready, Celery y logs estructurados validados en topología local | Alertas y borde real pendientes |
| R1.5 | Backup/restore | PASS QA LOCAL | Backup/restore aislado; recuperación 208/208 verificada | Repetir en infraestructura real |
| R2 | Integraciones | MIXTO | Registro individual de integraciones | Proveedores/configuración reales |
| R2.1 | SRI | BLOCKED EXTERNAL | Validación local y XSD privado previo | Certificado, ambiente y aprobación tributaria |
| R2.2 | SMTP | PASS QA LOCAL | Mailpit/mocks | Proveedor externo pendiente |
| R2.3 | WhatsApp | BLOCKED EXTERNAL | Adaptador/mocks | Cuenta Meta y credenciales |
| R2.4 | ClamAV/CDR | BLOCKED EXTERNAL | Controles locales previos; CDR no disponible | Motores y política operativa |
| R3 | Seguridad/resiliencia/capacidad | PARCIAL | Regresión verde; recuperación local aprobada; D-025 abierto | Upstream, pentest y capacidad formal |
| R3.1 | Seguridad | PARCIAL | Python 0 vulnerabilidades; Trivy: 0 HIGH/CRITICAL con parche disponible | 38 CVE Debian únicas sin parche (D-025) |
| R3.2 | Pentesting | BLOCKED EXTERNAL | Strix no ejecutado | Autorización, entorno, LLM y presupuesto |
| R3.3 | Secretos históricos | PASS QA LOCAL | Gitleaks 0 hallazgos en 343 commits | Rotación operativa externa si aplica |
| R3.4 | Capacidad | PARCIAL | Smoke 10×100 por ruta, 100 % 200 | Falta carga representativa acordada |
| R3.5 | Recuperación | PASS QA LOCAL | Fallos controlados de Redis, Celery y PostgreSQL con recuperación | Repetir en staging |
| R4 | Beta humana | BLOCKED EXTERNAL | — | Personas y aceptación externa |
| R5 | Candidato de liberación | PARCIAL | Imagen local reproducible, gates técnicos verdes y manifiesto R5.1 | D-025, firma, registro y gates externos |

## Regla de cierre

El perfil QA puede informar `release_ready=true` para sus 17 controles locales.
Eso no cierra R1.3, R2, R3.1/R3.2/R3.4, R4 ni la aceptación empresarial.
No declarar producción apta mientras esos controles aplicables permanezcan
abiertos.
