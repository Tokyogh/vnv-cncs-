# Seguridad avanzada — estado activo

Fecha: 2026-10-16
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F6 — hardening reproducible de aplicación completado. Próxima fase: F7, cookies y sesiones.

## Último bloque completado

- Los webhooks conectan a la IP validada sin una segunda resolución DNS y conservan verificación TLS del hostname.
- El reto 2FA limita intentos por IP y cuenta; la política inicial de contraseñas evita composición y rotación periódica arbitrarias.
- CSP usa nonces para bloques de estilo y los colores empresariales se validan y renderizan con fallback seguro.

## Evidencia

- `docs/seguridad-avanzada/06-hardening-aplicacion.md`.
- Regresión amplia F6: 1.921 pruebas aprobadas y 1 omisión declarada.
- Django check, drift de migraciones, Ruff global, compileall y diff-check aprobados.
- Migraciones F2/F6 aplicadas y verificadas en PostgreSQL local Docker.

## Pruebas pendientes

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
- `4c724bd`: validación contextual F5.
- F6: hardening de aplicación (hash pendiente hasta crear el commit).

## Próxima acción exacta

Inventariar cookies, almacenamiento del navegador y ciclo de sesiones; corregir F7 sin adelantar consentimiento opcional de F9.

## Historial compacto

- F0: continuidad verificada; no se repite la auditoría B0–B12.
- F1: cuatro brechas funcionales confirmadas y recorrido de corrección definido.
- F2: sedes enriquecidas y catálogo público seguro implementados con 30 regresiones verdes.
- F3: modelo CIA/STRIDE documentado con 25 riesgos y acciones priorizadas.
- F4: 253 requisitos ASVS L1/L2 trazados con estado inicial conservador.
- F5: validación contextual alineada en HTML, REST e importaciones; 21 regresiones nuevas y suites afectadas verdes.
- F6: DNS fijado para webhooks, límite 2FA, política de contraseñas alineada y CSP con nonces; proveedores externos permanecen como gates.
