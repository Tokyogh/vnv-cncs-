# Seguridad avanzada — estado activo

Fecha: 2026-10-15
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F2 — brechas funcionales prioritarias cerradas. Próxima fase: F3, modelo de amenazas.

## Último bloque completado

- Sedes admiten fotografía y website configurables, validados, auditados y reflejados públicamente.
- `/repuestos/` ofrece catálogo público con filtros, paginación, modal y responsive.
- El catálogo se controla con flag ON/OFF y no expone cantidades, reservas, mínimos, costos ni ubicaciones.
- Las 30 regresiones completas de `branches` e `inventory` están verdes.

## Evidencia

- `docs/seguridad-avanzada/02-cierre-brechas-funcionales.md`.
- Migración `branches.0004_branch_photo_branch_website_url`.
- Pruebas públicas de sedes y catálogo de inventario.

## Pruebas pendientes

- Aplicar la migración en la base local Docker antes de la validación integral.
- Suite integral, E2E, PostgreSQL/concurrencia, RBAC, inputs, cookies, consentimiento y acceso Staff en F16.

## Bloqueos

- Proveedores, DNS/TLS y restauración sobre infraestructura candidata requieren entornos externos.
- Los textos legales requieren revisión profesional y datos empresariales todavía no confirmados.
- Las restricciones rígidas de acceso Staff no se activarán por defecto sin validación empresarial y recuperación probada.

## Commits

- `9f04aaf`: cierre integral B12, punto de partida.
- `94eb906`: checkpoint F0.
- `c3de717`: auditoría incremental F1.
- F2: cierre de brechas funcionales (hash pendiente hasta crear el commit).

## Próxima acción exacta

Construir el modelo STRIDE/CIA de activos críticos y enlazar controles existentes, amenazas, pruebas y riesgos residuales.

## Historial compacto

- F0: continuidad verificada; no se repite la auditoría B0–B12.
- F1: cuatro brechas funcionales confirmadas y recorrido de corrección definido.
- F2: sedes enriquecidas y catálogo público seguro implementados con 30 regresiones verdes.
