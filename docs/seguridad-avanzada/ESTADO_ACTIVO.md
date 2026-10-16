# Seguridad avanzada — estado activo

Fecha: 2026-10-16
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F8 — acceso Staff adaptativo completado. Próxima fase: F9, consentimiento de cookies.

## Último bloque completado

- La política Staff ofrece `off`, monitoreo y aplicación estricta; permanece `off` después de migrar.
- El acceso fuera de red exige 2FA y aprobación temporal de otra cuenta global de rango superior.
- Solicitudes, decisiones, expiración, revocación, APIs y recuperación de consola quedan acotadas y auditadas.

## Evidencia

- `docs/seguridad-avanzada/08-acceso-staff-adaptativo.md`.
- 15 regresiones F8, 938 pruebas integradas de seguridad/cuentas y 25 focales posteriores aprobadas.
- Migración F8 aplicada en PostgreSQL local; permiso único y modo `off` verificados.

## Pruebas pendientes

- Suite integral, E2E, PostgreSQL/concurrencia y consentimiento en F16.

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
- `ee71582`: cookies y sesiones F7.
- F8: acceso Staff adaptativo (hash pendiente hasta crear el commit).

## Próxima acción exacta

Inventariar tecnologías opcionales y completar F9 sin cargar proveedores sujetos a consentimiento antes de la decisión.

## Historial compacto

- F0: continuidad verificada; no se repite la auditoría B0–B12.
- F1: cuatro brechas funcionales confirmadas y recorrido de corrección definido.
- F2: sedes enriquecidas y catálogo público seguro implementados con 30 regresiones verdes.
- F3: modelo CIA/STRIDE documentado con 25 riesgos y acciones priorizadas.
- F4: 253 requisitos ASVS L1/L2 trazados con estado inicial conservador.
- F5: validación contextual alineada en HTML, REST e importaciones; 21 regresiones nuevas y suites afectadas verdes.
- F6: DNS fijado para webhooks, límite 2FA, política de contraseñas alineada y CSP con nonces; proveedores externos permanecen como gates.
- F7: cookies productivas `__Host-`, rotación/revocación de sesiones y almacenamiento del navegador inventariado y reducido.
- F8: control Staff por red/sesión/dispositivo con aprobación temporal, 2FA, mínimo privilegio y recuperación; desactivado por defecto.
