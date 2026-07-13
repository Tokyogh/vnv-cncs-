# Evidencia de validación — Vinova Pro v0.23.2.2

Fecha: 12 de julio de 2026.

## Resultado

- Ruff: aprobado, 0 incidencias.
- Django check: aprobado.
- `makemigrations --check --dry-run`: sin cambios.
- Pytest: 191 aprobadas y 10 E2E omitidas fuera del runner Playwright.
- QA standalone `quick`: 5 de 5 controles aprobados y reportes JSON/HTML generados.
- Release readiness: 34 rutas críticas, 430 referencias URL y 35 archivos de entrega verificados.
- OpenAPI v1: generado y validado.
- JavaScript: sintaxis válida.
- Nginx HTTP/HTTPS: plantillas válidas.
- Dependencias Python: consistentes.
- Seeds ejecutados dos veces: 13 roles, 56 permisos, 44 scopes, 9 categorías, 17 artículos y 9 checklists, sin duplicados.
- ZIP temporal: 809 entradas limpias, sin `.env`, Git, SQLite, logs, backups ni contenido privado.
- `git diff --check`: aprobado.

## Correcciones comprobadas

- El QA CLI ya no ejecuta `run_quality_checks` antes de disponer de PostgreSQL aislado.
- El QA CLI no utiliza `config.settings.test` sobre un `test.sqlite3` dentro de `/app`.
- El Compose CLI contiene únicamente `qa_db`, `qa_redis` y `qa_runner`.
- El runner CLI no carga `.env` ni depende de `web`, Celery, Mailpit o la base empresarial.
- CMD y PowerShell configuran UTF-8 y el Bypass queda limitado al proceso invocado.
- El Compose empresarial mantiene el historial mediante panel/API/Celery.

## Límite del entorno

Docker Engine no estaba disponible en este entorno. El usuario ya confirmó que la imagen v0.23.2.1 construye el runtime Python/Playwright; queda pendiente ejecutar `scripts\\vinova-qa.cmd full` con el nuevo Compose CLI en Docker Desktop/WSL para confirmar PostgreSQL 16, Redis 7 y Chromium reales.
