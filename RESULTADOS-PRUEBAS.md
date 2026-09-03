# Resultados de validación local

Fecha: 17 de julio de 2026.

Aprobado sobre una copia limpia del ZIP recibido:

- `python -m ruff check apps config scripts tests`: aprobado.
- `python manage.py check --settings=config.settings.test`: aprobado.
- `python manage.py makemigrations --check --dry-run --settings=config.settings.test`: sin cambios.
- `python scripts/check_javascript.py`: aprobado.
- `python scripts/check_nginx_templates.py`: aprobado.
- `python scripts/check_staging_env.py --env-file .env.staging`: aprobado.
- `pytest -q`: **261 aprobadas, 10 omitidas, 0 fallidas**.
- `git diff --check`: sin errores de espacios o finales de línea.

Pendiente exclusivamente en el equipo Windows del proyecto:

- build real de imágenes Docker;
- arranque de volúmenes existentes;
- comprobación de UID/GID entre aplicación y Nginx;
- endpoints HTTPS locales;
- Playwright y smoke contra `https://localhost`.

Estas verificaciones se agrupan en `PROBAR-STAGING.bat`.
