# Release Readiness — Estado activo

Fecha de inicio: 2026-11-05. Última actualización: 2026-11-08.

## Contexto

- Misión: estabilización y preparación productiva post F22, sin expansión
  funcional.
- Directorio: `C:\Users\elias\OneDrive\Escritorio\vinova-cns+`.
- Rama autorizada: `integration/lite-pro`.
- HEAD de código validado: `80dc0a0a` (el commit documental posterior no altera
  código de aplicación).
- Upstream: `origin/integration/lite-pro`; remoto comercial sin modificar.
- `web_carros/`, `Downloads`, `nd.txt` y `.env` reales: fuera de alcance.

## Cambios locales preservados

- `M .gitignore` (propietario).
- `D docs/ui/reference-v2.png` (propietario).
- Commits R0: `e93c293d`, `cef098de`, `1a6742d1`, `e284fd69`, `815e1350`,
  `80dc0a0a`.
- Sin cambios R0 pendientes de commit; los archivos del propietario siguen
  intactos.

## Entorno verificado

- Windows, PowerShell 5.1, Python 3.12.10.
- Host: Django 5.2.16, cryptography 46.0.7; no es la referencia de liberación.
- Imagen QA reconstruida: Python 3.12.3, Django 5.2.19, cryptography 50.0.2,
  psycopg 3.3.8, pypdf 6.21.4.
- Candidato `vinova-pro:2.0.0` reconstruido desde `requirements/production.lock`
  con `pip wheel --require-hashes`: Django 5.2.18, cryptography 50.0.2,
  psycopg 3.3.6, Celery 5.6.3, redis 8.1.0. Digest
  `sha256:835da77d8961bf72fd67cbefc0886fc6a94c7c049feb9581e5663bfb9afc653f`.
- La imagen previa `vinova-pro:2.0.0` tenía Django 5.2.17, cryptography 46.0.7 y
  psycopg 3.3.5; no coincidía con el lock. Fue reconstruida y verificada
  (D-018).
- QA aislado: `docker-compose.qa-cli.yml` con PostgreSQL 16 y Redis efímeros.
- Sin `DATABASE_URL` ni `TEST_DATABASE_URL` en el host; toda afirmación de base
  de datos se ejecutó dentro del runner QA.

## Suites y línea base

- F21: 2.801 pruebas PostgreSQL aprobadas, 42 omitidas y 38 E2E Chromium; no se
  copian como resultados actuales.
- F22: 202 pruebas focalizadas aprobadas, 5 omitidas; evidencia en
  `docs/f22-cierre-definitivo/08-pruebas-finales.md`.
- R0.2 regresión QA PostgreSQL 16 en `80dc0a0a`: `2819 passed, 42 skipped,
  3 warnings`, 12:56. Evidencia privada:
  `private/qa_reports/r0-full-pytest-20261106.xml`.
- R0.2 verificaciones estáticas en `80dc0a0a`: `manage.py check` sin issues;
  `makemigrations --check --dry-run` sin cambios; `check_release_readiness
  --strict` 9/9 OK; `ruff check .` limpio; `spectacular --validate` OK;
  `compileall` OK; `check --deploy` con `config.settings.production` y entorno
  representativo seguro, sin issues.
- R0 E2E Chromium completo (línea base previa): 38/38; revalidación
  focalizada de filtros/F21 en `80dc0a0a`: 2/2. Evidencia privada:
  `private/qa_reports/r0-e2e-chromium/summary.json` y
  `private/qa_reports/r0-e2e-focused/chromium-filters-f21/junit.xml`.
- R0.2 revalidación focalizada de los 9 fallos cross-browser originales en
  `80dc0a0a`: Firefox 1/1 y WebKit 8/8 aprobados; Chromium 2/2 adicionales
  sobre filtros/F21. Evidencia persistida:
  `private/qa_reports/r0-e2e-focused/{firefox-public,webkit-all,chromium-filters-f21}/junit.xml`
  (11 pruebas, 0 fallos).
- R0.3 concurrencia PostgreSQL 16: `17 passed, 116 deselected` en 50,67 s
  (base `vinova_r03`).
- R0.4 auditor bilingüe: `python scripts/audit_bilingual_documentation.py
  --strict` EXIT 0.
- R0.4 Gitleaks 8.30.1 con `.gitleaks.toml` acotado: 0 hallazgos en árbol y en
  336 commits. Evidencia privada:
  `private/qa_reports/r0-gitleaks/{tree,history}.json`.
- R1.5 backup/restore QA aislado: backup full de 100.198 bytes verificado
  (SHA-256 `1c243689…`), restore compatible, extracción aislada y restauración
  en base nueva con 92/92 migraciones y marcador 1/1. Evidencia privada:
  `private/qa_reports/r0-r15-drill.log`.
- Las advertencias de la suite corresponden a pruebas que validan rechazo de
  host inválido y a la limpieza de su base temporal; no son fallos.

## Integraciones

- SRI, SMTP, WhatsApp, ClamAV y CDR permanecen desactivados por defecto.
- XSD oficial SRI validado desde evidencia privada; el archivo sigue fuera de
  Git y el test se omite sin `VINOVA_F21_SRI_XSD_PATH`.
- Clasificación actualizada en `REGISTRO_INTEGRACIONES.md`.

## Estado de gates

- R0: **PASS QA LOCAL** (R0.1–R0.4 con evidencia en `80dc0a0a`).
- R1.2: **PASS QA LOCAL** (deploy check representativo).
- R1.5: **PASS QA LOCAL** (backup, verify y restore aislado).
- R5: **PARCIAL** (candidato verificado en `CANDIDATO_R5.md`; faltan firma,
  publicación y gates externos).
- R1.1, R1.4, R3.4, R3.5: **PENDIENTE**.
- Gates externos: **BLOCKED EXTERNAL** según la matriz.

## Próxima acción exacta

1. Ejecutar en QA aislado las pruebas de salud/monitorización (R1.4) y
   recuperación/capacidad (R3.4/R3.5) que no dependan de staging público.
2. Autorizar staging/TLS, proveedores reales, Strix y beta humana.
3. Firmar/publicar el candidato solo tras cerrar los gates externos; no
   declarar PRODUCTION READY.

## Bloqueos conocidos

- Certificado/SRI oficial, proveedores reales, CDR, Strix, staging público,
  beta humana y aceptación empresarial requieren recursos externos.
- No se declara PRODUCTION READY.
