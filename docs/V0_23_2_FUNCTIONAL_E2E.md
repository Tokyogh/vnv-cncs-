# Vinova Pro v0.23.2 — QA funcional E2E

## Objetivo

Automatizar recorridos reales por módulo para que el equipo humano se concentre en la aceptación visual y empresarial, no en repetir altas, navegación y comprobaciones de permisos.

## Arquitectura

- Playwright ejecutado dentro de una imagen oficial fijada por versión.
- `StaticLiveServerTestCase` sirve la aplicación y archivos estáticos con una base de pruebas.
- Chromium se usa en `full`.
- Chromium, Firefox y WebKit son obligatorios en `release`.
- Cada caso registra captura final y traza; `release` habilita video.
- JUnit XML se transforma en una matriz por módulo.
- La matriz y el ZIP de evidencia se incorporan al historial del QA Bot.

## Escenarios

La suite contiene diez escenarios explícitos que cubren la web pública, autenticación, vehículos, clientes, inventario, CRM/ventas/facturación, documentos/reportes/importaciones, control y cumplimiento, permisos, responsive y accesibilidad básica.

## Criterio de release

`release_ready=True` exige simultáneamente:

- cero fallos técnicos;
- PostgreSQL temporal aislado;
- Chromium, Firefox y WebKit ejecutados;
- cero fallos E2E;
- cero advertencias.

## Seguridad

La interfaz y API solo seleccionan perfiles cerrados. No aceptan shell, argumentos libres ni rutas. La red QA es interna, no publica puertos y el runner no lee el `.env` empresarial.
