# Vinova Pro v0.23.2.1 — Hotfix del runtime QA

## Problema corregido

La imagen oficial `mcr.microsoft.com/playwright:v1.60.0-noble` incluye los navegadores, pero no garantiza el comando `python`. El Dockerfile anterior intentaba instalar las ruedas Python con `python -m pip` y fallaba con código 127.

## Solución

- instala Python 3.12 del sistema Ubuntu Noble mediante `python3` y `python3-venv`;
- crea `/opt/venv`;
- coloca ese entorno virtual al inicio de `PATH`;
- instala las ruedas dentro del entorno virtual;
- ejecuta una comprobación de importación de Django, Playwright y psycopg durante el build;
- añade `scripts/vinova-qa.cmd` para Windows, que aplica `ExecutionPolicy Bypass` solo al proceso invocado.

No se modifican modelos, migraciones, datos ni módulos empresariales.
