```md
# AGENTS.md — VINOVA PRO
## Auditoría Integral + Master Documentation

> Este archivo es vinculante durante toda la iniciativa.
> Debe leerse una vez al inicio y utilizarse como fuente operativa de verdad.
> No modificar este archivo salvo para actualizar el `EXECUTION STATE` y los checkpoints definidos aquí.

---

# 0. EXECUTION STATE

```text
INITIATIVE: VINOVA PRO — AUDITORÍA INTEGRAL + MASTER DOCUMENTATION

CURRENT_PHASE: D10
PHASE_STATUS: PASS
CURRENT_STEP: D10 cierre — reporte final persistente, commit realizado

RESUME:
D10 cierre ejecutado. docs/VINOVA_PRO_FINAL_REPORT.md creado con closure flags: AUDIT_COMPLETE TRUE, AUDIT_COMPLETE_WITH_PENDING_ITEMS TRUE, CRITICAL_OPEN FALSE, HIGH_OPEN FALSE, MEDIUM_OPEN FALSE, LOW_OPEN TRUE (D5-5), INFO_OPEN TRUE (D5-4/D5-6), SAFE_TO_RELEASE_CODE TRUE* (regresión VERDE sin críticos/high/medium; salvedad: steps release de cross-browser/deploy no ejecutados), SAFE_TO_RELEASE_PUSH NO, VISUAL_APPROVED NO, FINAL_HUMAN_REVIEW PENDIENTE, PUSH_AUTHORIZED NO. Respuesta formal a cobertura (roles/pantallas/módulos/flujos/permisos/scopes/seguridad/navegadores), problemas corregidos (7) y abiertos (3), validación D8 (2119p/24s PG, e2e 22/22, 4/4 concurrencia, security 1642, visual 302+24, snapshot 8/8) y pendientes por severidad + NO VERIFICADOs. Estado final: AUDIT COMPLETE WITH PENDING ITEMS (PUSH NO).

RESULTADO D8:
- Compilación/estática: static.ruff PASS, django.check PASS, migrations.drift PASS (sin cambios), release.readiness PASS, dependencies.check (pip check) PASS. openapi.validate PASS.
- tests.full sobre PostgreSQL real aislado (settings.test + VINOVA_QA_DATABASE_ADMIN_URL): 2119 passed, 24 skipped (22 son e2e.marker que corren en e2e.chromium). smoke 50 passed.
- E2E Chromium headless 22/22 passed (test_01..test_10, incluye responsive/keyboard/accessibility, drawer móvil, catálogo, login, denials). Evidencia screenshots/traces en qa-<id>-e2e-evidence.zip.
- Concurrencia real: apps/leads/tests/test_conversion_concurrency_v110.py 4 passed contra PostgreSQL (docker vinova-d8-pg, DB aislada vinova_d8). Confirma que los 3 FAIL de SQLite son solo ambiente.
- Visual D8: visual_audit 2 passed (matrix 302 checkpoints 0 fallos: 13 roles × Light/Dark × 3 viewports, sin overflow horizontal, sin errores JS no capturados, data-theme correcto; states 6 estados × 2 temas × 2 viewports, 0 fallos, 0 notes: la página 403 propia ya aplica tema). ui_snapshot 8/8 (overflow-x False en 1920x1080).
- E2E local ejecutado con el bundle playwright por defecto (chromium_headless_shell-1223 ya instalado vía `python -m playwright install chromium`).

HALLAZGOS D5/D6 SIN CORREGIR (documentar en D9):
- /api/, /api/v1/, /api/v1/meta/ → 200 a usuarios autenticados (enumeración de rutas/versionado, sin datos; meta/ es el health-check oficial de clientes API, cubierto por tests). INFO.
- /security/2fa/challenge/ accesible con sesión sin flujo 2FA (no permite avanzar sin secreto válido). LOW.
- VINOVA_API_DOCS_PUBLIC default True en base/local, production.py lo fuerza a False. INFO (riesgo solo sin production.py).

NOTA DE ENTORNO (reproducibilidad local): E2E local ya funciona con el bundle por defecto de playwright 1.60.0 (chromium_headless_shell-1223 instalado con `python -m playwright install chromium`). Fallback legacy si hiciera falta: VINOVA_E2E_EXECUTABLE_PATH=%LOCALAPPDATA%\ms-playwright\chromium-1243\chrome-win64\chrome.exe. Para runner QA local usar DJANGO_SETTINGS_MODULE=config.settings.test + VINOVA_QA_DATABASE_ADMIN_URL + VINOVA_QA_REDIS_URL + `--no-persist` (la tabla quality_qualityrun no existe en el sqlite de test; sin settings.test falla por cache Redis). Docker: vinova-d8-pg (postgres:16-alpine, vinova/vinova:5432) y vinova-d8-redis (redis:7-alpine:6379), stop tras capturar evidencia.

REGISTRO D5 (fase cerrada, necesario para D9):
- Fixes: f11ea1b branch-IDOR en imports (lectura+mutación) y scope de documentos que ignoraba starts_at/expires_at (apps/imports/{selectors,views,forms}.py, apps/imports/api/views.py, apps/documents/selectors.py); 16a9316 14 vistas devolvían 500 a anónimos por llamar has_perm_code/can_* antes del chequeo de sesión (apps/analytics/views.py, apps/audit/views.py, apps/leads/views.py, apps/api/internal_views.py y los 9 dashboards de apps/dashboard/views.py) con regresión sweep de 756 rutas anónimas sin 5xx; ce9bd84 suites deny-by-default (exports, CSRF en 12 endpoints, exposición de información, acceso sin roles).
- Superficie cubierta: auth/sesiones, authz por capa, scopes por sucursal, IDOR, CSRF, XSS (sin |safe/mark_safe/autoescape/inyección innerHTML), SQLi (solo parametrizadas), uploads, exports, CSP/headers, rate limiting, flag VINOVA_MODULE_POST_SALES_ENABLED (GET y POST → 404), health sin secretos, docs API, media no servida, 404/500 sin traceback.
- tests/security = 1642 PASS + 1 SKIP; suite host 2089 passed + 2 skipped + 3 FAIL SOLO por SQLite (tests/e2e de concurrencia de leads corren contra PostgreSQL en el runner).

