# Seguridad avanzada — estado activo

Fecha: 2026-10-16
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F10 — privacidad y documentos legales completados técnicamente. Próxima fase: F11, dependencias y cadena de suministro.

## Último bloque completado

- Cuatro documentos legales públicos quedan marcados como borradores versionados y con datos desconocidos pendientes.
- Registro de tratamientos, proveedores, transferencias, retención, derechos e incidentes documentado desde comportamiento real.
- Aceptación contractual, lectura de privacidad y consentimientos opcionales quedan separados y trazables.

## Evidencia

- `docs/seguridad-avanzada/10-privacidad-documentos-legales.md`.
- `docs/seguridad-avanzada/10-registro-tratamientos.md` y `10-procedimientos-privacidad.md`.
- 865 pruebas focales y 2.116 pruebas integradas aprobadas; 5 omisiones clasificadas.
- Django check, drift, Ruff y compileall aprobados; PostgreSQL local se valida antes del commit.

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
- `b978c20`: consentimiento granular y bloqueo previo de tecnologías opcionales.
- F10: privacidad y borradores legales (hash pendiente hasta crear el commit).

## Próxima acción exacta

Ejecutar F11 con inventario reproducible, escáneres disponibles, SBOM y priorización contextual sin actualizaciones indiscriminadas.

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
- F10: borradores legales, registro de tratamientos y procedimientos de derechos/incidentes integrados sin declarar cumplimiento definitivo.
