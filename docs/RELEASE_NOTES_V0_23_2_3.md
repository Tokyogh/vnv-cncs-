# Release notes — Vinova Pro v0.23.2.3

## Corregido

- Permiso denegado al inicializar `.ruff_cache` dentro de `/app`.
- Advertencias de Pytest al intentar crear `.pytest_cache` dentro de `/app`.
- Permiso denegado al escribir `run/qa/openapi.yaml`.
- Permiso denegado al crear `run/qa/e2e-full`.
- Exclusión accidental de `.env.production.example` en la imagen QA.
- Fallos derivados en `check_release_readiness`, pruebas smoke y Pytest completo.
- Riesgo equivalente en el runner empresarial del panel/Celery.

## Conservado

- QA CLI aislado.
- PostgreSQL y Redis temporales.
- Usuario no root.
- Código no montado con escritura.
- Reportes JSON y HTML privados.
- Matriz E2E por módulo.
- Sin cambios funcionales empresariales ni migraciones.
