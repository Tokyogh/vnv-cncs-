# Vinova Pro v0.23.2.4 — Hotfix del almacén de navegadores Playwright

## Problema corregido

El perfil `full` aprobaba los controles técnicos, pero los recorridos E2E fallaban antes de abrir Chromium. La imagen oficial de Playwright incluía los navegadores en `/ms-playwright`; sin embargo, el entorno saneado del QA Bot eliminaba `PLAYWRIGHT_BROWSERS_PATH` y Playwright intentaba resolverlos dentro de la caché temporal vacía.

## Corrección

- El runner conserva únicamente un almacén de navegadores absoluto, existente y confiable.
- Docker Compose declara `VINOVA_QA_PLAYWRIGHT_BROWSERS_PATH=/ms-playwright`.
- El Dockerfile verifica durante el build los ejecutables de Chromium, Firefox y WebKit.
- El runner E2E realiza un preflight antes de Pytest.
- Cada navegador se ejecuta con la ruta resuelta explícitamente.
- Un fallo de infraestructura se reporta una sola vez, en lugar de repetir el mismo error para los diez flujos.

## Seguridad

No se permite una ruta relativa proporcionada por el proyecto o el usuario. El código fuente continúa siendo de solo lectura y los artefactos permanecen en el runtime temporal escribible.