HALLAZGOS D5 NO CORREGIDOS (documentar en D9):
- INFO: /api/, /api/v1/, /api/v1/meta/ devuelven 200 a cualquier usuario autenticado (enumeración de rutas/versionado, sin datos). /security/2fa/challenge/ accesible con sesión sin flujo 2FA (no permite avanzar sin secreto). LOW.
- INFO: VINOVA_API_DOCS_PUBLIC tiene default True en config/settings/base.py y local; production.py lo fuerza a False. Riesgo solo si se despliega sin production.py.

Siguiente: iniciativa CERrada en D10 (código, documentación y evidencia completas). Solo quedan pendientes: release steps del runner QA, carga/deploy de producción, VISUAL APPROVED humano, FINAL_HUMAN_REVIEW y decisión de PUSH (PUSH_AUTHORIZED NO). Revisión visual humana y credenciales reales de cuentas QA permanecen NO VERIFICADO/PENDIENTE.

LAST_COMPLETED:
D0/D1 — Descubrimiento y arquitectura (master doc inicial). D2 — Matriz estática de 13 roles y permisos, reglas UserRole de sucursal/vigencia, pruebas branch/ownership/API; 81 role/scope cases PASS; corregidas cuatro expectativas de test obsoletas sin cambio de producto. D3 (recorrido sintético) — Playwright 13 roles × 23 rutas PASS, vehicle branch-IDOR y flag Postventa OFF PASS; evidencia en d3-role-matrix-pass1. D4 — suite E2E de producto 22/22 PASS Chromium (d4-e2e-all-pass1) y cierre con runner QA `full` en PostgreSQL real 9/9 checks PASS (pg-full-run3): tests.full 451 passed + 22 skipped (E2E corre en e2e.chromium), migrations.drift sin cambios, release.readiness 9/9, openapi.validate PASS. Corrección de tooling: lint contract explícito en pyproject.toml elimina el falso fallo de ruff por deriva de versión en la imagen. D5 — seguridad y autorización: 1642 tests PASS en tests/security (authorization matrix, defensive controls, anonymous surface, privilege escalation, export authorization, information exposure, CSRF); 3 bugs corregidos (branch-IDOR en imports + scope de documentos; 14 vistas con 500 a anónimos) y hallazgos INFO/LOW documentados arriba. D6 — auditoría visual completa: 302 checkpoints de matriz por rol + 24 de estados, 0 fallos en 13 roles × Light/Dark × 3 viewports, evidencia d6-visual-audit-pass1 (además del snapshot previo d6-ui-snapshot-pass3: 8/8 PASS); hallazgo nuevo de plantillas de error por defecto documentado arriba. D7 — bug hunt + fixes: N+1 de vehículos corregido en 11 archivos, agregaciones en executive_summary_context y admin_dashboard_context, plantillas propias 403/404/500 (cierra hallazgo D6), provisioning QA validado sin exponer credenciales, action sweep 20/20; suite no-E2E 2116 passed + 2 skipped + 3 FAIL solo por SQLite (concurrencia de leads, PostgreSQL-only); tests/security+performance 1669 passed + 1 skipped. D8 — regresión completa VERDE: runner QA `full` en PostgreSQL real aislado + Redis + Chromium 9/9 PASS (tests.full 2119 passed + 24 skipped 6:19; smoke 50; e2e.chromium 22/22; ruff/django.check/migrations.drift/release.readiness/openapi/dependencies PASS); concurrencia de leads 4 passed directa contra PG aislado (confirma 3 FAIL de SQLite = solo ambiente); auditoría visual re-ejecutada 2 passed (302 checkpoints matrix + 24 states, 0 fallos, notes 0: denied-403 ya aplica data-theme = cierre evidencia visual del hallazgo D6) + ui_snapshot 8/8; evidencia persistida en private/qa_reports/full-audit/d8-full-run/, d8-visual-audit/, d8-ui-snapshot/. D9 — master documentation: docs/VINOVA_PRO_MASTER_DOCUMENTATION.md reescrito de borrador D0 a documento maestro final sincronizado con el producto verificado (identidad single-tenant NO SAAS, stack Python 3.12/Django 5.2.16/DRF/PG16/Redis/Celery, 26 apps y 45 migraciones con inventario de modelos, matriz de 13 roles y permisos del seed, flags reales, seguridad D5, UI/responsive/Light-Dark, concurrencia PG 4/4, rendimiento D7, testing D2-D8, runner QA quick/full/release, contradicciones documentales, hallazgos corregidos D5-1..D7-2 y abiertos D5-4/D5-5/D5-6, deuda/pendientes y estado AUDIT COMPLETE WITH PENDING ITEMS; PUSH NO). D10 — cierre: docs/VINOVA_PRO_FINAL_REPORT.md creado con closure flags (AUDIT_COMPLETE TRUE, CRITICAL/HIGH/MEDIUM OPEN FALSE, LOW_OPEN TRUE D5-5, INFO_OPEN TRUE D5-4/D5-6, SAFE_TO_RELEASE_CODE TRUE con salvedad de release steps, SAFE_TO_RELEASE_PUSH NO, VISUAL_APPROVED NO, FINAL_HUMAN_REVIEW PENDIENTE, PUSH_AUTHORIZED NO); cobertura formal, problemas corregidos (7)/abiertos (3), validación D8 y pendientes por severidad; estado final AUDIT COMPLETE WITH PENDING ITEMS (PUSH NO).

MASTER_DOC:
docs/VINOVA_PRO_MASTER_DOCUMENTATION.md

QA_EVIDENCE:
private/qa_reports/full-audit/

FINAL_HUMAN_REVIEW:
Pendiente al finalizar toda la iniciativa.

