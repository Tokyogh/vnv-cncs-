# Vinova Pro v0.23.2.2 — Hotfix de aislamiento del QA CLI

## Problemas corregidos

1. El comando de consola iniciaba `run_quality_checks`, que intentaba registrar el historial antes de crear la base PostgreSQL aislada. Con `config.settings.test`, el primer acceso caía a `test.sqlite3` y fallaba dentro del contenedor de solo lectura con `unable to open database file`.
2. Los scripts combinaban `docker-compose.yml` con el overlay QA. Docker mostraba también servicios empresariales activos dentro del mismo proyecto Compose, dificultando el diagnóstico y aumentando el acoplamiento.
3. Windows PowerShell 5.1 podía mostrar textos UTF-8 como `validaciÃ³n`.

## Solución

- El QA de consola ejecuta directamente `scripts/vinova_qa.py` y crea PostgreSQL aislado antes de lanzar Django, Pytest y Playwright.
- Se añade `docker-compose.qa-cli.yml`, independiente del stack empresarial y sin `env_file`.
- El proyecto Compose de consola usa un nombre separado (`vinova-qa-cli`).
- PostgreSQL y Redis QA usan red interna y no publican puertos.
- El código no se monta con escritura; solo se expone el directorio privado de reportes.
- PowerShell y CMD fuerzan UTF-8 para la ejecución actual.
- Al terminar se eliminan únicamente contenedores y red del proyecto QA CLI, sin tocar datos empresariales.

## Comandos

Windows:

```bat
scripts\vinova-qa.cmd full
```

Linux o WSL:

```bash
./scripts/vinova-qa.sh full
```

El panel empresarial continúa usando `docker-compose.qa.yml` y la cola Celery `qa` para conservar historial y evidencia dentro de Vinova Pro.
