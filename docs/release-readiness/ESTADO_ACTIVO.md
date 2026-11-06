# Release Readiness — Estado activo

Fecha de inicio: 2026-11-05. Última actualización: 2026-11-06.

## Contexto

- Misión: estabilización y preparación productiva post F22, sin expansión
  funcional.
- Directorio: `C:\Users\elias\OneDrive\Escritorio\vinova-cns+`.
- Rama autorizada: `integration/lite-pro`.
- HEAD verificado: `6acbaf2f69f53637bda3a62f63908e07bf133f9d`.
- Upstream: `origin/integration/lite-pro`; divergencia `0/0` al inicio.
- Remoto comercial: sin modificar.
- `web_carros/`, `Downloads`, `nd.txt` y `.env` reales: fuera de alcance.

## Cambios locales preservados

- `M .gitignore` (propietario).
- `D docs/ui/reference-v2.png` (propietario).
- `M AGENTS.md` (actualización controlada solicitada; se incorpora al primer
  bloque estable de Release Readiness).
- Cambios R0 sin commit: `requirements/local.txt`, `apps/quality/runner.py`,
  `apps/quality/tests/test_playwright_runtime_hotfix_v02324.py` y documentos de
  `docs/release-readiness/`.

## Entorno verificado

- Windows, PowerShell 5.1, Python 3.12.10.
- Host: Django 5.2.16, cryptography 46.0.7, pytest 9.1.1, pytest-django 4.12.0.
- Docker 29.8.2, Docker Compose v5.6.0.
- Imagen QA reconstruida: Python 3.12.3, Django 5.2.19, cryptography 50.0.2,
  psycopg 3.3.8, pypdf 6.21.4.
- QA aislado: `docker-compose.qa-cli.yml` con PostgreSQL 16 y Redis efímeros.
- Sin `DATABASE_URL` ni `TEST_DATABASE_URL` en el host; la concurrencia real
  debe ejecutarse dentro del runner QA.

## Suites y línea base

- F21: 2.801 pruebas PostgreSQL aprobadas, 42 omitidas y 38 E2E Chromium; no se
  copian como resultados actuales.
- F22: 202 pruebas focalizadas aprobadas, 5 omitidas; evidencia en
  `docs/f22-cierre-definitivo/08-pruebas-finales.md`.
- R0 regresión QA PostgreSQL 16: `2819 passed, 42 skipped, 2 warnings`, 11:00.
  Evidencia privada: `private/qa_reports/r0-full-pytest-20261106.xml`.
- R0 E2E Chromium: 38 aprobadas, 0 fallidas, 63:15.
  Evidencia privada: `private/qa_reports/r0-e2e-chromium/summary.json`.
- R0 E2E Firefox + WebKit: en ejecución detached; resultado pendiente.
- Las dos advertencias de la suite son de un test que valida rechazo de host
  inválido; no son fallos.

## Integraciones

- SRI, SMTP, WhatsApp, ClamAV y CDR permanecen desactivados por defecto.
- XSD oficial SRI validado desde evidencia privada; el archivo sigue fuera de
  Git y el test se omite sin `VINOVA_F21_SRI_XSD_PATH`.
- Clasificación actualizada en `REGISTRO_INTEGRACIONES.md`.

## Estado de gates

- R0: **EN CURSO**.
- R1–R5: **PENDIENTE** o **BLOCKED EXTERNAL** según la matriz.

## Próxima acción exacta

1. Completar y registrar E2E Firefox/WebKit.
2. Ejecutar concurrencia PostgreSQL 16 y pruebas de recuperación en QA aislado.
3. Construir el candidato con `requirements/production.lock` y verificar paridad.
4. Actualizar evidencia, defectos y matriz; commit y push del bloque estable.

## Bloqueos conocidos

- Certificado/SRI oficial, proveedores reales, CDR, Strix, staging público,
  beta humana y aceptación empresarial requieren recursos externos.
- No se declara PRODUCTION READY.
