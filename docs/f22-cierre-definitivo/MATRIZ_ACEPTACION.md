# F22 — Matriz de aceptación

Leyenda de estado: `PENDIENTE`, `EN CURSO`, `CUMPLIDO`, `PARCIAL`,
`BLOQUEADO EXTERNO`, `NO APLICA`.

Clasificación de evidencia: `MOCK`, `QA LOCAL`, `PROVEEDOR REAL`,
`PENDIENTE EXTERNO`, `PENDIENTE HUMANO`.

| ID | Componente | Estado inicial | Trabajo requerido | Prueba | Evidencia | Resultado | Pendiente externo | Estado final |
|---|---|---|---|---|---|---|---|---|
| F22.0 | Checkpoint inicial | No existía `docs/f22-cierre-definitivo/` | Crear estado activo y matriz | `git status`, baseline pytest/auditor | `ESTADO_ACTIVO.md`, este archivo | Repo, rama y HEAD verificados | Ninguno | CUMPLIDO |
| F22.1.1 | Configuración tributaria | Panel SRI base existente | Verificar y conservar RUC, razón social, establecimientos, secuenciales | Pruebas SRI base + F22 | `test_sri_base.py`, tests F22 | Configuración, establecimientos y secuencias revalidadas | Ninguno | CUMPLIDO |
| F22.1.2 | Validación XML/XSD | Validación local oficial F21 | Mantener y revalidar | pytest con XSD privado | `test_sri_base.py` | 29 passed, 1 skip (XSD oficial fuera del repo) | Paquete XSD oficial | PARCIAL |
| F22.1.3 | Firma XAdES | No implementada | Implementar firma y verificación independiente | pytest criptográfico con certificado sintético QA | `test_sri_signing_f22.py` | SHA-1/SHA-256, PKCS#12, tampering y clave errónea rechazados | Certificado real | CUMPLIDO (QA LOCAL) |
| F22.1.4 | Recepción SOAP | No implementada | Cliente con allowlist, timeout, idempotencia | pytest contractual con servidor simulado | `test_sri_transport_f22.py` | RECIBIDA → RECEIVED; DEVUELTA → REJECTED; endpoint no permitido bloqueado | Ambiente SRI real | CUMPLIDO (MOCK) |
| F22.1.5 | Autorización SOAP | No implementada | Consulta asíncrona y estados | pytest contractual | `test_sri_transport_f22.py` | AUTORIZADO con evidencia; EN PROCESO pendiente; NO AUTORIZADO rechazado | Ambiente SRI real | CUMPLIDO (MOCK) |
| F22.1.6 | Máquina de estados | Estados definidos, sin transiciones blindadas | Servicio de transición con reglas | pytest de transiciones inválidas | `test_sri_state_ride_f22.py` | Saltos inválidos rechazados; AUTHORIZED terminal y con evidencia | Ninguno | CUMPLIDO |
| F22.1.7 | RIDE | No implementado | RIDE solo desde documento autorizado | pytest de generación y gate | `test_sri_transport_f22.py`, `test_sri_state_ride_f22.py` | HTML/PDF solo desde AUTHORIZED; PDF legible por pypdf; no autorizado bloqueado | Ninguno | CUMPLIDO |
| F22.1.8 | Almacenamiento privado | Sin persistencia XML firmado | Guardar XML/respuestas en storage privado y auditoría | pytest de storage | `test_sri_signing_f22.py` | SHA-256/tamaño verificados en `PrivateMediaStorage`, ruta no pública | Ninguno | CUMPLIDO |
| F22.1.9 | Activación productiva | Bloqueada | Mantener feature flag OFF y bloqueo de producción | pytest de flag OFF y producción | `test_sri_signing_f22.py` | Firma/transporte OFF por defecto y producción bloqueada | Certificado + autorización | CUMPLIDO |
| F22.2.1 | SMTP | Probado local F21 | Revalidar regresiones | pytest notificaciones | `02-comunicaciones.md` | 16 passed, 2 skipped; proveedor `disabled` por defecto | SMTP comercial | CUMPLIDO (QA LOCAL) |
| F22.2.2 | WhatsApp | Contrato F21 | Revalidar contrato y gates | pytest notificaciones | `02-comunicaciones.md` | Contrato, firma, callbacks e idempotencia revalidados; sin tráfico real | Cuenta Meta | CUMPLIDO (MOCK) |
| F22.2.3 | Citas/flujo contacto | Implementado F19/F20 | Regresión dirigida | pytest citas | `02-comunicaciones.md` | 12 passed, 1 skipped (PostgreSQL) | Beta humana | CUMPLIDO (QA LOCAL) |
| F22.3.1 | ClamAV | Probado F21 | Revalidar | pytest documentos | `03-archivos-cdr.md` | 73 passed, 1 skipped (daemon vivo); fail-closed revalidado | Despliegue QA | CUMPLIDO (QA LOCAL) |
| F22.3.2 | CDR | Fail-closed | Documentar restricción segura | pytest CDR requerido | `03-archivos-cdr.md` | `cdr_provider_unavailable` mantiene archivo bloqueado | Motor homologado | BLOQUEADO EXTERNO |
| F22.4.1 | Responsive matriz | F21 con 7 BLOCKED | Actualizar evidencia y resolver bloqueos propios | Auditoría de biblioteca | `04-responsive.md` | Sin cambios visuales F22; 0 FAIL; 7 BLOCKED esperados y documentados | Navegador físico | CUMPLIDO (QA LOCAL) |
| F22.5.1 | Auditoría bilingüe | 2 scripts F18 pendientes | Corregir cabeceras internas F18 | `audit_bilingual_documentation.py --strict` | `05-auditoria-bilingue.md` | Secciones ES/EN añadidas sin cambiar lógica; ambos scripts parsean | Ninguno | CUMPLIDO |
| F22.5.2 | Cobertura global | 638 módulos conformes | Reauditar todo el árbol | Auditor estricto | `05-auditoria-bilingue.md` | 648 módulos, 185 símbolos complejos, 232/54/7 web, 72 operaciones; 0 omisiones | Ninguno | CUMPLIDO |
| F22.6.1 | Seguridad/regresiones | Controles existentes | Revisión dirigida | Suite seguridad | `06-seguridad-regresiones.md` | 82 passed; RBAC, scope, sesión, rate limit y flags | Pentest/Strix | CUMPLIDO (QA LOCAL) |
| F22.7.1 | Regresión funcional | F21 verde | Reejecutar suites focalizadas | pytest | `06-seguridad-regresiones.md` | 130 passed, 5 skipped, 0 FAIL | PostgreSQL real | CUMPLIDO (QA LOCAL) |
| F22.8.1 | Guía empresarial | Parcial | Crear/actualizar guía | Revisión documental | `07-guia-empresarial.md`, `MODULOS.md`, `CONFIGURACION.md` | Activación ordenada, flags, SRI QA y gates documentados | Configuración real | CUMPLIDO |
| F22.9.1 | Pruebas finales | — | Ejecutar y clasificar | Varias | `08-pruebas-finales.md` | 202 passed, 5 skipped, 0 FAIL; Ruff, check, migraciones y bilingüe OK | Gates externos | CUMPLIDO (QA LOCAL) |
| F22.10.1 | Congelación funcional | No existía | Crear alcance congelado | Revisión | `09-congelacion-funcional.md` | Alcance, exclusiones, reglas y rollback documentados | Ninguno | CUMPLIDO |
| F22.11.1 | Documentación final | F21 existente | Informe final y actualizaciones | Revisión | `INFORME_FINAL.md` | Entregado, evidencia, commits, gates y riesgos consolidados | Ninguno | CUMPLIDO |
| F22.12.1 | Commits/push | HEAD 3957a5df | Commits seguros y push fast-forward | `git log`, gitleaks | `git log`, `git push` | Push `91e1ac2f..64ea34f6`; 8 commits; local=remoto verificado; sin fugas | Ninguno | CUMPLIDO |

## Regla de cierre

Un requisito solo pasa a `CUMPLIDO` cuando existe código, prueba ejecutada y
evidencia registrada. Un mock no se contabiliza como proveedor real. Un
`RECIBIDA` del SRI no se contabiliza como `AUTORIZADA`.
