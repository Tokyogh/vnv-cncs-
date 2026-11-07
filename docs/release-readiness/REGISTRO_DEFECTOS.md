# Registro de defectos y riesgos

| ID | Tipo | Descripción | Gravedad | Estado | Evidencia / acción |
|---|---|---|---|---|---|
| D-001 | Dependencia | Host cryptography 46.0.7; `requirements/base.txt` exige `>=50.0.2,<51` y `production.lock` fija 50.0.2; QA usa 50.0.2 | Alta | PARCIAL | R0.1: candidato reproducible con lock; host global no es referencia |
| D-002 | Dependencia | QA usa Django 5.2.19; `production.lock` fija 5.2.18 | Media | ABIERTO | Construir candidato con lock y registrar paridad |
| D-003 | Proceso | `AGENTS.md` actualizado sin commit | Baja | CORREGIDO | Incorporado en `e93c293d` |
| D-004 | Propietario | `.gitignore` modificado y `docs/ui/reference-v2.png` eliminado localmente | Informativa | PRESERVADO | No incluir en commits |
| D-005 | Evidencia | XSD oficial SRI validado desde ruta privada; el archivo no está en Git y el test se omite sin variable | Media | PARCIAL | R2.1: paquete privado y gate externo; nunca publicar el XSD |
| D-006 | Proveedor | SMTP/WhatsApp/SRI/CDR/ClamAV sin proveedores productivos | Alta | BLOCKED EXTERNAL | Clasificar por integración |
| D-007 | Seguridad | Strix no ejecutado; sin revisión ofensiva independiente | Alta | BLOCKED EXTERNAL | Autorización, LLM y aislamiento |
| D-008 | Entorno | Sin staging público/TLS ni datos de capacidad acordados | Alta | BLOCKED EXTERNAL | R1/R3 |
| D-009 | Humano | Beta y aceptación empresarial no ejecutadas | Alta | BLOCKED EXTERNAL | R4 |
| D-010 | Histórico | Credenciales que aparecieron en archivos históricos requieren rotación | Alta | ABIERTO | Inventario de rotación sin exponer valores |
| D-011 | Reproducibilidad | La imagen QA no incluía `pypdf`, requerido por regresiones F22 | Alta | CORREGIDO QA LOCAL | `requirements/local.txt`; imagen reconstruida con pypdf 6.21.4 |
| D-012 | Pruebas | Test de Playwright sensible a `VINOVA_QA_PLAYWRIGHT_BROWSERS_PATH` del contenedor | Media | CORREGIDO QA LOCAL | Test aislado; 7 focalizadas y regresión completa aprobadas |
| D-013 | QA | Timeout Chromium 2400 s menor que la duración real 3795 s | Alta | CORREGIDO PENDIENTE RELEASE | `runner.py`: Chromium 7200 s; cross-browser 14400 s |
| D-014 | Reproducibilidad | La imagen QA resuelve rangos más recientes que `production.lock` (Django, Celery y otras) | Media | ABIERTO | R0.1: construir candidato con lock y comparar inventario |
| D-015 | Reproducibilidad | `docker-compose.prod.yml` construía con `production.txt` y no con el lock con hashes | Alta | CORREGIDO QA LOCAL | Compose, release check y regresión estática actualizados |
| D-016 | Pruebas | Firefox pierde la emulación de color al navegar a un origen con COOP y `wait_for_function` queda bloqueado por CSP | Media | CORREGIDO QA LOCAL | `wait_for_expression` por sondeo y emulación tras la carga; 2 focalizadas aprobadas |
| D-017 | Pruebas | La comprobación de imágenes podía adelantarse a la carga de imágenes `loading="lazy"` | Media | CORREGIDO QA LOCAL | Scroll por imagen, espera de carga y diagnóstico de `src`; matriz Firefox aprobada |

## Regla

No cerrar un defecto sin evidencia reproducible. No rebajar un requisito para
ocultar incompatibilidades. Los riesgos residuales requieren aceptación de un
responsable autorizado, no del agente.
