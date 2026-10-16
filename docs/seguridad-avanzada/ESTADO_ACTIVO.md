# Seguridad avanzada — estado activo

Fecha: 2026-10-15
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F5 — validación contextual completada. Próxima fase: F6, hardening reproducible de aplicación.

## Último bloque completado

- Se alinearon formularios HTML, serializers REST e importaciones para nombres, teléfonos, placas, VIN, años y valores no negativos.
- Se configuró el patrón de placa por entorno y se preservaron Unicode legítimo y contraseñas sin reescritura.
- Las importaciones rechazan números no finitos/fraccionarios incompatibles y ejecutan `full_clean()` antes de persistir.

## Evidencia

- `docs/seguridad-avanzada/05-validacion-contextual.md`.
- `apps/common/tests/test_domain_input_validation.py`: 21 casos verdes.
- Regresión de dominios: 202 pasaron, 4 skips declarados; importaciones: 17 verdes.

## Pruebas pendientes

- Aplicar la migración pendiente de F2 en la base local Docker antes de la validación integral.
- Suite integral, E2E, PostgreSQL/concurrencia, RBAC, cookies, consentimiento y acceso Staff en F16.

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
- `d5c21db`: matriz ASVS F4.
- F5: validación contextual (hash pendiente hasta crear el commit).

## Próxima acción exacta

Reproducir y corregir brechas de hardening F6, priorizando SSRF/DNS rebinding, política de contraseñas/MFA, CSP y límites de uploads sin simular controles externos.

## Historial compacto

- F0: continuidad verificada; no se repite la auditoría B0–B12.
- F1: cuatro brechas funcionales confirmadas y recorrido de corrección definido.
- F2: sedes enriquecidas y catálogo público seguro implementados con 30 regresiones verdes.
- F3: modelo CIA/STRIDE documentado con 25 riesgos y acciones priorizadas.
- F4: 253 requisitos ASVS L1/L2 trazados con estado inicial conservador.
- F5: validación contextual alineada en HTML, REST e importaciones; 21 regresiones nuevas y suites afectadas verdes.
