# Evidencia de validación — Vinova Pro v0.23.2.7

## Punto de partida

El perfil `full` de v0.23.2.6 aprobó los ocho controles técnicos y 7 de 10 recorridos E2E. Los tres fallos restantes correspondían al contrato POST de inventario, un selector documental ambiguo y cuatro filtros de clientes sin nombre accesible.

## Ejecutado en el entorno de desarrollo

- Ruff: aprobado.
- Django check: aprobado.
- Django `check --deploy`: aprobado con variables de producción ficticias y seguras.
- `makemigrations --check --dry-run`: sin cambios.
- OpenAPI v1: válido.
- Preparación estática: 9 verificaciones aprobadas.
- Archivos requeridos de release: 55 presentes.
- Pytest por grupos: 220 pruebas aprobadas.
- Dependencias: sin requisitos rotos.
- JavaScript: sintaxis válida.
- Nginx HTTP y HTTPS: plantillas válidas.
- Empaquetado: ZIP limpio, reabierto y verificado.

## Pendiente obligatorio

El perfil Docker `full` debe ejecutarse en Docker Desktop del usuario para validar los 10 recorridos E2E en Chromium con PostgreSQL y Redis aislados. No se declara `release_ready=true` antes de esa evidencia.

“Validé a nivel Django/Pytest y con las herramientas disponibles en este entorno. Las pruebas ejecutadas realmente se indican de forma explícita. Cualquier validación no ejecutada queda marcada como pendiente para Docker Desktop/Windows.”
