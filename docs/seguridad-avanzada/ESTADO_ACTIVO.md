# Seguridad avanzada — estado activo

Fecha: 2026-10-15
Rama: `integration/lite-pro`
Base de continuidad: `9f04aaf`

## Fase actual

F3 — modelo CIA/STRIDE completado. Próxima fase: F4, matriz OWASP ASVS 5.0.0.

## Último bloque completado

- Se modelaron activos, once flujos/límites de confianza y 25 escenarios STRIDE.
- Se priorizaron acceso Staff adaptativo, SSRF/DNS rebinding, uploads, cadena de suministro, consentimiento y restore.
- Cada amenaza enlaza control observado, riesgo residual y fase de respuesta.

## Evidencia

- `docs/seguridad-avanzada/03-modelo-amenazas.md`.
- Código y pruebas de autenticación, RBAC, API, storage, auditoría, continuidad y configuración.
- Referencias oficiales OWASP Threat Modeling, NIST SSDF y OWASP SAMM.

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
- F3: modelo de amenazas (hash pendiente hasta crear el commit).

## Próxima acción exacta

Importar los 253 requisitos ASVS 5.0.0 de niveles 1 y 2, registrar aplicabilidad/estado/evidencia sin declarar cumplimiento global y priorizar brechas.

## Historial compacto

- F0: continuidad verificada; no se repite la auditoría B0–B12.
- F1: cuatro brechas funcionales confirmadas y recorrido de corrección definido.
- F2: sedes enriquecidas y catálogo público seguro implementados con 30 regresiones verdes.
- F3: modelo CIA/STRIDE documentado con 25 riesgos y acciones priorizadas.
