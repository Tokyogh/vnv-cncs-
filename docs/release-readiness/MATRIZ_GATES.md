# Matriz de gates — Release Readiness

> **Propósito.** Consolida gates, evidencia y bloqueos para QA, Seguridad,
> Operaciones y responsables de release. Las mediciones locales vigentes
> corresponden al candidato R6; los bloqueos externos se conservan aunque el
> perfil release local resulte verde. El detalle está en
> [`ESTADO_RCT.md`](ESTADO_RCT.md).

Actualizada: 2026-11-25. Criterios: PASS, FAIL, BLOCKED, SKIP y NOT
APPLICABLE. Un gate solo pasa con evidencia reproducible en el commit indicado.

| Gate | Subbloque | Estado | Evidencia | Límite / próximo paso |
|---|---|---|---|---|
| R0 | Estabilización | PASS QA LOCAL | R6: release 17/17; regresión 2.899 passed/45 skipped; E2E 123/123 | Repetir en staging autorizado; 2 warnings esperados prueban fallo cerrado contra host inválido |
| R0.1 | Dependencias | PASS QA LOCAL | Lock con DRF 3.18.3, Pillow 13.0.0, certifi 2026.10.23; `pip-audit` 0; runtime sin `pip` | Repetir auditoría en cada rebuild |
| R0.2 | Regresión integral | PASS QA LOCAL | PostgreSQL: 2.899 passed, 45 skipped; Chromium/Firefox/WebKit 41/41 cada uno, 123/123 total | Repetir integral si cambia el candidato; no sustituir por reintentos focalizados |
| R0.3 | Concurrencia PostgreSQL 16 | PASS QA LOCAL | Línea base R0: 17 passed, 116 deselected | Repetir en staging si cambia infraestructura |
| R0.4 | Documentación/secretos | PASS QA LOCAL | Auditor bilingüe; Gitleaks 8.30.1: 0 en 371 commits, con `nd.txt` expresamente fuera del alcance | Evidencia privada ignorada no se publica |
| R1 | Staging e infraestructura | BLOCKED EXTERNAL | Compose y candidato locales verificados | Requiere entorno autorizado |
| R1.1 | Despliegue reproducible | PASS QA LOCAL | R6 desde `253a756f`, digest `sha256:ee66c7ed…`; archivo limpio 1.583 entradas, runtime UID 10001 y topología endurecida | Borde real, registro y firma pendientes |
| R1.2 | Configuración segura | PASS QA LOCAL | `check --deploy` y aislamiento del `.env` empresarial aprobados | Repetir con secretos de staging |
| R1.3 | TLS y redes | BLOCKED EXTERNAL | — | Dominio/certificado autorizado |
| R1.4 | Operación/monitorización | PASS QA LOCAL | Health live/ready, Celery y logs estructurados validados en topología local | Alertas y borde real pendientes |
| R1.5 | Backup/restore | PASS QA LOCAL | Backup/restore aislado; recuperación 208/208 verificada | Repetir en infraestructura real |
| R2 | Integraciones | MIXTO | Registro individual de integraciones | Proveedores/configuración reales |
| R2.1 | SRI | BLOCKED EXTERNAL | Validación local y XSD privado previo | Certificado, ambiente y aprobación tributaria |
| R2.2 | SMTP | PASS QA LOCAL | Mailpit/mocks | Proveedor externo pendiente |
| R2.3 | WhatsApp | BLOCKED EXTERNAL | Adaptador/mocks | Cuenta Meta y credenciales |
| R2.4 | ClamAV/CDR | BLOCKED EXTERNAL | Controles locales previos; CDR no disponible | Motores y política operativa |
| R3 | Seguridad/resiliencia/capacidad | PARCIAL | Regresión verde; recuperación local aprobada; D-025 y D-010 abiertos | Upstream/Owner, pentest y capacidad formal |
| R3.1 | Seguridad | PARCIAL | Python 0 vulnerabilidades; Trivy 0.76.2 con DB oficial del 25-nov: 0 CRITICAL, 13 CVE Debian HIGH únicas/56 ocurrencias, ninguna con parche para Trixie; 0 secretos | Mitigaciones revisadas; aceptación Owner/Seguridad o actualización oficial pendiente (D-025) |
| R3.2 | Pentesting | BLOCKED EXTERNAL | Strix no ejecutado | Autorización, entorno, LLM y presupuesto |
| R3.3 | Secretos históricos | BLOCKED EXTERNAL | Gitleaks 0 hallazgos actuales en 371 commits; procedimiento de rotación formalizado | Owner/Operaciones debe aportar inventario redactado y evidencia legítima de rotación/revocación (D-010) |
| R3.4 | Capacidad | PARCIAL | R6: dos pasadas 10×100 por tres rutas, 600/600 HTTP 200; p95 caliente 28,86–397,24 ms; login frío 2.576,37 ms | Falta carga representativa, warm-up acordado e infraestructura real; no es SLA |
| R3.5 | Recuperación | PASS QA LOCAL | Fallos controlados de Redis, Celery y PostgreSQL con recuperación | Repetir en staging |
| R4 | Beta humana | BLOCKED EXTERNAL | — | Personas y aceptación externa |
| R5 | Candidato de liberación | PARCIAL / VEREDICTO B | R6 local reproducible, release 17/17 y manifiesto `CANDIDATO_R6.md` | D-025/D-010, firma, registro, staging y gates externos; no promover a producción |

## Regla de cierre

El perfil QA puede informar `release_ready=true` para sus 17 controles locales.
Eso no cierra R1.3, R2, R3.1/R3.2/R3.4, R4 ni la aceptación empresarial.
No declarar producción apta mientras esos controles aplicables permanezcan
abiertos.
