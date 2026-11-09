# Candidato técnico R5 — Vinova Pro 2.0.0

Estado: **CANDIDATO TÉCNICO VERIFICADO EN QA LOCAL**. No es un artefacto
productivo aprobado ni se ha publicado en un registro.

## Código y artefacto

- Repositorio: `Tokyogh/vnv-cncs-`.
- Rama: `integration/lite-pro`.
- Código validado: `80dc0a0a`; documentación posterior: `e761a546`,
  `00152b5e`, `e306ebfa`.
- Imagen: `vinova-pro:2.0.0`.
- Image ID local: `sha256:835da77d8961bf72fd67cbefc0886fc6a94c7c049feb9581e5663bfb9afc653f`.
- Creada: `2026-11-09T02:57:54Z`.
- No existe digest de registro porque la imagen no se ha publicado.

## Versiones verificadas en la imagen

| Componente | Versión |
|---|---|
| Python | 3.12 |
| Django | 5.2.18 |
| cryptography | 50.0.2 |
| psycopg | 3.3.6 |
| Celery | 5.6.3 |
| redis | 8.1.0 |

La imagen se construyó con `pip wheel --require-hashes -r
requirements/production.lock`, por lo que las versiones coinciden con el lock.

## Hashes de insumos

| Archivo | SHA-256 |
|---|---|
| `requirements/production.lock` | `a1d6cdbfbb94f8795f7eae112b6831bf510a75a282bfcfc9d1deb7d78208b800` |
| `requirements/base.txt` | `001bf720d5e970a38445be4e0104a0d4b73a7b5e2657e829518ea29ce51cac23` |
| `requirements/local.txt` | `cd6914653bd8edb34e872366efeeb3e1d0242bf449530d4cfc318d73524c25e6` |
| `Dockerfile` | `e23561f2dcd91592c03f8348137c692f31e8ff0f4280968f34f1ad75e2774556` |
| `docker-compose.prod.yml` | `90ac230e60423db237bdf3475ace6c043ce9a794be7a4ba993e166f977377a31` |
| `.gitleaks.toml` | `02a94cf4483d696610abbda4ac85cbfae5054193b1ff81d5ddb1b3aa29dae70d` |

## Evidencia asociada

- Regresión: `2819 passed, 42 skipped` en PostgreSQL 16.
- Cross-browser focalizado: 11 E2E, 0 fallos
  (`private/qa_reports/r0-e2e-focused/`).
- Concurrencia: `17 passed` en PostgreSQL 16.
- Backup/restore aislado: backup verificado, restore compatible, 92/92
  migraciones y marcador 1/1 (`private/qa_reports/r0-r15-drill.log`).
- Secretos: 0 hallazgos reales en árbol y 336 commits.
- Auditoría bilingüe: `--strict` EXIT 0.
- R1.4 salud/monitorización sobre la topología productiva con esta imagen:
  live/ready 200, dependencies 302 sin auth, `check_celery` OK y servicios
  healthy (`private/qa_reports/r14-health-monitoring.log`).
- R3.5 fallos controlados: Redis, worker Celery y PostgreSQL → readiness 503
  con detalle; recuperación a 200 al reiniciar
  (`private/qa_reports/r14-recovery.log`).
- R3.4 smoke acotado: 10×100 por ruta, 100 % 200; no es aceptación de capacidad
  (`private/qa_reports/r34-load-smoke.log`).

## Reproducción

```text
docker compose -f docker-compose.prod.yml build web
docker run --rm --entrypoint python vinova-pro:2.0.0 -c \
  "import django,cryptography,psycopg;print(django.get_version(),cryptography.__version__,psycopg.__version__)"
```

## Exclusiones y límites

- No desplegado en staging ni producción.
- Sin TLS público, proveedores reales, Strix, beta humana ni aceptación
  empresarial.
- Sin firma de imagen ni publicación en registro.
- R3.4 no sustituye la prueba de capacidad con carga representativa acordada.
- No declarar PRODUCTION READY con este manifiesto.
