# Evidencia de validación — Vinova Pro v0.23.2.5

## Línea base recibida de v0.23.2.4

El reporte QA aportado para el perfil `full` registró:

- 8 controles aprobados;
- 1 control fallido;
- 204 pruebas Pytest aprobadas;
- 10 E2E fallidos;
- PostgreSQL aislado;
- Chromium operativo.

Los fallos se concentraron en dos causas:

1. nueve escenarios heredaban una expectativa de login hacia `/accounts/profile/`, aunque la sesión terminaba correctamente en `/dashboard/`;
2. el vehículo `Tunland QA` no tenía `published_at`, por lo que el selector público lo excluía.

## Validaciones ejecutadas en este entorno

- Ruff: aprobado.
- Django check: aprobado.
- `makemigrations --check --dry-run`: sin cambios.
- OpenAPI v1: válido.
- Preparación estática: 9 verificaciones aprobadas.
- Archivos de release requeridos: 47 presentes.
- Pruebas esenciales y regresiones de v0.23.2.5: aprobadas.
- Pytest completo: 209 aprobadas y 10 E2E omitidas fuera del runner Playwright.
- Dependencias instaladas: sin incompatibilidades reportadas por `pip check`.

La validación local se ejecutó con Python 3.13 y SQLite de pruebas porque este entorno no dispone de Docker. El objetivo oficial del proyecto sigue siendo Python 3.12 y PostgreSQL 16 dentro del runner QA aislado.

## E2E local

Se intentó ejecutar Chromium contra el `StaticLiveServerTestCase`, pero el navegador administrado del entorno bloqueó las conexiones a `127.0.0.1` con `ERR_BLOCKED_BY_ADMINISTRATOR` antes de alcanzar Django. El navegador propio de Playwright tampoco pudo descargarse porque el entorno no resuelve `cdn.playwright.dev`.

Este resultado no reproduce los fallos funcionales de v0.23.2.4 y no se considera evidencia de aprobación E2E. La comprobación definitiva sigue pendiente en Docker Desktop/Windows:

```bat
scripts\vinova-qa.cmd full
scripts\vinova-qa.cmd release
```

No se declara `release_ready=true` hasta que ambos perfiles produzcan evidencia satisfactoria.

“Validé a nivel Django/Pytest y con las herramientas disponibles en este entorno. Las pruebas ejecutadas realmente se indican de forma explícita. Cualquier validación no ejecutada queda marcada como pendiente para Docker Desktop/Windows.”
