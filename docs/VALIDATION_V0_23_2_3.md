# Evidencia de validación — Vinova Pro v0.23.2.3

## Hallazgo recibido desde Docker Desktop

El perfil `full` de v0.23.2.2 inició correctamente la imagen, PostgreSQL y Redis, pero reportó seis controles fallidos. El análisis del JSON mostró tres causas raíz:

1. cachés de Ruff/Pytest apuntando a `/app` sin permiso de escritura;
2. OpenAPI y evidencia E2E apuntando a `/app/run/qa` sin permiso de escritura;
3. `.env.production.example` excluido por `.dockerignore`.

## Validaciones ejecutadas en el entorno de desarrollo

- Ruff completo.
- Pytest completo.
- Django check.
- `makemigrations --check --dry-run`.
- preparación estática de release.
- OpenAPI v1.
- comprobación de dependencias.
- sintaxis Python y YAML.
- auditoría del ZIP limpio.

## Limitación

La ejecución real de Docker Desktop y los navegadores Playwright debe repetirse en Windows/WSL. La corrección incluye pruebas de regresión específicas para las rutas escribibles y el contexto Docker.

## Resultado de esta entrega

- Ruff: sin incidencias.
- Pytest: 197 aprobadas y 10 E2E reservadas para Playwright/Docker.
- Django check: sin incidencias.
- Migraciones: sin cambios pendientes.
- Preparación estática: 9 verificaciones aprobadas.
- Rutas críticas: 34.
- Referencias URL de plantillas: 430.
- OpenAPI v1: válido.
- Dependencias: consistentes.
- Perfil `quick` integrado: 5/5 controles aprobados, sin advertencias.

La descarga local de navegadores no pudo ejecutarse por resolución DNS en este entorno. La imagen oficial Playwright que usa Docker Desktop ya contiene Chromium, Firefox y WebKit; su ejecución final permanece pendiente en el equipo del usuario.
