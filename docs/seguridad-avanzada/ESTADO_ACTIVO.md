# Seguridad avanzada — estado activo

Fecha: 2026-10-15
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F4 — matriz OWASP ASVS 5.0.0 completada. Próxima fase: F5, validación contextual exhaustiva.

## Último bloque completado

- Se importaron los 253 requisitos oficiales L1/L2 con versión y checksum fijados.
- Resultado conservador: 39 verificados, 134 parciales, 9 no conformes, 59 no aplicables y 12 externos.
- Se documentaron nueve incumplimientos reales sin declarar cumplimiento global.

## Evidencia

- `docs/seguridad-avanzada/04-matriz-asvs.md`.
- `docs/seguridad-avanzada/04-matriz-asvs-5.0.0.csv`.
- `scripts/generate_asvs_matrix.py` con tag/checksum oficial.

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
- `54a3942`: cierre de brechas funcionales F2.
- `d5b3c68`: modelo de amenazas F3.
- F4: matriz ASVS (hash pendiente hasta crear el commit).

## Próxima acción exacta

Inventariar validadores y entradas por tipo, corregir brechas reproducibles de nombres, identificadores, teléfonos, placas, precios, kilometraje, coordenadas, URLs, archivos e imports, y añadir límites positivos/negativos.

## Historial compacto

- F0: continuidad verificada; no se repite la auditoría B0–B12.
- F1: cuatro brechas funcionales confirmadas y recorrido de corrección definido.
- F2: sedes enriquecidas y catálogo público seguro implementados con 30 regresiones verdes.
- F3: modelo CIA/STRIDE documentado con 25 riesgos y acciones priorizadas.
- F4: 253 requisitos ASVS L1/L2 trazados con estado inicial conservador.
