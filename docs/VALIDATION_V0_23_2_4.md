# Evidencia de validación — Vinova Pro v0.23.2.4

Validaciones ejecutadas en el entorno disponible:

- Ruff.
- Django check.
- Django check --deploy.
- makemigrations --check --dry-run.
- Pytest completo.
- OpenAPI v1.
- Verificación estática de rutas, plantillas, Docker, Nginx y archivos de release.
- Pruebas de regresión del almacén Playwright y del preflight E2E.
- Revisión del ZIP limpio y checksum.

La construcción y ejecución final de los navegadores dentro de Docker Desktop/WSL debe confirmarse en el equipo del usuario. El Dockerfile ahora valida los tres ejecutables durante el build y falla anticipadamente si la imagen no los contiene.

Resultados obtenidos:

- 204 pruebas aprobadas y 10 E2E omitidas fuera del runner Playwright.
- Ruff sin incidencias.
- Django check y check --deploy aprobados.
- Sin migraciones pendientes.
- OpenAPI válido.
- 34 rutas críticas y 430 referencias de plantillas verificadas.
