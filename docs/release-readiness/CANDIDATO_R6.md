# Candidato técnico R6 / R6 technical candidate

> **Propósito / Purpose.** Identificar el candidato local consolidado por RCT,
> sus entradas reproducibles, evidencia técnica y límites para Desarrollo, QA,
> Seguridad y Operaciones. No autoriza un despliegue ni sustituye las
> validaciones externas.

Fecha de consolidación: 2026-11-25. Rama: `integration/lite-pro`.

## Identidad reproducible / Reproducible identity

- Commit de código: `253a756fe608053a68c0263ecf95c29753fa0d83`.
- Árbol Git: `daf021c4f518f4b61d6e7d3839a82873e7c41cf3`.
- Imagen local: `vinova-pro:2.0.1-r6`.
- Digest OCI: `sha256:ee66c7ed5be55006fd62774b016e0628ac331e53d574a56aebd91935f302839e`.
- Configuración de imagen: `sha256:cd3609297e148ca11b717171062c5dd1572785e56a3f71fb41f33ca0b3368201`.
- Tamaño: 703.289.363 bytes; diferencia frente a R5.2: +130.319 bytes
  (+0,0185 %).
- Archivo fuente limpio: 1.583 archivos, 25.651.200 bytes, SHA-256
  `E54082FDAF4A7E8D40ED9CC78E5891D56174792AFF7E6E023EA7633D602C1EFB`.
- El contexto se obtuvo con `git archive` del commit indicado; no contiene
  `web_carros/`, `nd.txt`, `.env` reales, certificados, reportes privados ni
  los cambios locales del propietario.

**EN.** R6 was built without cache from a clean Git archive of the stated
commit. The local image is traceable to 1,583 archived files; private evidence
and protected reference content are not part of the artifact.

## Runtime y dependencias / Runtime and dependencies

- Base oficial Python 3.12.16 sobre Debian 13.8 Trixie, fijada por digest en
  el Dockerfile; build `--no-cache` completado correctamente.
- Usuario efectivo `vinova`, UID/GID 10001; entrypoint y healthcheck propios.
- Django 5.2.18, DRF 3.18.3, Pillow 13.0.0, certifi 2026.10.23 y lxml 6.1.3.
- Cliente PostgreSQL/`pg_dump` 16.16; `libc6` 2.41-12+deb13u5 y OpenSSL
  3.5.9-1~deb13u1.
- `pip`, `curl`, `gcc` y `make` no están disponibles en el runtime final.
- `manage.py check`: 0 incidencias; `makemigrations --check --dry-run`: sin
  cambios.

## Evidencia de calidad / Quality evidence

- La primera corrida release RCT-10, `qa-b93408206e1843af98caa40f271d0f3c`,
  quedó en 15/17: la regresión detectó un permiso faltante en el catálogo de
  capacidades y una expectativa histórica de cantidad de escenarios; WebKit
  superó el presupuesto LCP únicamente con grabación de video habilitada.
- Los defectos se reprodujeron y corrigieron sin ampliar presupuestos: LCP
  continúa en ≤4 s en la medición sin video; la matriz con video conserva
  evidencia funcional, CSS y recursos sin presentar su sobrecarga como una
  medición de rendimiento comparable.
- Regresión previa al rebuild: 2.890 aprobadas, 54 omitidas y 0 fallos;
  WebKit con video y Chromium sin video focalizados aprobaron. Ruff, auditor
  bilingüe estricto y `diff --check` quedaron limpios.
- Corrida release definitiva `qa-af8ee05f1a4044d4affe4a3ad399370f`:
  17/17 gates, 0 advertencias, 0 fallos y `release_ready=true` para el perfil
  local; duración 5.181,255 s. PostgreSQL fue aislado y retirado al terminar.
- Regresión: 2.899 aprobadas, 45 omitidas y 2 warnings esperados al validar
  fallo cerrado contra `database.example.invalid`. Smoke esencial: 58/58;
  Ruff, OpenAPI, dependencias, deploy check, migraciones, seeds, Nginx,
  JavaScript y paquete limpio: PASS.
- E2E: 123/123, sin skips: Chromium 41/41 en 1.345,877 s; Firefox 41/41 en
  1.609,803 s; WebKit 41/41 en 1.472,347 s. El paquete conserva capturas,
  videos, trazas, JUnit y métricas de los tres navegadores.
- Paquete de entrega temporal: 1.583 archivos/entradas, SHA-256
  `cfbfee8c17d524839f9ac321b55a76cc3718090c15aa874bfda28702c6bd5a17`.

