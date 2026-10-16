# Seguridad avanzada — estado activo

Fecha: 2026-10-16
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F9 — consentimiento de cookies completado. Próxima fase: F10, privacidad y documentos legales.

## Último bloque completado

- El aviso ofrece aceptar, rechazar y configurar categorías opcionales sin selección premarcada.
- Analítica, preferencias locales y mapas externos permanecen apagados hasta una decisión afirmativa específica.
- La elección es firmada, mínima, revocable y protegida con `HttpOnly`, `SameSite=Lax` y nombre `__Host-` en producción.

## Evidencia

- `docs/seguridad-avanzada/09-consentimiento-cookies.md`.
- 44 pruebas focales F9 y 2.080 pruebas integradas aprobadas; 6 omisiones clasificadas.
- Repetición de seguridad/release: 851 aprobadas. Django check, drift, Ruff, compileall y sintaxis JavaScript aprobados.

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
- `223f090`: acceso Staff adaptativo.
- F9: consentimiento granular y bloqueo previo de tecnologías opcionales (hash pendiente hasta crear el commit).

## Próxima acción exacta

Completar F10 con inventario de tratamientos, proveedores, retención y documentos legales sin inventar datos empresariales.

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
- F9: consentimiento granular firmado; preferencias, analítica y mapa externo quedan apagados por defecto y son revocables.
