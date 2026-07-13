# Evidencia de validación — Vinova Pro v0.23.2.1

- Dockerfile QA inspeccionado: Python 3.12 se instala en la etapa runtime y se usa mediante `/opt/venv`.
- Se añadió una comprobación de importación durante el build.
- PowerShell conserva el diagnóstico original de Docker.
- Launcher CMD valida perfiles y aplica Bypass solo al proceso PowerShell hijo.
- Ruff: aprobado, 0 incidencias.
- Pytest: 187 aprobadas y 10 E2E reservadas para el runner Docker.
- Django check: aprobado.
- Migraciones pendientes: ninguna.
- OpenAPI: generado y validado.
- Empaquetado limpio y checksum: verificados.

Docker Engine no está disponible en este entorno; el build real de la imagen debe confirmarse en Docker Desktop/WSL.
