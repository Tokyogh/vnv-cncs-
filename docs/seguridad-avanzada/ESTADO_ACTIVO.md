# Seguridad avanzada — estado activo

Fecha: 2026-10-16
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F14 — actualización canónica de README y documentación afectada. F13 quedó completada con cobertura bilingüe reproducible de código, interfaz y operación.

## Último bloque completado

- 575 módulos Python, 211 templates, 53 CSS, 7 JavaScript y 61 archivos operativos tienen cabeceras ES→EN.
- 148 símbolos productivos complejos tienen docstring bajo el umbral de 60 líneas o 10 decisiones.
- Templates, CSS, JavaScript y operación de mayor tamaño tienen secciones internas bilingües; cero faltantes bajo los umbrales documentados.
- AST, Ruff, Django, 9 regresiones, JavaScript, 20 PowerShell, Bash y cinco composiciones Docker están verdes.

## Evidencia

- `docs/seguridad-avanzada/13-documentacion-bilingue.md`.
- `python scripts/audit_bilingual_documentation.py --strict`: cobertura completa Python/web/operación e interna.
- 9 regresiones de imports/assets/templates aprobadas; `check_release_readiness --strict` aprobó 9 controles.

## Pruebas pendientes

- Suite integral, E2E, PostgreSQL/concurrencia y repetición de cadena de suministro en F16.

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
- `7eb68ae`: privacidad y borradores legales.
- `43a9aeb`: lock, SBOM y cadena de suministro.
- `57ff7a1`: límites de disponibilidad, archivos y restore.
- `5c25843`: cabeceras y docstrings Python/web.
- F13b: operación y cobertura interna bilingüe (hash pendiente hasta crear el commit).

## Próxima acción exacta

Ejecutar F14: contrastar README y documentación canónica con los mecanismos y evidencias F1–F13, corrigiendo únicamente contenido afectado y evitando duplicaciones.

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
- F11: lock con hashes, digests, SBOM y gates de imagen; se eliminó LITE/certificados del contexto y se corrigieron diez CVE Nginx.
- F12: límites ZIP/import/archive y preflight de restore; continuidad y storages revalidados; antivirus/CDR y restore real siguen externos.
- F13: cobertura bilingüe ES→EN en código e interfaz elegibles, operación/configuración y secciones internas extensas; auditoría estricta reproducible.
