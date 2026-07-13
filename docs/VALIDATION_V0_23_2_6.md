# Evidencia de validación — Vinova Pro v0.23.2.6

## Línea base recibida de v0.23.2.5

El perfil `full` ejecutado el 13 de julio de 2026 registró:

- 8 controles técnicos aprobados;
- 1 control E2E fallido;
- 209 pruebas Pytest aprobadas y 10 E2E omitidas en la pasada técnica;
- 6 recorridos E2E aprobados y 4 fallidos en Chromium;
- PostgreSQL y Redis QA aislados.

Los cuatro fallos fueron: confirmación pública, nombre del botón de inventario, archivo documental E2E no permitido y overflow móvil en clientes.

## Cambios comprobables en esta entrega

- El lead público se comprueba por persistencia, ruta de éxito y elementos accesibles estables.
- El botón real y la expectativa E2E usan «Guardar artículo».
- La carga documental E2E usa un PDF permitido y comprueba el objeto persistido.
- El CSS móvil apila filtros internos y mantiene tablas dentro de un contenedor con scroll propio.
- El mensaje de fallo responsive identifica los elementos que sobresalen.

## Validaciones ejecutadas en este entorno

- Ruff: aprobado.
- Django check: aprobado.
- `makemigrations --check --dry-run`: sin cambios.
- OpenAPI v1: válido.
- Preparación estática: 9 verificaciones aprobadas.
- Archivos de release requeridos: 51 presentes.
- JavaScript: sintaxis válida.
- Plantillas Nginx HTTP y HTTPS: válidas.
- Regresiones específicas v0.23.2.5–v0.23.2.6: 12 aprobadas.
- Pruebas técnicas y de integración: 216 aprobadas al ejecutarlas en dos grupos aislados.
- Dependencias: `pip check` sin incompatibilidades.

La validación local utilizó Python 3.13 y SQLite de pruebas. El objetivo oficial continúa siendo Python 3.12 y PostgreSQL 16 dentro del runner Docker aislado.

## E2E local

El Chromium disponible fue lanzado, pero la política administrativa del entorno bloqueó `127.0.0.1` con `ERR_BLOCKED_BY_ADMINISTRATOR` antes de alcanzar Django. Por ello, los 10 recorridos locales no constituyen fallos funcionales ni evidencia de aprobación. La ejecución definitiva permanece pendiente en Docker Desktop/Windows.

La ejecución Docker/Playwright definitiva debe realizarse con:

```bat
scripts\vinova-qa.cmd full
scripts\vinova-qa.cmd release
```

No se declara `release_ready=true` hasta obtener evidencia satisfactoria de esos perfiles.

“Validé a nivel Django/Pytest y con las herramientas disponibles en este entorno. Las pruebas ejecutadas realmente se indican de forma explícita. Cualquier validación no ejecutada queda marcada como pendiente para Docker Desktop/Windows.”