**EN.** The failed full run remains part of the record. The subsequent exact
candidate passed the complete release profile and all 123 browser scenarios;
this closes the local QA gate, not the external release gates.

## Rendimiento y smoke acotado / Performance and bounded smoke

- Chromium sin video aplicó los presupuestos comparables: seis recorridos con
  LCP entre 168 y 960 ms, CLS 0, TBT máximo 132 ms, 31–32 CSS y 37–41
  recursos. La portada móvil midió LCP 960 ms y 316.633 bytes codificados.
- Firefox y WebKit con video registraron métricas y mantuvieron los límites de
  CSS/recursos; `performance_budget_enforced=false` evita presentar la
  sobrecarga del video como gate LCP. WebKit registró LCP entre 201 y 989 ms
  en esta corrida, sin modificar el límite estricto de Chromium.
- Smoke local sobre la imagen R6, Gunicorn 2×2 y PostgreSQL 16 temporal:
  600/600 respuestas HTTP 200. En caliente, p95: health 28,86 ms, login
  322,42 ms e instituciones 397,24 ms. La primera carga de login alcanzó
  2.576,37 ms p95 y se conserva como observación de warm-up.
- El smoke no representa carga formal, SLA, tráfico productivo ni capacidad de
  la infraestructura real. Su evidencia privada está en
  `private/qa_reports/rct10/r34-load-smoke-r6.log`.

## Seguridad y cadena de suministro / Security and supply chain

- Trivy 0.76.2 con base oficial `UpdatedAt=2026-11-25T01:10:40Z` y escaneo
  completo, sin `--ignore-unfixed`: 267 ocurrencias, 113 CVE únicas y 55
  paquetes; 18 UNKNOWN, 99 LOW, 94 MEDIUM, 56 HIGH y 0 CRITICAL.
- Las 56 HIGH representan 13 CVE únicas. Trivy no publica `FixedVersion` para
  ninguna de esas ocurrencias; el Debian Security Tracker confirma que la
  versión Trixie instalada continúa vulnerable. D-025 permanece abierto.
- Secretos de imagen: 0. SBOM CycloneDX: 162 componentes.
- Evidencia privada: Trivy completo, secretos y SBOM en
  `private/qa_reports/rct10/`; no se versionan.

| Evidencia | Bytes | SHA-256 |
|---|---:|---|
| Trivy completo | 1.486.613 | `6EEAA9B2A85B471024C49980B4299BFCF5E61DC72C791014D9BA322606A2C6AC` |
| Trivy secretos | 582.246 | `A18BC7543014B837AB5BF332604971E2217C49C6D7C04AD35B4BBCC31EC7DA49` |
| SBOM CycloneDX | 690.378 | `524C7A19F549CCACEDC33C9D2DE135CE723A59F0E71834F1C0C8C5F8540ED3B6` |
| Release JSON | 30.194 | `7D37967CCC76525F117C0801826A3751A34260789A6671A60122BD9035CDB2EE` |
| Release HTML | 27.314 | `E16641499A5B2C5232061FE12C21824DAE932F49F16A2B87BCF5B06D9E516430` |
| Evidencia E2E ZIP | 2.129.253.417 | `C4BE00BB94E046B4A7FD9F0D9FE44E3B2AE9A2C1E42E1DDDE452C4F08A05EEAD` |

## Entradas críticas / Critical inputs

| Archivo | SHA-256 |
|---|---|
| `Dockerfile` | `8AAF1F5468B8DCCDCEC1341AD1B4F0F9DF0A880F0F322E2BB69EA5260B109C86` |
| `docker-compose.prod.yml` | `3EA32B9F700DB0BCA990E12AEB75CE4E959E3496068C766460880B4EE6457F9D` |
| `requirements/production.lock` | `9BD560805AF0E7AB89AFA222EF14D9CF3A54E8B90E7C67B75C6B95BEDD237A0E` |
| `docker/entrypoint.sh` | `80AA8E55CB95750BB6FB2000496E9A8F3F23232D2952A56B6F6F5A8988B5C55B` |
| `docker/healthcheck.py` | `879BC4E8410720550CEC416B2CA85AAFA1F540C93127B5D9BCFF0B513C9DF52D` |

## Veredicto / Verdict

**B — candidato técnico local condicionado para staging.** La identidad,
escaneos y certificación local de R6 están cerrados. No es apto para promoción
productiva: D-025, D-010, TLS/DNS, proveedores, capacidad formal, pentesting
autorizado, beta humana y aceptación empresarial/jurídica siguen externos.

**EN.** Never interpret this local candidate as `PRODUCTION READY` or as an
authorization to deploy.
