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
- NGINX no privilegiado actualizado a la línea estable 1.30.4 sobre Alpine 3.24 y fijado por digest OCI.
- Gate consolidado añadido para build sin caché, UID 101 y Trivy de configuración e imagen.
- Empaquetado endurecido para excluir reportes Trivy, QA, cachés, secretos y artefactos locales.
- Permisos ejecutables de scripts `.sh` normalizados y verificados dentro del ZIP para compatibilidad Linux/WSL.
- Manifest ampliado para distinguir validación estática de escaneos Docker/Trivy todavía pendientes.

## Compatibilidad

- Actualización directa desde v1.0.0.
- Sin migraciones nuevas.
- Sin cambios de modelos.
- Sin cambios destructivos de base de datos.
- Los datos, archivos privados, auditoría y configuración existentes se conservan.

## Estado

La versión se distribuye como candidata maestra staging-ready. La validación funcional local final bajo v1.0.1 quedó aprobada, incluido el demo de escritura con cleanup completo. La actualización estática de NGINX está incorporada; el build, UID runtime y los gates Trivy posteriores al cambio deben ejecutarse en un host Docker antes del commit final. Esta entrega no declara staging real ni producción aprobados.
