# Matriz de gates — Release Readiness

Criterios: PASS, FAIL, BLOCKED, SKIP, NOT APPLICABLE. Un gate solo pasa con
evidencia reproducible en el commit indicado.

| Gate | Subbloque | Estado | Evidencia | Límite / próximo paso |
|---|---|---|---|---|
| R0 | Estabilización | EN CURSO | Checkpoint; HEAD `1a6742d1`; regresión y Chromium aprobados | Dependencias, cross-browser y concurrencia |
| R0.1 | Dependencias | EN CURSO | QA: Django 5.2.19, cryptography 50.0.2, pypdf 6.21.4; compose producción usa `production.lock` | Construir candidato con lock y comparar inventario; host global no es la referencia |
| R0.2 | Regresión integral | EN CURSO | `2819 passed, 42 skipped`; Chromium 38/38; Firefox/WebKit en nueva ejecución | Completar Firefox/WebKit y perfil release |
| R0.3 | Concurrencia PostgreSQL 16 | PENDIENTE | — | Runner QA aislado; no usar SQLite para la afirmación |
| R0.4 | Auditoría documental/secretos | EN CURSO | Auditor bilingüe sin omisiones; Gitleaks histórico y árbol actual | Rotación histórica y cierre de hallazgos locales ignorados |
| R1 | Staging e infraestructura | PENDIENTE | Compose staging existente sin desplegar | Requiere entorno autorizado/TLS |
| R1.1 | Despliegue reproducible | PENDIENTE | — | Validar preflight y compose |
| R1.2 | Configuración segura | PENDIENTE | — | Deploy check representativo |
| R1.3 | TLS y redes | BLOCKED EXTERNAL | — | Dominio/certificado autorizado |
| R1.4 | Operación y monitorización | PENDIENTE | — | Health, logs, alertas |
| R1.5 | Backups/restore | PENDIENTE | — | Prueba QA aislada |
| R2 | Integraciones | PENDIENTE | Ver registro de integraciones | Clasificación individual |
| R2.1 | SRI | BLOCKED EXTERNAL | XSD oficial validado (`1 passed`); F22 QA local | Certificado, autorización y paquete XSD versionado |
| R2.2 | SMTP | PASS QA LOCAL | Mailpit F21 | Proveedor externo pendiente |
| R2.3 | WhatsApp | BLOCKED EXTERNAL | Mocks F21 | Cuenta Meta/credenciales |
| R2.4 | ClamAV/CDR | BLOCKED EXTERNAL | ClamAV F21; CDR ausente | Runtime candidato y motor CDR |
| R3 | Seguridad/resiliencia/capacidad | PENDIENTE | F22 82 pruebas; regresión R0 | Strix/capacidad/recuperación |
| R3.1 | Seguridad | EN CURSO | F22 QA local; regresión integral R0 | Revisión ofensiva y cierre de hallazgos |
| R3.2 | Pentesting | BLOCKED EXTERNAL | Strix no autorizado | Entorno, LLM y presupuesto |
| R3.3 | Secretos históricos | ABIERTO | Gitleaks: 26 históricos, 20 locales ignorados | Inventario de rotación sin exponer valores |
| R3.4 | Capacidad | PENDIENTE | — | Carga representativa acordada |
| R3.5 | Recuperación | PENDIENTE | — | Fallos controlados en QA |
| R4 | Beta humana | BLOCKED EXTERNAL | — | Personas y aceptación externa |
| R5 | Candidato de liberación | PENDIENTE | — | Empaquetado, hashes y veredicto |

## Regla de cierre

La misión puede cerrar documentalmente con gates externos abiertos, pero no
puede declarar producción apta sin las evidencias aplicables y aprobación
empresarial.
