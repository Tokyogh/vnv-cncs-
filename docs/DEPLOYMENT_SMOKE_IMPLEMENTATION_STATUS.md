# Estado de implementación — Deployment Smoke Bot

## Base auditada

- Producto: Vinova Pro
- Versión conservada: `1.0.0`
- La versión no fue aumentada.
- El reporte release aprobado incluido en el material de origen corresponde al código funcional `0.23.2.8`, previo al cambio exclusivamente nominal a `1.0.0`, según `docs/VALIDATION_V1_0_0.md`.

## Implementado

- Runner externo independiente de `qa-full`, `qa-release` y `tests/e2e`.
- Modos `production`, `staging` y `demo`.
- Lista cerrada de escenarios y rechazo de listas con comas.
- Validaciones DNS, TLS, redirección HTTPS, página pública, assets, autenticación, healthchecks, navegación privada, seguridad, roles y responsive/accesibilidad.
- Flujos staging para clientes, vehículos, inventario, CRM, ventas, factura y documentos.
- Datos identificados con `SMOKE-<run_id>`.
- Rechazo de stock negativo, extensión de archivo inválida y factura duplicada para la misma operación.
- Limpieza segura en orden inverso: archivado, anulación, cancelación y estado perdido; no borrado físico de auditoría.
- Confirmaciones estrictas para demo y retención de datos.
- Reportes JSON, HTML, JUnit y ZIP incluso ante argumentos, credenciales o dependencias incompletas.
- Wrappers CMD, PowerShell y Bash.
- Variables de entorno de ejemplo y guía CI/CD.

## Validaciones locales realmente ejecutadas

- Compilación de los módulos Python con `compileall`: aprobada.
- Pruebas unitarias del contrato del runner: `6 passed`.
- Sintaxis del wrapper Bash con `bash -n`: aprobada.
- Ejecución dirigida `tls` contra `http://localhost` con permiso local: código `0` y cuatro artefactos generados.
- Credenciales ausentes en escenario `auth`: código `4` y `summary.json` generado.
- Lista de escenarios con comas: código `2` y `summary.json` generado.
- Navegador Playwright ausente: código `3` y todos los reportes generados.
- Búsqueda estática de `verify=False`, `ignore_https_errors=True`, `ignore-certificate-errors` y ejecución arbitraria por shell: sin coincidencias en el bot.

## Pendiente del entorno correspondiente

- `qa-full` y `qa-release` completos del proyecto modificado.
- Django checks y suite general, porque este entorno no tiene instaladas las dependencias Django del proyecto.
- Docker Compose, porque Docker no está disponible aquí.
- Navegación Playwright real, porque los binarios Chromium/Firefox/WebKit no están instalados aquí.
- Dos ejecuciones consecutivas contra staging real con credenciales técnicas, escritura y limpieza.
- Dos ejecuciones consecutivas contra producción real en modo no destructivo.
- Demostración empresarial real y video opcional.
- Validación de wrappers PowerShell 5.1/CMD en Windows.

No corresponde declarar `v1.0.1` ni `deployment_ready=true` para una instalación externa hasta completar esas pruebas.

> Validé con las herramientas disponibles y las pruebas realmente ejecutadas se indican de forma explícita. Cualquier comprobación no ejecutada queda marcada como pendiente para el entorno correspondiente.
