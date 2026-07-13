# Release notes — Vinova Pro v0.23.2.2

- Corrige `sqlite3.OperationalError: unable to open database file` en el QA CLI.
- Separa la infraestructura de consola en `docker-compose.qa-cli.yml`.
- Evita cargar `.env` y servicios empresariales en las pruebas de consola.
- Ejecuta el runner standalone antes de cualquier acceso a modelos de historial.
- Conserva el historial empresarial para ejecuciones iniciadas desde panel/API/Celery.
- Corrige la salida UTF-8 en PowerShell y CMD.
- Mantiene Playwright 1.60, Python 3.12, PostgreSQL 16 y Redis 7.
- No añade módulos, migraciones ni cambios de datos.
