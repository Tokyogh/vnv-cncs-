# Reconstrucción limpia QA/E2E de Vinova Pro v0.23.2.8

Esta revisión conserva la versión `0.23.2.8` y modifica únicamente la capa QA/E2E y sus runners.

## Causas corregidas

El último perfil `full` falló por dos problemas de infraestructura:

1. Pytest recorría `staticfiles` y encontró un `conftest.py` inaccesible dentro de un montaje de solo lectura.
2. El escenario de documentos intentaba guardar en `/app/private`, también de solo lectura.

La corrección limita el descubrimiento de Pytest a `apps/` y `tests/`, y dirige `STATIC_ROOT`, `MEDIA_ROOT`, `PRIVATE_STORAGE_ROOT` y SQLite de pruebas a `VINOVA_QA_RUNTIME_ROOT`, normalmente `/tmp/vinova-qa-runtime`.

## Nueva estructura

Los diez recorridos están separados en `tests/e2e/test_01_*.py` hasta `test_10_*.py`. Los elementos compartidos están en `tests/e2e/helpers/`.

El comando principal es:

```bat
scripts\qa-e2e.cmd documents
scripts\qa-e2e.cmd inventory accessibility
scripts\qa-e2e.cmd all
```

Nombres permitidos: `public`, `auth`, `vehicles`, `customers`, `inventory`, `sales`, `documents`, `security`, `roles`, `accessibility` y `all`.

Las listas con comas dejan de ser la interfaz principal. Los alias antiguos `test_01` a `test_10` se reconocen temporalmente dentro del runner, pero los wrappers `vinova-e2e.*` se eliminan.

## Evidencia y fallos tempranos

Cada ejecución dirigida guarda `summary.json` en `private/qa_reports/e2e-targeted-<fecha>/`, incluso si falla la validación de argumentos, Docker, Compose, la construcción de imagen o el inicio de PostgreSQL/Redis.

## Validación pendiente

Este paquete no declara todavía que Docker Desktop, Chromium, Firefox, WebKit, `full` o `release` pasaron en el equipo del usuario. Es un reemplazo de trabajo para ejecutar la validación reproducible indicada en `APLICAR_REEMPLAZO_QA.txt`.
