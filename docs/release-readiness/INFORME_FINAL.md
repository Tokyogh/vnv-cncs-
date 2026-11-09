# Informe final — Release Readiness post F22

Fecha: 2026-11-08. Código validado: `80dc0a0a` en `integration/lite-pro`.
Veredicto: **CANDIDATO TÉCNICO VERIFICADO EN QA LOCAL — PRODUCCIÓN NO
DECLARADA — GATES EXTERNOS ABIERTOS**.

## 1. Alcance

- Estabilización y preparación productiva post F22, sin nueva funcionalidad ni
  cambio de stack.
- Repositorio autorizado: `C:\Users\elias\OneDrive\Escritorio\vinova-cns+`.
- Fuera de alcance: `web_carros/`, `Downloads`, `nd.txt`, `.env` reales,
  despliegue productivo y remoto comercial.
- Cambios del propietario preservados: `M .gitignore` y
  `D docs/ui/reference-v2.png`.

## 2. Resumen ejecutivo

R0 quedó cerrado en QA local con evidencia reproducible: regresión completa,
verificaciones estáticas, Chromium, los 9 fallos cross-browser originales
revalidados, concurrencia PostgreSQL 16, auditoría bilingüe y escaneo de
secretos. También se ejecutó un drill real de backup, verificación y restore
aislado. El candidato `vinova-pro:2.0.0` fue reconstruido desde
`requirements/production.lock` y coincide exactamente con las versiones fijadas.

Lo que no puede afirmarse todavía: aptitud productiva, TLS/staging público,
proveedores reales, pentesting ofensivo independiente, beta humana ni
aceptación empresarial. Esos gates siguen externos.

## 3. Evidencia por gate

| Gate | Estado | Evidencia |
|---|---|---|
| R0.1 Dependencias | PASS QA LOCAL | Imagen `vinova-pro:2.0.0`: Django 5.2.18, cryptography 50.0.2, psycopg 3.3.6, Celery 5.6.3, redis 8.1.0; digest `sha256:835da77d…`; build con `--require-hashes` |
| R0.2 Regresión | PASS QA LOCAL | `2819 passed, 42 skipped, 3 warnings` en PostgreSQL 16; `check`, migraciones, release check 9/9, Ruff, OpenAPI y compileall OK; Chromium 38/38 + 2/2; Firefox 1/1; WebKit 8/8 |
| R0.3 Concurrencia | PASS QA LOCAL | `17 passed, 116 deselected` en 50,67 s sobre `vinova_r03` |
| R0.4 Documentación/secretos | PASS QA LOCAL | Auditor bilingüe `--strict` EXIT 0; Gitleaks 0 hallazgos en árbol y 336 commits |
| R1.2 Configuración segura | PASS QA LOCAL | `check --deploy` con `config.settings.production` y entorno representativo: sin issues |
| R1.5 Backups/restore | PASS QA LOCAL | Backup full verificado y restore aislado: 92/92 migraciones, marcador 1/1 |
| R1.3 TLS/redes | BLOCKED EXTERNAL | Sin dominio/certificado autorizado |
| R2 Integraciones | MIXTO | SMTP Mailpit PASS QA LOCAL; SRI/WhatsApp/ClamAV/CDR bloqueados o desactivados |
| R3.2 Pentesting | BLOCKED EXTERNAL | Strix no autorizado |
| R3.3 Secretos históricos | PASS QA LOCAL | Historial sin secretos reales; falsos positivos verificados y acotados en `.gitleaks.toml` |
| R4 Beta humana | BLOCKED EXTERNAL | Sin personas ni aceptación externa |
| R5 Candidato | PARCIAL | Imagen verificada; hashes y manifiesto en `CANDIDATO_R5.md`; faltan firma/publicación y gates externos |

Detalle completo en `MATRIZ_GATES.md` y `ESTADO_ACTIVO.md`.

## 4. Evidencia privada

- `private/qa_reports/r0-full-pytest-20261106.xml`.
- `private/qa_reports/r0-e2e-chromium/summary.json`.
- `private/qa_reports/r0-e2e-cross-browser/summary.json` (run previo con 9
  fallos; base de la revalidación).
- `private/qa_reports/r0-e2e-focused/firefox-public/junit.xml`.
- `private/qa_reports/r0-e2e-focused/webkit-all/junit.xml`.
- `private/qa_reports/r0-e2e-focused/chromium-filters-f21/junit.xml`.
- `private/qa_reports/r0-gitleaks/tree.json` y `history.json`.
- `private/qa_reports/r0-r15-drill.log` (backup/verify/restore aislado).

## 5. Defectos y riesgos

- Cerrados con evidencia: D-001, D-002, D-010, D-014, D-015, D-016, D-017,
  D-018 y D-019.
- Abiertos o externos: D-005, D-006, D-007, D-008, D-009.
- Informativo: D-004 (cambios del propietario).
- Detalle en `REGISTRO_DEFECTOS.md`.

## 6. Riesgos residuales

- La imagen QA usa rangos de dependencias más recientes que el lock; la imagen
  de liberación sí usa el lock. No mezclar resultados QA con el artefacto de
  entrega.
- Los `.env` locales ignorados no se inspeccionaron ni publicaron; si se
  compartieron fuera del equipo, su rotación es una acción operativa.
- El rerun cross-browser completo no se repitió; se revalidaron 1:1 los 9
  fallos originales con evidencia persistida.

## 7. Recomendación

1. Autorizar un entorno de staging con TLS para ejecutar R1.1, R1.3 y R1.4.
2. Autorizar proveedores reales, Strix y beta humana para R2, R3.2 y R4.
3. Firmar y publicar el candidato solo después de cerrar los gates externos.
4. No declarar PRODUCTION READY hasta cerrar los gates externos y obtener
   aceptación empresarial.

## 8. Comandos reproducibles

```text
docker compose -p vinova-r03 -f docker-compose.qa-cli.yml up -d --wait qa_db qa_redis
docker compose -p vinova-r03 -f docker-compose.qa-cli.yml run --rm \
  -e TEST_DATABASE_URL=postgresql://vinova_qa:vinova_qa@qa_db:5432/<db> \
  qa_runner python -m pytest -q -p no:cacheprovider
gitleaks dir . --config .gitleaks.toml --redact
gitleaks git . --config .gitleaks.toml --redact
python scripts/audit_bilingual_documentation.py --strict
docker compose -f docker-compose.prod.yml build web
```