PUSH_AUTHORIZED:
NO
```

## Regla de continuidad

El `EXECUTION STATE` funciona como checkpoint permanente.

Después de cada bloque importante:

1. Actualizar `CURRENT_STEP`.
2. Actualizar `RESUME`.
3. Registrar `LAST_COMPLETED` cuando corresponda.
4. Guardar cambios.
5. Si una fase termina:
   - validar;
   - actualizar estado;
   - registrar resultado;
   - eliminar únicamente el bloque de instrucciones de la fase ya completada si hacerlo reduce contexto y no elimina reglas permanentes;
   - commit coherente;
   - continuar con la siguiente fase.

Si el agente se queda sin tokens:

1. NO reiniciar la iniciativa.
2. NO rehacer fases anteriores.
3. Actualizar el checkpoint antes de detenerse.
4. Indicar exactamente:
   - fase;
   - paso;
   - archivo/sistema afectado;
   - qué está terminado;
   - qué falta;
   - dónde continuar.

El siguiente agente debe continuar desde `CURRENT_PHASE`, `CURRENT_STEP` y `RESUME`.

---

# 1. OBJETIVO GENERAL

Realizar una auditoría integral de VINOVA PRO y producir una documentación maestra única y actualizada que represente el sistema real.

La auditoría debe revisar:

- arquitectura;
- backend;
- frontend;
- base de datos;
- modelos;
- migraciones;
- autenticación;
- autorización;
- roles;
- permisos;
- scopes;
- sucursales;
- ownership;
- módulos;
- feature flags;
- URLs;
- vistas;
- APIs;
- formularios;
- servicios;
- Celery;
- Redis;
- notificaciones;
- uploads;
- exports;
- dashboards;
- auditoría;
- seguridad;
- integridad;
- concurrencia;
- rendimiento;
- responsive;
- Light/Dark;
- UI/UX;
- flujos completos;
- errores;
- estados inválidos;
- permisos insuficientes;
- exposición de datos;
- deployment;
- configuración;
- documentación;
- deuda técnica;
- inconsistencias entre documentación y código.

No asumir que porque una funcionalidad existe en documentación está correctamente implementada.

La fuente principal de verdad será:

1. código actual;
2. comportamiento real de la aplicación;
3. base de datos QA;
4. tests;
5. E2E;
6. configuración actual;
7. documentación existente.

La documentación anterior puede estar desactualizada.

---

# 2. PRODUCTO — VINOVA PRO

VINOVA PRO NO ES SAAS.

## Modelo de instalación

Una instalación completa de VINOVA PRO pertenece a una sola empresa u organización.

Puede existir:

- una o varias sucursales;
- múltiples usuarios;
- administradores;
- gerentes;
- vendedores;
- trabajadores;
- departamentos;
- configuraciones;
- permisos;
- módulos opcionales;
- responsables de registros.

Pero una instalación no debe compartir datos de empresas independientes.

## NO implementar tenancy innecesario

NO introducir para resolver este concepto:

- tenant routing;
- tenant schemas;
- tenant databases;
- tenant domains;
- `tenant_id`;
- nuevos `company_id` únicamente para convertir el sistema en SaaS;
- aislamiento artificial por empresa dentro de una misma instalación.

Si existen actualmente modelos como `Company`, `Organization` u otros conceptos similares:

- auditarlos;
- documentar su función real;
- no eliminarlos automáticamente;
- no refactorizarlos únicamente por esta regla.

El aislamiento funcional debe basarse en:

- sucursal;
- usuario;
- rol;
- permisos;
- ownership;
- responsabilidad del registro;
- alcance funcional;
- módulos habilitados.

---

# 3. FILOSOFÍA DEL PRODUCTO

VINOVA PRO debe adaptarse a la organización.

> **“VINOVA debe adaptarse a la organización. La organización no debe adaptarse obligatoriamente a VINOVA.”**

La plataforma debe ser:

- modular;
- configurable;
- mantenible;
- profesional;
- segura;
- escalable dentro del modelo single-tenant;
- visualmente consistente;
- preparada para diferentes tipos de organizaciones automotrices.

Una organización puede, por ejemplo:

- utilizar solamente ventas;
- utilizar ventas + inventario;
- utilizar CRM;
- utilizar facturación;
- activar postventa;
- desactivar completamente mantenimiento;
- desactivar 3D;
- configurar sucursales;
- configurar permisos;
- configurar roles;
- configurar módulos.

---

# 4. MÓDULOS OPCIONALES

Los módulos opcionales deben poder activarse/desactivarse mediante configuración.

Cuando un módulo está OFF debe desaparecer o quedar bloqueado de forma coherente en:

- navegación;
- dashboards;
- botones;
- formularios;
- acciones;
- endpoints;
- backend;
- APIs;
- Celery;
- notificaciones;
- tareas programadas;
- URLs directas;
- accesos por permisos.

No basta con ocultar un botón mediante CSS.

No confiar exclusivamente en:

- JavaScript;
- templates;
- navegación;
- UI.

El backend debe proteger también la funcionalidad.

## Regla

Una feature flag debe tener comportamiento real.

---

# 5. FUNCIONALIDADES Y DECISIONES DE PRODUCTO

## Mantenimiento / Postventa

Postventa es opcional.

No asumir que todas las organizaciones necesitan:

- mantenimiento;
- planes de mantenimiento;
- intervalos universales;
- recordatorios automáticos basados en kilometraje.

No implementar estas reglas como obligación universal.

## 3D

El visor 3D es opcional.

Si está desactivado:

- no debe cargar;
- no debe aparecer;
- no debe romper la página;
- no debe descargar innecesariamente sus recursos.

## SRI

La integración SRI actual no es parte obligatoria del producto.

Si existe scaffold relacionado:

- mantenerlo desacoplado;
- no convertirlo en dependencia central;
- no activar integraciones externas por defecto.

Puede existir posteriormente como integración opcional.

## WhatsApp / Chat interno

No implementar chat interno tipo WhatsApp.

Sí pueden existir:

- recordatorios;
- notificaciones;
- comunicaciones;
- campañas;
- mensajes promocionales;
- mensajes personalizados al cliente.

---

# 6. REGLAS DE SEGURIDAD DE ARCHIVOS Y DATOS

## Nunca modificar

No modificar, eliminar, sobrescribir ni limpiar:

```text
.env
.env.*
nd.txt
credenciales
tokens
API keys
certificados
claves privadas
bases de datos reales
volúmenes
backups reales
media real
private real
```

Excepto cuando una acción explícita del usuario autorice una modificación concreta.

## nd.txt

`nd.txt` es PERSONAL y está FUERA DE ALCANCE.

REGLAS ABSOLUTAS:

- no leerlo;
- no inspeccionarlo;
- no imprimirlo;
- no modificarlo;
- no moverlo;
- no eliminarlo;
- no limpiarlo;
- no versionarlo;
- no revisar su contenido;
- no reportar su contenido;
- no bloquear trabajo por su existencia.

No mencionarlo en reportes salvo que sea estrictamente necesario indicar que está protegido y fuera de alcance.

---

# 7. CREDENCIALES DE QA

Las cuentas QA existentes pueden utilizarse para probar la aplicación.

REGLAS:

- preservar las cuentas;
- no eliminar credenciales;
- no cambiar contraseñas salvo necesidad explícita;
- no imprimir contraseñas;
- no incluir contraseñas en documentación;
- no incluir tokens en screenshots;
- no incluir secretos en reportes;
- no subir credenciales al repositorio.

Si existe un archivo local con credenciales QA:

- conservarlo;
- no versionarlo;
- no imprimirlo;
- no copiar sus secretos al master document.

---

# 8. GIT Y PROTECCIÓN DEL REPOSITORIO

Antes de modificar:

```text
git status
git branch
git diff
```

Preservar cualquier trabajo existente.

Nunca asumir que cambios no commiteados son basura.

## PROHIBIDO sin autorización explícita

```text
git reset --hard
git clean
git push --force
git push --force-with-lease
docker compose down -v
eliminaciones masivas de datos
borrado de migraciones
borrado de DB/volúmenes
```

No revertir trabajo de otro agente automáticamente.

Si existe trabajo no commiteado:

1. inspeccionarlo;
2. determinar si pertenece a la iniciativa;
3. conservarlo;
4. integrarlo o aislarlo de forma segura.

## Commits

Los commits deben ser:

- coherentes;
- pequeños cuando sea razonable;
- descriptivos;
- relacionados con la unidad de trabajo terminada.

No hacer commits basura.

## Push

No hacer push durante esta iniciativa salvo autorización explícita del usuario.

---

# 9. AUTONOMÍA

El agente debe trabajar de forma autónoma.

No pedir autorización para decisiones técnicas seguras y reversibles.

Puede:

- leer;
- analizar;
- modificar código;
- crear documentación;
- ejecutar tests;
- ejecutar E2E;
- crear fixtures QA;
- corregir bugs;
- refactorizar de forma localizada;
- mejorar seguridad;
- mejorar rendimiento;
- organizar evidencia;
- crear commits locales.

## Detenerse solamente por

- riesgo real de pérdida de datos;
- acción destructiva no autorizada;
- necesidad de credenciales externas;
- integración externa que requiere autorización;
- decisión de producto incompatible o ambigua;
- regresión crítica que no pueda resolverse;
- límite técnico real;
- límite de herramientas/uso.

No detenerse por:

- terminar una unidad;
- terminar un test;
- terminar un commit;
- terminar un módulo;
- haber completado una fase;
- falta de necesidad de revisión humana intermedia.

---

# 10. REGLA DE INICIATIVA ACTIVA

Durante esta iniciativa, estas instrucciones tienen prioridad sobre roadmaps históricos.

El objetivo actual es:

> Auditoría integral + documentación maestra.

No desviarse hacia:

- nuevas features no relacionadas;
- rediseños innecesarios;
- nuevas iniciativas;
- cambios de arquitectura sin relación;
- tareas históricas ya cerradas.

Si aparece una incidencia crítica relacionada:

- corregirla;
- probarla;
- documentarla;
- continuar.

Si aparece una tarea no crítica y no relacionada:

- registrarla como pendiente;
- no convertirla en nueva iniciativa.

---

# 11. DOCUMENTACIÓN MAESTRA

Crear y mantener:

```text
docs/VINOVA_PRO_MASTER_DOCUMENTATION.md
```

Este será el documento central.

Debe consolidar la información realmente existente.

No copiar ciegamente documentación vieja.

Si existe contradicción:

```text
CÓDIGO / COMPORTAMIENTO REAL > DOCUMENTACIÓN ANTIGUA
```

La contradicción debe quedar registrada.

Cuando algo no pueda comprobarse:

```text
NO VERIFICADO
```

No inventar información.

---

# 12. CONTENIDO MÍNIMO DEL MASTER DOCUMENT

El documento debe cubrir:

## 12.1 Identidad

- nombre;
- versión;
- propósito;
- modelo single-tenant;
- alcance;
- filosofía.

## 12.2 Arquitectura

- arquitectura general;
- frontend;
- backend;
- DB;
- Redis;
- Celery;
- almacenamiento;
- integraciones;
- deployment.

## 12.3 Stack

Documentar las tecnologías reales encontradas.

## 12.4 Estructura

Documentar:

- apps;
- módulos;
- templates;
- static;
- servicios;
- APIs;
- commands;
- tasks;
- tests;
- configuración.

## 12.5 Instalación

Documentar:

- entorno local;
- staging;
- producción;
- Docker;
- variables necesarias;
- comandos;
- migraciones;
- seeds;
- servicios.

Nunca incluir secretos reales.

## 12.6 Base de datos

Documentar:

- modelos;
- relaciones;
- constraints;
- índices;
- claves;
- migraciones;
- integridad;
- ownership;
- scopes.

## 12.7 Autenticación

Documentar:

- login;
- logout;
- sesiones;
- cookies;
- recuperación;
- seguridad;
- expiración;
- restricciones.

## 12.8 Autorización

Documentar:

- roles;
- permisos;
- scopes;
- sucursales;
- ownership;
- acceso horizontal;
- acceso vertical;
- acciones críticas.

## 12.9 Módulos

Documentar cada módulo:

- propósito;
- rutas;
- vistas;
- servicios;
- modelos;
- permisos;
- configuración;
- dependencias;
- estados.

## 12.10 Frontend

Documentar:

- layouts;
- componentes;
- CSS;
- JS;
- templates;
- responsive;
- temas;
- navegación;
- modales;
- formularios.

## 12.11 Backend

Documentar:

- views;
- forms;
- services;
- APIs;
- commands;
- tasks;
- validaciones.

## 12.12 Celery / Redis

Documentar:

- tasks;
- periodicidad;
- retries;
- idempotencia;
- dependencias;
- fallos.

## 12.13 Uploads

Documentar:

- tipos;
- validación;
- MIME;
- firma;
- tamaño;
- almacenamiento;
- permisos;
- descarga.

## 12.14 Exportaciones

Documentar:

- PDF;
- XLSX;
- CSV;
- otros formatos existentes;
- permisos;
- alcance de datos.

## 12.15 Notificaciones

Documentar:

- tipos;
- triggers;
- destinatarios;
- persistencia;
- tareas;
- configuración.

## 12.16 Auditoría

Documentar:

- eventos;
- actores;
- registros;
- trazabilidad;
- retención.

## 12.17 Seguridad

Documentar:

- CSRF;
- XSS;
- SQLi;
- IDOR;
- autorización;
- sesiones;
- cookies;
- uploads;
- rate limiting;
- CSP;
- headers;
- secretos;
- logging.

## 12.18 Concurrencia

Documentar operaciones críticas:

- reservas;
- ventas;
- conversiones;
- inventario;
- pagos;
- estados;
- asignaciones;
- acciones simultáneas.

## 12.19 Rendimiento

Documentar:

- consultas;
- N+1;
- índices;
- caché;
- assets;
- cargas;
- endpoints;
- páginas críticas.

## 12.20 Testing

Documentar:

- unit;
- integration;
- Django checks;
- migrations;
- E2E;
- Playwright;
- PostgreSQL;
- concurrencia;
- seguridad.

## 12.21 Deployment

Documentar:

- Docker;
- staging;
- producción;
- health checks;
- preflight;
- validaciones;
- rollback seguro.

## 12.22 Problemas

Documentar:

- bugs encontrados;
- bugs corregidos;
- deuda técnica;
- limitaciones;
- pendientes;
- NO VERIFICADO.

---

# 13. MATRIZ DE ROLES

Crear una matriz real de:

```text
ROL
↓
MÓDULO
↓
TAB
↓
URL
↓
VIEW
↓
SERVICE
↓
API
↓
DB
↓
ACCIÓN
↓
PERMISO
↓
SCOPE
↓
RESULTADO
```

No limitar la auditoría a “el botón aparece”.

Debe comprobarse:

- UI;
- URL directa;
- request;
- backend;
- servicio;
- DB;
- respuesta.

---

# 14. PRINCIPIO DE DENY-BY-DEFAULT

Toda acción sensible debe estar protegida.

No confiar únicamente en:

- ocultar botones;
- templates;
- JavaScript;
- navegación.

Debe existir autorización real en backend.

Comprobar especialmente:

- GET sensible;
- POST;
- PUT;
- PATCH;
- DELETE;
- acciones masivas;
- exports;
- descargas;
- uploads;
- cambios de estado;
- asignaciones;
- administración.

---

# 15. AUDITORÍA DE ROLES

Identificar todos los roles reales existentes.

Para CADA rol:

1. iniciar sesión;
2. comprobar dashboard;
3. comprobar navegación;
4. recorrer cada tab;
5. abrir cada subpágina;
6. abrir detalles;
7. abrir formularios;
8. abrir modales;
9. utilizar búsquedas;
10. usar filtros;
11. probar paginación;
12. probar exports;
13. probar uploads;
14. probar acciones;
15. probar cambios de estado;
16. comprobar errores;
17. comprobar estados vacíos;
18. comprobar loading;
19. comprobar validaciones;
20. comprobar permisos.

Además:

### Probar lo que el rol NO debe poder hacer.

Intentar de forma controlada:

- URL directa;
- ID de otro registro;
- otra sucursal;
- acción administrativa;
- API;
- POST directo;
- PATCH directo;
- DELETE directo;
- export no permitido;
- descarga no permitida.

Resultado esperado:

```text
DENEGADO
```

No basta con que el botón no aparezca.

---

# 16. AUDITORÍA DE SUCURSALES Y SCOPES

Cuando existan restricciones por sucursal:

Comprobar:

- listado;
- detalle;
- creación;
- edición;
- eliminación;
- export;
- descarga;
- asignación;
- filtros;
- APIs;
- URLs directas.

Probar:

```text
Sucursal A → registro A
Sucursal A → registro B
Sucursal B → registro A
```

Debe impedirse cualquier acceso no autorizado.

Especial atención a:

- IDOR;
- consultas sin filtro;
- `get_object`;
- servicios;
- exports;
- endpoints;
- AJAX/HTMX;
- acciones masivas.

---

# 17. AUDITORÍA DE FLOWS

Para cada flujo importante comprobar:

## Happy path

```text
inicio → acción → validación → persistencia → resultado
```

## Datos inválidos

- campos vacíos;
- formatos inválidos;
- valores negativos;
- valores imposibles;
- relaciones inexistentes.

## Datos incompletos

## Duplicados

## Registro inexistente

## Estado incompatible

## Permiso insuficiente

## Repetición de operación

## Cancelación

## Error de servidor

## Concurrencia

Cuando sea relevante probar simultáneamente:

- dos ventas;
- dos reservas;
- dos conversiones;
- dos asignaciones;
- dos cambios de estado;
- dos operaciones de inventario.

---

# 18. SEGURIDAD

Realizar auditoría defensiva.

## Authentication

Comprobar:

- login;
- logout;
- sesiones;
- expiración;
- cookies;
- acceso sin autenticación;
- endpoints protegidos.

## Authorization

Comprobar:

- horizontal privilege escalation;
- vertical privilege escalation;
- branch bypass;
- ownership bypass;
- permission bypass.

## IDOR

Manipular IDs únicamente en entorno QA.

Ejemplo conceptual:

```text
/record/101/
/record/102/
```

Comprobar que un usuario sin permiso no pueda acceder al 102.

## CSRF

Comprobar formularios y mutaciones.

## XSS

Comprobar inputs que se reflejan/renderizan.

## SQL Injection

Buscar:

- concatenación de SQL;
- filtros inseguros;
- raw queries;
- parámetros sin validación.

No realizar ataques destructivos.

## Upload security

Comprobar:

- extensión;
- MIME;
- firma real;
- tamaño;
- archivos falsificados;
- archivos renombrados;
- formatos peligrosos;
- descarga;
- acceso.

## Session security

Comprobar:

- cookies;
- Secure;
- HttpOnly;
- SameSite;
- expiración.

## CSP / headers

Comprobar:

- CSP;
- X-Content-Type-Options;
- Referrer-Policy;
- frame protections;
- otros headers existentes.

## Rate limiting

Comprobar donde sea relevante:

- login;
- endpoints sensibles;
- acciones abusables.

---

# 19. AUDITORÍA FRONTEND

Revisar:

- templates;
- layouts;
- componentes;
- CSS;
- JS;
- HTMX;
- formularios;
- modales;
- tablas;
- navegación;
- estados;
- errores.

Buscar:

- JS duplicado;
- CSS duplicado;
- reglas conflictivas;
- inline scripts innecesarios;
- inline styles innecesarios;
- templates gigantes;
- componentes duplicados;
- IDs duplicados;
- nombres ambiguos;
- listeners duplicados;
- cargas innecesarias.

No hacer mega-refactors estéticos sin necesidad.

---

# 20. UI / UX

La calidad visual debe comprobarse funcional y visualmente.

## Estados

Cada pantalla relevante debe comprobar:

- normal;
- hover cuando aplique;
- focus;
- disabled;
- loading;
- empty;
- error;
- success;
- modal;
- validación.

## Responsive

Validar mínimo:

```text
1440x900
768x1024
390x844
```

Comprobar:

- overflow horizontal;
- navegación;
- sidebar;
- tablas;
- filtros;
- formularios;
- modales;
- botones;
- imágenes;
- textos;
- cards.

No reducir simplemente todo.

La interfaz debe recomponerse correctamente.

## Light / Dark

Comprobar ambas cuando estén disponibles.

No aceptar:

- texto ilegible;
- contrastes pobres;
- superficies incorrectas;
- bordes invisibles;
- iconos invisibles;
- componentes con tema incorrecto.

---

# 21. VALIDACIÓN VISUAL

Usar Playwright cuando sea posible.

Capturar evidencia en:

```text
private/qa_reports/full-audit/
```

Organización recomendada:

```text
private/qa_reports/full-audit/
├── role-admin/
├── role-manager/
├── role-sales/
├── role-worker/
├── role-client/
├── auth/
├── security/
├── responsive/
├── dark/
└── bugs/
```

Usar únicamente roles realmente existentes.

No inventar roles.

Capturar:

- login;
- dashboard;
- navegación;
- cada tab accesible;
- cada pantalla relevante;
- detalles;
- formularios;
- modales;
- estados;
- errores;
- accesos denegados.

Nunca capturar secretos.

---

# 22. EVIDENCIA

Cada bug debe registrar:

```text
ID:
Título:
Severidad:
Rol:
Módulo:
Pantalla:
URL:
Precondiciones:
Pasos:
Resultado esperado:
Resultado actual:
Impacto:
Causa probable:
Evidencia:
Estado:
Fix:
Regresión:
```

---

# 23. SEVERIDAD

## CRITICAL

- pérdida de datos;
- acceso no autorizado grave;
- escalación de privilegios;
- corrupción de datos;
- vulnerabilidad grave;
- operación comercial crítica rota.

## HIGH

- funcionalidad importante rota;
- fuga de información;
- bypass de permisos;
- error comercial relevante;
- flujo principal bloqueado.

## MEDIUM

- funcionalidad parcialmente rota;
- error importante pero con workaround;
- inconsistencia relevante.

## LOW

- problema menor;
- UI;
- texto;
- detalle no crítico.

## INFO

- mejora;
- deuda técnica;
- observación;
- documentación faltante.

---

# 24. CORRECCIÓN DE BUGS

Cuando se encuentre un bug real:

1. reproducir;
2. aislar;
3. determinar causa;
4. corregir;
5. agregar/regenerar test cuando corresponda;
6. ejecutar regresión;
7. documentar;
8. continuar.

No aplicar fixes cosméticos a problemas de autorización.

No solucionar seguridad solamente ocultando UI.

---

# 25. TESTS

Ejecutar los checks disponibles.

Como mínimo, cuando existan:

```text
python manage.py check
python manage.py makemigrations --check
pytest
ruff check .
```

Además:

- tests de integración;
- tests de permisos;
- tests de scopes;
- tests de concurrencia;
- Playwright;
- PostgreSQL real;
- Redis/Celery cuando corresponda.

No marcar como PASS un test que no pudo ejecutarse.

Usar:

```text
PASS
FAIL
BLOCKED
NOT VERIFIED
```

---

# 26. POSTGRESQL REAL

Los tests de concurrencia que dependan de PostgreSQL deben ejecutarse realmente contra PostgreSQL.

No considerar suficiente SQLite cuando la funcionalidad depende de:

- locking;
- constraints;
- transacciones;
- concurrencia;
- aislamiento;
- PostgreSQL-specific behavior.

Si Docker/PostgreSQL no está disponible:

```text
BLOCKED — PostgreSQL real no disponible
```

No fingir PASS.

---

# 27. E2E

Ejecutar E2E real con navegador cuando sea posible.

Comprobar:

- login;
- navegación;
- CRUD;
- permisos;
- formularios;
- modales;
- filtros;
- responsive;
- theme;
- errores;
- flujos comerciales;
- roles.

No depender únicamente de unit tests.

---

# 28. PERFORMANCE

Buscar:

- N+1;
- queries innecesarias;
- `select_related`;
- `prefetch_related`;
- consultas duplicadas;
- cargas innecesarias;
- assets globales innecesarios;
- JS global innecesario;
- CSS global innecesario;
- model-viewer innecesario;
- imágenes excesivas.

No hacer optimizaciones especulativas sin evidencia.

---

# 29. FRONTEND ARCHITECTURE

Evitar:

- god CSS;
- JS monolítico;
- templates gigantes;
- duplicación;
- estilos inline innecesarios;
- scripts inline innecesarios;
- `!important` innecesario;
- tokens duplicados;
- componentes ambiguos.

Preferir arquitectura modular:

```text
CSS
├── core
├── components
├── layouts
├── pages
├── responsive
└── accessibility
```

y estructura equivalente para JS cuando corresponda.

No fragmentar artificialmente.

---

# 30. THEME

Mantener una implementación global coherente.

Usar tokens/custom properties cuando corresponda.

La paleta debe poder cambiarse sin reescribir toda la aplicación.

Light/Dark deben ser consistentes.

Evitar:

- colores hardcodeados repetidos;
- sombras de colores;
- glow;
- estética neon;
- estética cyberpunk;
- RGB gamer.

El producto debe mantener estética:

- corporativa;
- automotriz;
- profesional;
- moderna;
- limpia.

---

# 31. DATOS DE QA

Usar datos QA reales para probar flujos.

No:

- destruir datos sin autorización;
- borrar migraciones;
- borrar volúmenes;
- resetear producción;
- ejecutar comandos destructivos.

Si una prueba requiere datos especiales:

- crear fixtures/datos QA;
- documentarlos;
- limpiarlos únicamente si es seguro y necesario.

---

# 32. DOCUMENTACIÓN DE CONTRADICCIONES

Cuando la documentación diga una cosa y el código haga otra:

Registrar:

```text
DOCUMENTACIÓN:
...

