# Evidencia de pruebas

## Ejecutadas y aprobadas

- `python -m compileall -q apps config`
- `python manage.py check --settings=config.settings.caas_test`: 0 problemas.
- `python manage.py makemigrations --check --dry-run --settings=config.settings.caas_test`: sin cambios.
- 30 pruebas focalizadas de ventas, CRM y roles: aprobadas.
- 216 pruebas de la suite principal de aplicaciones: aprobadas.

## No ejecutadas en el entorno de análisis

- Playwright E2E: el entorno conservado en Git contiene binarios Windows incompatibles con el host Linux de análisis.
- TLS/deployment smoke: requiere certificados/servicios del staging real y binarios criptográficos de plataforma.
- Docker Compose: Docker Desktop no estaba disponible en el entorno de análisis.
- Ruff nativo: el repositorio de paquetes respondió 503 y el ejecutable conservado era Windows. Se sustituyó por compilación, AST, `git diff --check`, Django checks y la suite de pruebas disponible.

## Validación pendiente en la máquina del usuario

El instalador ejecuta una comprobación consolidada con Python local o Docker. Si no encuentra ninguno, instala los archivos pero deja claramente pendiente la migración.
