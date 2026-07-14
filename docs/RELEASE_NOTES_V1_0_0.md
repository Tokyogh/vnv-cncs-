# Release notes — Vinova Pro v1.0.0

Fecha de release: 14 de julio de 2026.

## Resumen

Vinova Pro v1.0.0 es la consolidación estable del producto desarrollado hasta v0.23.2.8. No agrega una nueva fase funcional masiva: formaliza el alcance existente después de aprobar la validación completa de release.

## Calidad confirmada

- 17 controles de release aprobados.
- 0 advertencias y 0 controles fallidos.
- 30 E2E aprobados: 10 en Chromium, 10 en Firefox y 10 en WebKit.
- 228 pruebas Pytest aprobadas.
- Migraciones y seeds idempotentes aprobados.
- OpenAPI, Nginx HTTP/HTTPS, JavaScript y paquete limpio aprobados.
- `release_ready=true` en la ejecución final validada.

## Cambios consolidados

- Suite E2E dividida en diez recorridos independientes.
- Runner E2E con nombres de escenario simples y cerrados.
- PostgreSQL y Redis QA aislados y efímeros.
- Runtime QA escribible fuera del árbol de código montado como solo lectura.
- Evidencia JSON, HTML, screenshots, traces, logs y videos cuando corresponde.
- Esperas de formularios estabilizadas para Chromium, Firefox y WebKit.
- Validador Nginx compatible con la versión QA sin alterar las plantillas de producción.
- Empaquetado excluye secretos, datos privados, logs, caches, bases y evidencia histórica.

## Decisiones conservadas

- Aplicación web responsive; no app móvil nativa.
- Django Templates, HTMX y JavaScript puntual; no React/Vue/Next.
- Una empresa por instalación; no multi-tenant global.
- Docker Compose como base operativa.
- SRI preparado, no declarado como integración oficial.
- Sin login social ni WhatsApp Business API oficial.

## Próxima fase

Postventa se abordará después de v1.0 usando el ZIP real de Vinova Lite como fuente funcional, sin copiar arquitectura insegura ni reducir funcionalidades.
