# Estado de implementación — Deployment Smoke Bot

## Base auditada

- Producto: Vinova Pro
- Versión preparada: `1.0.1`
- Tipo de cambio: actualización correctiva sin migraciones nuevas.
- Base anterior: `1.0.0`.
- Los documentos históricos de v1.0.0 se conservan.

## Implementado

- Runner externo independiente de `qa-full`, `qa-release` y `tests/e2e`.
- Modos `production`, `staging` y `demo`.
- Lista cerrada de escenarios y rechazo de listas con comas.
- Validaciones DNS, TLS, portada, assets, autenticación, healthchecks, navegación privada, seguridad, roles y responsive/accesibilidad.
- Flujos con escritura para clientes, vehículos, inventario, CRM, ventas, factura y documentos.
- Datos identificados con `SMOKE-<run_id>`.
- Rechazo de stock negativo, extensión inválida y factura duplicada.
- Limpieza segura con trazabilidad: archivado, anulación, cancelación y estado perdido.
- Corrección del flujo de Inventario para volver a seleccionar la sucursal después de la redirección.
- Diagnóstico explícito de formularios inválidos antes de esperar navegación.
- Reportes JSON, HTML, JUnit, capturas, trazas, videos opcionales y `evidence.zip`.

## Evidencia local previa al cambio de versión

- Smoke de lectura, run `8893838969ce`: 13 aprobados, 3 advertencias, 0 fallidos, 2 omitidos, `deployment_ready=true`, `exit_code=0`.
- Smoke demo con escritura y cleanup, run `5a4f2b3a3efd`: 20 aprobados, 1 advertencia, 0 fallidos, 1 omitido, `deployment_ready=true`, `exit_code=0`.
- Siete recursos SMOKE quedaron neutralizados correctamente.
- El flujo de Inventario confirmó `negative_stock_blocked=true`.

Las advertencias locales correspondieron a condiciones esperadas de HTTP local, principalmente HSTS. La omisión correspondió a una descarga privada no comprobable por ausencia de documentos visibles antes de crear el documento SMOKE.

## Validación pendiente después de aplicar v1.0.1

- `scripts\qa-full.cmd`
- `scripts\qa-release.cmd`
- `scripts\qa-deployment-smoke-roles-local.cmd` dos veces
- smoke local completo en modo lectura
- smoke demo completo con escritura y cleanup
- preparación del ZIP completo limpio y checksum solo después de aprobar todo lo anterior

No corresponde declarar finalizada la entrega v1.0.1 únicamente por aplicar este parche nominal.

> Validé con las herramientas disponibles y las pruebas realmente ejecutadas se indican de forma explícita. Cualquier comprobación no ejecutada queda marcada como pendiente para el entorno correspondiente.