IMPLEMENTACIÓN REAL:
...

RESULTADO:
CONTRADICCIÓN

ACCIÓN:
corregido / documentado / pendiente
```

No ocultar inconsistencias.

---

# 33. D0 — DESCUBRIMIENTO

Objetivo:

Crear mapa completo del sistema.

Inventariar:

- apps;
- módulos;
- modelos;
- migraciones;
- views;
- URLs;
- APIs;
- templates;
- forms;
- services;
- commands;
- Celery tasks;
- permissions;
- roles;
- scopes;
- branches;
- feature flags;
- uploads;
- exports;
- dashboards;
- integraciones;
- configuraciones.

Localizar documentación existente.

Crear versión inicial de:

```text
docs/VINOVA_PRO_MASTER_DOCUMENTATION.md
```

Identificar:

- roles reales;
- cuentas QA;
- ambientes;
- servicios;
- dependencias.

No comenzar corrigiendo problemas aleatoriamente.

Primero obtener mapa del sistema.

---

# 34. D1 — ARQUITECTURA Y DOCUMENTACIÓN

Comparar:

```text
docs
vs
código
vs
configuración
vs
comportamiento
```

Documentar:

- arquitectura real;
- stack real;
- estructura;
- deployment;
- DB;
- servicios;
- dependencias;
- contradicciones.

Marcar lo no verificable como:

```text
NO VERIFICADO
```

---

# 35. D2 — ROLES Y PERMISOS

Construir matriz completa:

```text
ROL
MÓDULO
TAB
URL
VIEW
SERVICE
API
ACCIÓN
PERMISO
SCOPE
RESULTADO
```

Comprobar:

- permitido;
- denegado;
- branch;
- ownership;
- administración;
- exports;
- descargas;
- mutaciones.

---

# 36. D3 — AUDITORÍA POR ROL

Para cada rol real:

```text
LOGIN
↓
DASHBOARD
↓
NAVEGACIÓN
↓
TABS
↓
LISTADOS
↓
DETALLES
↓
FORMULARIOS
↓
MODALES
↓
ACCIONES
↓
EXPORTS
↓
UPLOADS
↓
CAMBIOS DE ESTADO
↓
ERRORES
↓
DENEGACIONES
```

Capturar evidencia.

No saltar pantallas solamente porque parecen similares.

---

# 37. D4 — FLOWS COMPLETOS

Probar los flujos comerciales y administrativos existentes.

Para cada uno:

```text
HAPPY PATH
INVALID DATA
INCOMPLETE DATA
DUPLICATE
NONEXISTENT
INVALID STATE
NO PERMISSION
REPEATED OPERATION
CANCELLATION
SERVER ERROR
CONCURRENCY
```

Documentar resultados.

---

# 38. D5 — SEGURIDAD Y AUTHORIZATION

Auditar:

- auth;
- authz;
- roles;
- scopes;
- branch isolation;
- ownership;
- IDOR;
- CSRF;
- XSS;
- SQLi;
- uploads;
- sessions;
- cookies;
- CSP;
- headers;
- rate limits;
- information exposure.

Usar pruebas defensivas.

No ataques destructivos.

---

# 39. D6 — AUDITORÍA VISUAL Y EVIDENCIA

Ejecutar Playwright.

Viewports mínimos:

```text
1440x900
768x1024
390x844
```

Themes:

```text
Light
Dark
```

cuando correspondan.

Capturar evidencia por rol.

Comprobar:

- navegación;
- overflow;
- responsive;
- formularios;
- tablas;
- modales;
- filtros;
- estados;
- errores;
- permisos.

---

# 40. D7 — BUG HUNT Y FIXES

Consolidar todos los problemas encontrados.

Clasificar:

```text
CRITICAL
HIGH
MEDIUM
LOW
INFO
```

Corregir prioritariamente:

```text
CRITICAL
HIGH
```

Después:

```text
MEDIUM
LOW
```

si están dentro del alcance.

Cada fix requiere regresión.

---

# 41. D8 — REGRESIÓN COMPLETA

Al finalizar los fixes ejecutar:

```text
Django check
Migration check
Ruff
Unit tests
Integration tests
Permission tests
Scope tests
Security tests
Concurrency tests
E2E
Playwright
Responsive
Light
Dark
```

Cuando corresponda:

```text
PostgreSQL real
Redis
Celery
Docker
Staging
```

Registrar exactamente qué se ejecutó.

---

# 42. D9 — MASTER DOCUMENTATION FINAL

Actualizar:

```text
docs/VINOVA_PRO_MASTER_DOCUMENTATION.md
```

Debe contener:

- arquitectura final;
- módulos;
- roles;
- permisos;
- scopes;
- branches;
- DB;
- APIs;
- servicios;
- tareas;
- configuración;
- seguridad;
- uploads;
- exports;
- notificaciones;
- testing;
- deployment;
- problemas;
- fixes;
- deuda;
- limitaciones;
- pendientes;
- matriz de roles;
- cobertura de auditoría.

Cada punto debe indicar cuando sea relevante:

```text
VERIFICADO
NO VERIFICADO
PENDIENTE
```

---

# 43. D10 — CIERRE

La iniciativa solamente puede considerarse terminada cuando:

- todos los roles reales fueron auditados;
- todas las pantallas accesibles fueron revisadas;
- los flujos principales fueron probados;
- permisos fueron probados;
- scopes fueron probados;
- seguridad fue auditada;
- errores críticos/high fueron corregidos o documentados;
- regresión fue ejecutada;
- E2E fue ejecutado;
- responsive fue validado;
- Light/Dark fue validado;
- evidencia fue organizada;
- master documentation está actualizada;
- pendientes están claramente identificados.

Si algo no pudo verificarse:

```text
NO VERIFICADO
```

No marcarlo como PASS.

---

# 44. TECHNICAL UI PASS VS VISUAL APPROVAL

IMPORTANTE:

Los tests, screenshots y E2E pueden demostrar:

```text
TECHNICAL UI PASS
```

Pero eso NO equivale automáticamente a:

```text
VISUAL APPROVED
```

La aprobación visual final corresponde al usuario.

No afirmar:

```text
VISUAL APPROVED
```

sin aprobación humana explícita.

---

# 45. REGLAS PARA OTROS AGENTES

Si otro agente ya modificó el proyecto:

No realizar una auditoría completa de sus cambios automáticamente.

Aplicar validación mínima dirigida:

```text
git diff
tests relacionados
checks relacionados
```

Si pasa:

```text
continuar
```

Profundizar solamente si existe:

- fallo;
- riesgo;
- contradicción;
- regresión;
- evidencia nueva.

No revertir automáticamente trabajo anterior.

---

# 46. CONTEXTO Y OUTPUT

No desperdiciar tokens describiendo planes extensos.

Al iniciar una unidad:

- leer AGENTS;
- revisar estado;
- actuar.

No narrar:

- comandos triviales;
- progreso parcial;
- resultados intermedios innecesarios.

Acumular resultados.

El reporte final debe ser claro y compacto.

Si existe un bloqueo real:

```text
BLOCKED: <motivo>
```

máximo una línea inicialmente.

Después documentar lo necesario.

---

# 47. REGLA ANTI-LOOP

No repetir indefinidamente:

```text
auditar → reportar → auditar → reportar
```

Una vez identificado un problema:

```text
reproducir
→
corregir
→
test
→
regresión
→
documentar
→
continuar
```

---

# 48. REGLA ANTI-REFACTOR INNECESARIO

No convertir una auditoría en una reescritura completa.

No cambiar arquitectura porque:

- “podría ser mejor”;
- “es más moderno”;
- “otra estructura sería más limpia”.

Cambiar solamente cuando exista:

- bug;
- riesgo;
- deuda que impida mantenimiento;
- problema de seguridad;
- problema de rendimiento demostrado;
- contradicción funcional;
- necesidad real de la auditoría.

---

# 49. REGLA DE PROTECCIÓN DEL PRODUCTO

Nunca corregir un problema de una manera que rompa:

- autenticación;
- autorización;
- CSRF;
- permisos;
- scopes;
- branches;
- APIs;
- formularios;
- workflows;
- feature flags;
- Celery;
- uploads;
- integridad;
- concurrencia.

Después de cada cambio importante:

```text
TEST
→
REGRESSION
```

---

# 50. FINAL REPORT

Al terminar toda la iniciativa, el reporte final debe responder:

## Cobertura

- ¿Qué roles fueron auditados?
- ¿Qué pantallas fueron revisadas?
- ¿Qué módulos fueron revisados?
- ¿Qué flujos fueron probados?
- ¿Qué permisos fueron comprobados?
- ¿Qué scopes fueron comprobados?
- ¿Qué seguridad fue revisada?
- ¿Qué navegadores/viewports fueron utilizados?

## Problemas

- ¿Qué errores fueron encontrados?
- ¿Qué severidad tenían?
- ¿Cuáles fueron corregidos?
- ¿Cuáles permanecen?
- ¿Por qué permanecen?

## Validación

- tests;
- E2E;
- PostgreSQL;
- concurrencia;
- security;
- responsive;
- Light/Dark.

## Documentación

Confirmar:

```text
docs/VINOVA_PRO_MASTER_DOCUMENTATION.md
```

## Pendientes

Separar:

```text
CRITICAL
HIGH
MEDIUM
LOW
INFO
NO VERIFICADO
```

## Estado final

Usar únicamente una de estas categorías:

```text
AUDIT COMPLETE
AUDIT COMPLETE WITH PENDING ITEMS
AUDIT BLOCKED
```

Nunca ocultar pendientes.

---

# 51. REGLA FINAL

La prioridad durante toda esta iniciativa es:

```text
SEGURIDAD
>
INTEGRIDAD DE DATOS
>
AUTORIZACIÓN
>
FUNCIONALIDAD
>
REGRESIÓN
>
DOCUMENTACIÓN
>
RENDIMIENTO
>
UI/UX
>
OPTIMIZACIÓN
```

Trabajar de forma autónoma.

Preservar el trabajo existente.

No destruir datos.

No tocar `nd.txt`.

No exponer secretos.

No hacer push sin autorización.

No inventar funcionalidades.

No inventar resultados de pruebas.

No marcar como verificado aquello que no fue realmente comprobado.

Continuar automáticamente hasta completar la iniciativa o encontrar un bloqueo real.
```
