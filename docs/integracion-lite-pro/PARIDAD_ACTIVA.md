# PARIDAD ACTIVA — VINOVA LITE → PRO

Fecha de inicio: 2026-10-12

## Estado

- Etapa actual: B — Restauración visual y funcional del portal.
- Bloque en ejecución: B1 — Shell, navegación y dashboard equivalentes.
- Rama: `integration/lite-pro`.
- Base confirmada: `569b979` (`fix: restore legacy client portal access`).
- Remoto: sincronizado con `origin/integration/lite-pro` al iniciar.

## Tarea pendiente exacta

Restaurar en PRO el shell lateral de 260 px, topbar, jerarquía de diez áreas, tarjetas y cuadrículas del portal LITE usando únicamente tokens cromáticos PRO y conservando selectors/servicios de ownership.

## Bloques futuros

- B1–B5: restauración visual fiel, adaptación modular e integración funcional segura en PRO.
- C: comparación visual automatizada en escritorio, tablet y móvil; informe `10-paridad-visual.md`.
- D: auditoría independiente bidireccional LITE ↔ PRO.
- E: checks, migraciones, Ruff, pruebas Django/E2E/seguridad/concurrencia/responsive/accesibilidad.
- F: informe `11-auditoria-final-paridad.md`, commits y push autorizado.

## Pruebas pendientes

- Baseline posterior a la restauración.
- Pruebas focales de cada brecha corregida.
- Suite completa y gates finales definidos en la solicitud.

## Bloqueos

- Ninguno confirmado al iniciar.
- Gates externos previos (Cloudinary real, staging y aprobación visual humana) continúan sin presumirse cerrados.

## Commits validados

- `569b979`: corrección de compatibilidad de cuentas cliente existentes; confirmado como HEAD inicial.

## Última acción completada

Etapa A completada: 68 reglas contrastadas, diez áreas auditadas, baseline de 60 capturas/medidas generado y matriz `09-paridad-funcional.md` creada. Brecha P0 confirmada en la estructura visual del portal PRO.
