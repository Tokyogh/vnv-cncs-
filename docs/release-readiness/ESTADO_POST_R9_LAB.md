# Checkpoint post-R9 y VINOVA LAB

> **Propósito:** registrar el cierre compacto y verificable de la validación
> posterior a R9. **Alcance:** laboratorio sintético local, correcciones de
> infraestructura y documentación para sustentación. **Audiencia:** Producto,
> Desarrollo, QA, Seguridad, Operaciones y tribunal académico. **Estado:**
> validación técnica local completada; no equivale a `PRODUCTION READY`.

## Estado compacto

- **Base:** R9 publicado en `ade5f7be`; 17/17 controles, 2.989 backend y 153
  E2E aprobados según `ESTADO_R9.md`.
- **Bloque:** revisión de LAB-00 a LAB-09, repetición controlada con Gunicorn,
  remediación de imágenes y consolidación académica.
- **Cambios:** digest actuales de Python 3.12 slim-trixie, PostgreSQL 16-alpine
  y Redis 7-alpine; revisiones Debian Security para `libzstd1`, `passwd` y
  `login.defs`; exclusión de evidencias de tesis del contexto Docker y regresión.
- **Commit de corrección:** `96eacaaa`.
- **Pruebas:** QA quick 5/5, incluidos 58 smoke; 38/38 regresiones focalizadas;
  Ruff, auditor bilingüe estricto, Compose y `diff --check` aprobados.
- **Gunicorn:** 25 VU, 745 solicitudes, 20,94 req/s, p50 473,09 ms, p95
  1.595,90 ms, p99 4.243,04 ms, 0 errores y 1.490/1.490 checks.
- **Continuidad:** reinicios de Redis, PostgreSQL y app sin pérdida; backup
  custom de 938.844 bytes, restauración temporal e integridad aprobadas.
- **Seguridad:** lockfile y `pip-audit` con 0 vulnerabilidades; imagen de
  aplicación final con 0 CRITICAL, 56 HIGH sin corrección disponible y 0
  hallazgos corregibles; SRI permanece OFF y RSA-SHA1 condicionado por la ficha
  oficial; ZAP fue baseline pasivo anónimo, no pentest.
- **Git local ajeno preservado:** `.gitignore`, `AGENTS.md` y la eliminación de
  `docs/ui/reference-v2.png`; evidencias y ZIP de tesis no versionados.
- **Estado del candidato:** apto como evidencia técnica local y para revisión de
  integración; no autorizado para producción ni promoción automática a `main`.

## Riesgos y bloqueos

- Ocho posibles credenciales locales ignoradas requieren revisión del
  propietario y rotación solo si son reales o fueron reutilizadas; no hay
  exposición externa demostrada ni hallazgos en el historial Git examinado.
- Las imágenes oficiales actuales de PostgreSQL y Redis reducen hallazgos, pero
  todavía contienen CVE corregibles hasta que el proveedor publique un rebuild
  que pueda fijarse y probarse sin mantener imágenes paralelas propias.
- SRI real, certificado tributario, staging, DNS/TLS, proveedores externos,
  backup operativo, revisión legal, pruebas humanas y beta siguen pendientes.
- No se validaron PITR, desastre real, carga extrema, pentest autenticado ni
  infraestructura productiva.

## Próxima acción exacta

Revisar los ocho hallazgos Gitleaks sin revelar valores; después generar desde
el commit publicado una imagen inmutable con SBOM/digest, repetir Trivy y smoke
en staging, y someter cualquier promoción a `main` a una decisión explícita del
propietario. Mantener SRI desactivado hasta certificación oficial.
