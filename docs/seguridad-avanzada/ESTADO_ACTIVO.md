# Seguridad avanzada — estado activo

Fecha: 2026-10-16
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F11 — dependencias, CVE y cadena de suministro completados localmente. Próxima fase: F12, disponibilidad y archivos.

## Último bloque completado

- Dependencias productivas fijadas en lock con hashes y build verificado.
- Imágenes externas y el escáner Trivy fijados por digest; SBOM CycloneDX generado.
- El contexto Docker ya excluye LITE y certificados locales; aplicación y Nginx quedan sin HIGH/CRITICAL corregibles en el gate ejecutado.

## Evidencia

- `docs/seguridad-avanzada/11-cadena-suministro.md`.
- `pip-audit`: 0 vulnerabilidades conocidas; SBOM: 52 componentes.
- Trivy: aplicación 0 HIGH/CRITICAL corregibles y 0 secretos; configuración y Nginx 0 HIGH/CRITICAL después de corregir el contexto y paquetes.
- Build productivo, `pip check`, Django check de imagen y 23 regresiones focales aprobados; validación final del bloque pendiente antes del commit.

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
- F11: lock, SBOM y cadena de suministro (hash pendiente hasta crear el commit).

## Próxima acción exacta

Ejecutar F12 sobre disponibilidad, archivos, backups, colas, límites y recuperación sin fingir infraestructura externa.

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
