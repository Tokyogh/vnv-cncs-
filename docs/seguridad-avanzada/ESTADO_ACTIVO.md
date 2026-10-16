# Seguridad avanzada — estado activo

Fecha: 2026-10-16
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F7 — cookies y sesiones completado. Próxima fase: F8, acceso Staff adaptativo.

## Último bloque completado

- Producción utiliza cookies `__Host-`, cierre al terminar el navegador y máximo absoluto configurable.
- Login, cambio/reset de contraseña, inactividad, revocación y tracking de sesiones tienen un ciclo coherente y probado.
- HTMX no evalúa scripts ni guarda HTML histórico; logout limpia navegación y filtros internos del almacenamiento local.

## Evidencia

- `docs/seguridad-avanzada/07-cookies-sesiones.md`.
- Regresión focal F7: 90 pruebas aprobadas.
- Regresión amplia F7: 1.883 pruebas aprobadas y 1 omisión declarada.
- Settings de producción se cargaron en proceso aislado mediante la suite.

## Pruebas pendientes

- Suite integral, E2E, PostgreSQL/concurrencia, consentimiento y acceso Staff en F16.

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
- `4c724bd`: validación contextual F5.
- `b9cb7bf`: hardening de aplicación F6.
- F7: cookies y sesiones (hash pendiente hasta crear el commit).

## Próxima acción exacta

Diseñar F8 sobre login, 2FA, RBAC y sesiones existentes; mantener la política adaptativa desactivada hasta tener recuperación segura.

## Historial compacto

- F0: continuidad verificada; no se repite la auditoría B0–B12.
- F1: cuatro brechas funcionales confirmadas y recorrido de corrección definido.
- F2: sedes enriquecidas y catálogo público seguro implementados con 30 regresiones verdes.
- F3: modelo CIA/STRIDE documentado con 25 riesgos y acciones priorizadas.
- F4: 253 requisitos ASVS L1/L2 trazados con estado inicial conservador.
- F5: validación contextual alineada en HTML, REST e importaciones; 21 regresiones nuevas y suites afectadas verdes.
- F6: DNS fijado para webhooks, límite 2FA, política de contraseñas alineada y CSP con nonces; proveedores externos permanecen como gates.
- F7: cookies productivas `__Host-`, rotación/revocación de sesiones y almacenamiento del navegador inventariado y reducido.
