# Seguridad avanzada — estado activo

Fecha: 2026-10-15
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F1 — auditoría funcional incremental completada. Próxima fase: F2, cierre de brechas funcionales confirmadas.

## Último bloque completado

- Se verificó que no existen cambios funcionales versionados posteriores a B12.
- Se recorrieron los deltas de `branches` e `inventory` desde modelo hasta salida pública.
- Se confirmaron cuatro brechas: fotografía y website de sedes, catálogo público y flag ON/OFF.
- Se definió una proyección de disponibilidad que no revela cantidades, costos, reservas, proveedores ni ubicaciones internas.

## Evidencia

- `docs/seguridad-avanzada/01-auditoria-funcional-incremental.md`.
- `docs/auditoria-integral/12-informe-final.md` como línea base.
- Modelo/formulario/servicio/vista/plantilla/pruebas de `branches` e `inventory`.

## Pruebas pendientes

- Validaciones focales por cada bloque funcional o de seguridad.
- Suite integral, E2E, PostgreSQL/concurrencia, RBAC, inputs, cookies, consentimiento y acceso Staff en F16.

## Bloqueos

- Proveedores, DNS/TLS y restauración sobre infraestructura candidata requieren entornos externos.
- Los textos legales requieren revisión profesional y datos empresariales todavía no confirmados.
- Las restricciones rígidas de acceso Staff no se activarán por defecto sin validación empresarial y recuperación probada.

## Commits

- `9f04aaf`: cierre integral B12, punto de partida.
- `94eb906`: checkpoint F0.
- F1: auditoría incremental (hash pendiente hasta crear el commit).

## Próxima acción exacta

Implementar fotografía/website de sedes y catálogo público de repuestos con flag explícito, disponibilidad agregada segura y pruebas de no exposición.

## Historial compacto

- F0: continuidad verificada; no se repite la auditoría B0–B12.
- F1: cuatro brechas funcionales confirmadas y recorrido de corrección definido.
