# Release notes — Vinova Pro v1.0.1

Fecha de preparación: 16 de julio de 2026.

## Resumen

Vinova Pro v1.0.1 es una actualización correctiva de estabilidad. No introduce migraciones nuevas ni cambios incompatibles de datos.

## Correcciones principales

- Matriz automática de permisos estabilizada para los 13 roles y el usuario inactivo.
- Healthcheck Docker corregido para resolver correctamente el host configurado.
- Rutas empresariales privadas protegidas correctamente frente a usuarios anónimos.
- Controles de seguridad local distinguen advertencias propias de HTTP de fallos reales de HTTPS.
- Etiquetas accesibles añadidas a filtros de Documentos.
- Contención responsive corregida para Inventario y Clientes en viewports móviles.
- Diagnóstico E2E mejorado para identificar elementos responsables del overflow.
- Flujo de Inventario del Deployment Smoke Bot corregido para reutilizar la sucursal después de una redirección.
- Validación previa del formulario añadida para evitar timeouts opacos de Playwright.

## Compatibilidad

- Actualización directa desde v1.0.0.
- Sin migraciones nuevas.
- Sin cambios de modelos.
- Sin cambios destructivos de base de datos.
- Los datos, archivos privados, auditoría y configuración existentes se conservan.

## Estado

La versión queda preparada como candidata. El ZIP completo final y su checksum se generan únicamente después de aprobar la validación posterior al cambio de versión.
