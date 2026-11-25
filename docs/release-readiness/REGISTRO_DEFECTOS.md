# Registro de defectos y riesgos

> **Propósito.** Mantiene defectos, riesgos y evidencia de cierre para
> desarrollo, QA, Seguridad y release. No se elimina historial ni se rebaja una
> gravedad para aprobar gates. **Estado:** vigente durante RCT.

| ID | Tipo | Descripción | Gravedad | Estado | Evidencia / acción |
|---|---|---|---|---|---|
| D-001 | Dependencia | Host cryptography 46.0.7; `requirements/base.txt` exige `>=50.0.2,<51` y `production.lock` fija 50.0.2 | Alta | CORREGIDO | Candidato construido desde el lock: cryptography 50.0.2; el host global no es la referencia |
| D-002 | Dependencia | QA usa Django 5.2.19; `production.lock` fija 5.2.18 | Media | CORREGIDO | Candidato reconstruido: Django 5.2.18 verificado en `vinova-pro:2.0.0` |
| D-003 | Proceso | `AGENTS.md` actualizado sin commit | Baja | CORREGIDO | Incorporado en `e93c293d` |
| D-004 | Propietario | `.gitignore` y `AGENTS.md` modificados y `docs/ui/reference-v2.png` eliminado localmente | Informativa | PRESERVADO | No incluir en commits RCT |
| D-005 | Evidencia | XSD oficial SRI validado desde ruta privada; el archivo no está en Git y el test se omite sin variable | Media | PARCIAL | R2.1: paquete privado y gate externo; nunca publicar el XSD |
| D-006 | Proveedor | SMTP/WhatsApp/SRI/CDR/ClamAV sin proveedores productivos | Alta | BLOCKED EXTERNAL | Clasificar por integración |
| D-007 | Seguridad | Strix no ejecutado; sin revisión ofensiva independiente | Alta | BLOCKED EXTERNAL | Autorización, LLM y aislamiento |
| D-008 | Entorno | Sin staging público/TLS ni datos de capacidad acordados | Alta | BLOCKED EXTERNAL | R1/R3 |
| D-009 | Humano | Beta y aceptación empresarial no ejecutadas | Alta | BLOCKED EXTERNAL | R4 |
| D-010 | Histórico | Credenciales que aparecieron en archivos históricos requieren rotación o evidencia legítima de revocación | Alta | BLOCKED EXTERNAL | Gitleaks 8.30.1: 0 filtraciones actuales en 371 commits, excluyendo expresamente `nd.txt`; esto no demuestra rotación de secretos reales compartidos fuera de Git. Procedimiento en `docs/ACTUALIZACION.md`; Owner/Operaciones debe aportar inventario redactado y evidencia de revocación/rotación |
| D-011 | Reproducibilidad | La imagen QA no incluía `pypdf`, requerido por regresiones F22 | Alta | CORREGIDO QA LOCAL | `requirements/local.txt`; imagen reconstruida con pypdf 6.21.4 |
| D-012 | Pruebas | Test de Playwright sensible a `VINOVA_QA_PLAYWRIGHT_BROWSERS_PATH` del contenedor | Media | CORREGIDO QA LOCAL | Test aislado; 7 focalizadas y regresión completa aprobadas |
| D-013 | QA | Timeout Chromium 2400 s menor que la duración real 3795 s | Alta | CORREGIDO QA LOCAL | `runner.py`: Chromium 7200 s; cross-browser 14400 s; perfil `release` 17/17 aprobado |
| D-014 | Reproducibilidad | La imagen QA resuelve rangos más recientes que `production.lock` (Django, Celery y otras) | Media | ACEPTADO QA LOCAL | La imagen de liberación se construye desde el lock; QA mantiene rangos dev para regresión |
| D-015 | Reproducibilidad | `docker-compose.prod.yml` construía con `production.txt` y no con el lock con hashes | Alta | CORREGIDO QA LOCAL | Compose, release check y regresión estática actualizados |
| D-016 | Pruebas | Firefox pierde la emulación de color al navegar a un origen con COOP y `wait_for_function` queda bloqueado por CSP | Media | CORREGIDO QA LOCAL | `wait_for_expression` por sondeo y emulación tras la carga; matriz Firefox aprobada |
| D-017 | Pruebas | La comprobación de imágenes podía adelantarse a la carga de imágenes `loading="lazy"` | Media | CORREGIDO QA LOCAL | Scroll por imagen, espera de carga y diagnóstico de `src`; matriz Firefox aprobada |
| D-018 | Reproducibilidad | La imagen local `vinova-pro:2.0.0` estaba obsoleta: Django 5.2.17, cryptography 46.0.7, psycopg 3.3.5; no coincidía con `production.lock` | Alta | CORREGIDO QA LOCAL | Reconstruida desde el lock; Django 5.2.18, cryptography 50.0.2, psycopg 3.3.6, celery 5.6.3, redis 8.1.0; digest `sha256:835da77d…` |
| D-019 | Pruebas/UI | WebKit registraba avisos CSP al capturar pantalla; Firefox agotaba timeout de navegación; filtros densos desbordaban horizontalmente en F21 | Media | CORREGIDO QA LOCAL | Filtro CSP acotado a captura, timeout 60 s y `overflow-x: clip`; 9/9 fallos cross-browser originales revalidados (11 E2E focalizadas, 0 fallos) |
| D-020 | Capacidad | Smoke acotado R6: 600/600 HTTP 200; login p95 2.576,37 ms en primera carga y 322,42 ms en caliente. No hay SLA ni carga representativa acordada | Media | OBSERVADO | Evaluar warm-up y repetir carga formal en staging; el smoke no es aceptación de capacidad (`private/qa_reports/rct10/r34-load-smoke-r6.log`) |
| D-021 | QA/configuración | Los subprocesos del perfil release podían volver a cargar el `.env` empresarial del host y alterar `check --deploy` | Alta | CORREGIDO QA LOCAL | `_safe_environment` fija `VINOVA_QA_IGNORE_PROJECT_ENV=True`; regresión y perfil `release` aprobados |
| D-022 | Pruebas/UI | Firefox podía registrar una imagen WebP válida como truncada al abandonar la página mientras continuaba la carga diferida | Media | CORREGIDO QA LOCAL | F21 completa carga, `decode()` y valida dimensiones antes de navegar; 114/114 E2E |
| D-023 | Pruebas/autenticación | WebKit podía continuar F19 antes de completar la redirección POST del login del portal | Media | CORREGIDO QA LOCAL | Espera explícita de ruta privada y ausencia del formulario de login; F19 6/6 y matriz 114/114 |
| D-024 | Dependencia/runtime | La imagen base aportaba `pip 25.0.1` con avisos PYSEC 2026 aunque el gestor no se necesita en producción | Alta | CORREGIDO QA LOCAL | El build ejecuta `pip check` y elimina `pip`; regresión 11/11, quick 5/5 y runtime sin módulo `pip` |
| D-025 | Imagen base | R5.1/Bookworm presentaba 38 CVE HIGH/CRITICAL únicas; R6/Trixie registra 13 CVE HIGH únicas, 56 ocurrencias HIGH y 0 CRITICAL. Ninguna de las 56 tiene `FixedVersion` para Trixie | Alta | BLOCKED UPSTREAM / OWNER | Base oficial vigente al 2026-11-25 y las 13 CVE contrastadas con Debian; no hay corrección oficial accionable. Mitigaciones en `D-025_DEBIAN_R6.md`; aceptación temporal solo por Owner/Seguridad; revisar como máximo 2026-12-15 |
| D-026 | Pruebas/infraestructura | La corrida release R5.2 tuvo un salto de reloj del host que expiró una sesión Firefox y dos esperas WebKit ambiguas por query/ruta y sincronización OTP | Media | CORREGIDO QA LOCAL | Esperas estabilizadas y corrida release R6 integral aprobada: Chromium, Firefox y WebKit 41/41 cada uno, 123/123 total |
| D-027 | Runtime/Windows | El archivo Git de `docker/entrypoint.sh` podía entrar al contexto de build con CRLF; Linux encontraba el archivo pero no el intérprete del shebang y reiniciaba Celery con código 255 | Alta | CORREGIDO QA LOCAL | Normalización determinista en el Dockerfile, regresión QA 7/7, byte LF verificado, arranque real `ENTRYPOINT_OK` y Worker/Beat `healthy` |
| D-028 | Reproducibilidad/desarrollo | La imagen Compose de desarrollo previa a RCT no incluye `lxml` aunque el host y el lock candidato sí; los comandos Django del contenedor fallan antes de migrar | Media | CORREGIDO CANDIDATO | RCT-06/07 preservaron las migraciones; R6 se reconstruyó desde `production.lock` con lxml 6.1.3, `check` limpio y sin deriva de migraciones |
| D-029 | QA/contrato | La primera corrida release RCT-10 detectó que `can_manage_sri_settings` no figuraba en el catálogo de capacidades y que una expectativa histórica fijaba 15 escenarios E2E pese a existir 17 | Alta | CORREGIDO QA LOCAL | Capacidad enlazada a `sri.manage`, inventario actualizado y regresión de 18 pruebas; suite previa al rebuild: 2.890 passed, 54 skipped |
| D-030 | QA/rendimiento | WebKit con grabación de video elevó el LCP de laboratorio por encima de 4 s aunque la misma ruta sin video cumplía el presupuesto | Media | CORREGIDO QA LOCAL | Rendimiento estricto se mide sin video y conserva LCP ≤4 s; la corrida multibrowser con video conserva evidencia funcional/CSS/recursos y marca explícitamente que no aplica el presupuesto LCP |

## Regla

No cerrar un defecto sin evidencia reproducible. No rebajar un requisito para
ocultar incompatibilidades. Los riesgos residuales requieren aceptación de un
responsable autorizado, no del agente.
