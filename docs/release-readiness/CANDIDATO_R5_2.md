# Candidato técnico R5.2 / R5.2 technical candidate

Fecha de consolidación: 2026-11-19. Alcance: limpieza y hardening de
preproducción, sin cambios funcionales posteriores a F22.

## Identidad / Identity

- Rama: `integration/lite-pro`.
- Commit de código del candidato: `3c632f8e9fc0c9554f567a8c316d31e063dad0be`.
- Imagen: `vinova-pro:2.0.1-r5.2` y alias local
  `vinova-pro:2.0.1-r5.2-final`.
- Digest local: `sha256:d920a046b7c917a178adce64000dded6db2a496fed8438eb2fe380871eb2afd7`.
- Tamaño: 703.159.044 bytes; R5.1: 704.741.552 bytes; reducción:
  1.582.508 bytes.
- Etiqueta OCI `revision`:
  `3c632f8e9fc0c9554f567a8c316d31e063dad0be`.
- Archivo de producción: 1.546 archivos en host y 1.546 en imagen, sin
  faltantes, extras ni diferencias.

**EN.** R5.2 is the reproducible local candidate built from commit
`3c632f8e`. The archived source and the image contain the same 1,546 files.
This document identifies a candidate; it does not authorize production.

## Hardening del runtime / Runtime hardening

- Base oficial fijada por digest: Debian 13 Trixie (`debian 13.7` en el
  escaneo), en lugar de Debian 12 Bookworm.
- Usuario efectivo UID/GID 10001 (`vinova`), raíz de solo lectura,
  `cap_drop: ALL` y `no-new-privileges` en la topología endurecida.
- `curl` y `pip` ausentes del runtime; healthcheck implementado con la
  biblioteca estándar de Python.
- El build normaliza CRLF del entrypoint; arranque por entrypoint real
  `ENTRYPOINT_OK` y shebang LF verificados. Worker y Beat locales alcanzaron
  estado `healthy` con la imagen corregida.
- PostgreSQL client y `pg_dump` 16.16; Django 5.2.18, Pillow 13.0.0,
  cryptography 50.0.2 y psycopg 3.3.6.
- `manage.py check --deploy`: 0 incidencias con configuración sintética.
- Smoke endurecido: PASS; contenedor efímero retirado.

**EN.** The runtime is non-root, drops all capabilities, uses a read-only
root filesystem, and contains neither `curl` nor `pip`. The Python-standard-
library probe replaces the previous curl health check.

## Evidencia de calidad / Quality evidence

- Regresión Django/PostgreSQL del perfil release: 2.840 aprobadas, 42
  omitidas y 2 advertencias esperadas; los demás controles no E2E aprobaron.
- Corrida release `qa-2ac867cd6fbd46559df19215cc1e6449`: 16/17. El
  único bloque fallido fue E2E combinado: 111/114 por un salto de reloj del
  host que expiró una sesión Firefox y dos esperas de navegación WebKit.
- Tras corregir las esperas por ruta real y la sincronización OTP, la matriz
  focalizada quedó 12/12 escenarios únicos en Chromium, Firefox y WebKit.
  La evidencia se reparte entre 11/12 de la primera revalidación y 2/2 de la
  segunda; un escenario aprobado se repitió, por eso el total único es 12.
- Control posterior sobre el código final
  `qa-a6a6e7cd48044b5fbd235ff6a0705d0d`: quick 5/5, 0 advertencias, 0
  fallos, 292,728 s.
- `pip-audit` del lock de producción: 0 vulnerabilidades Python conocidas.
- Regresión de pisos de dependencias y entrypoint en QA: 7/7.
- Gitleaks 8.30.1: 354 commits examinados; 0 filtraciones.
- Auditor bilingüe estricto previo: 651 módulos Python, 185 símbolos
  complejos, 232 HTML, 54 CSS, 7 JS y 72 archivos operativos; 0 faltantes o
  bloques desbalanceados.

**EN.** The full release run passed 16 of 17 blocks. Its three E2E failures
were traced to host-clock/session and navigation-wait races, then the unique
affected scenarios passed 12/12 in focused cross-browser validation. No new
single 114/114 run is claimed. The final quick profile passed 5/5.

## Seguridad y cadena de suministro / Security and supply chain

- Trivy 0.76.2: 317 ocurrencias Debian (106 HIGH, 117 MEDIUM, 89 LOW, 5
  UNKNOWN), 0 CRITICAL; 25 CVE HIGH únicas; 0 versiones corregidas
  disponibles. Python: 0 vulnerabilidades.
- La base válida de Trivy declara `UpdatedAt=2026-11-14T19:00:12Z`. El 19 de
  noviembre, tanto el mirror predeterminado como GHCR descargaron el payload
  completo pero no finalizaron su instalación; las cachés parciales se
  eliminaron. Un refresco exitoso y un nuevo escaneo son obligatorios antes de
  promover el candidato.
- Informe `--ignore-unfixed`: 0 vulnerabilidades, 0 secretos y 0
  configuraciones; no equivale a ausencia de riesgo.
- SBOM CycloneDX: 162 componentes.
- D-025 permanece abierto y pendiente de aceptación del Owner/Seguridad o de
  una actualización oficial compatible. Revisión máxima: 2026-12-15.

Hashes SHA-256 de evidencia privada:

| Evidencia | SHA-256 |
|---|---|
| Trivy completo | `F066558222B8AE10A592B656B0D9676BE55FEE90F8772FFFA9256405C3AA4738` |
| Trivy accionable | `9739D1A98958060063897734AF2959F25FF090BA5BF385F5C2BD0A5517C9B60C` |
| SBOM CycloneDX | `9DDA57C47923EBF39161E1D3A8AE7545F28E0221A68C0689C16BE5BA3A5872A0` |
| Release JSON | `582C5FCDF1CD54054A4E86D0274E5C7EC59209FFEA205E71D37FA87966CAA83E` |
| Quick final JSON | `636FCF48156BF671691B572C2020633C86DC6501F39CC7E0ACC14B57C6681A8C` |
| Gitleaks JSON | `37517E5F3DC66819F61F5A7BB8ACE1921282415F10551D2DEFA5C3EB0985B570` |

## Archivos reproducibles / Reproducible inputs

| Archivo | SHA-256 |
|---|---|
| `Dockerfile` | `C5B4CA09492246A715965C7CC24B5EDD99417E391CBE45A7A50146F608B6FE5A` |
| `docker-compose.prod.yml` | `07D1A37ACADC85AB45F34BF9800404FC2E71F3B6510EF6605E5D20AE97472BF5` |
| `requirements/production.lock` | `3D1B227D82C8E899DD1AA7CB4E0D5DC86D5C6CEA33802686F34214A0EC06BE55` |
| `docker/healthcheck.py` | `DEBCD04C4DA8068B60A16D5C3FAFE408C28FC4EB57D1D6589EB08AACF47B9899` |

## Veredicto / Verdict

**B — candidato técnico local condicionado.** Es apto para continuar hacia
staging aislado, no para una promoción productiva. R5 permanece **PARCIAL**
por D-025 y por los gates externos de TLS/staging, integraciones aplicables,
pentesting autorizado, capacidad formal, beta y aceptación humana.

**EN.** Verdict B: suitable for the next isolated staging step, not for
production promotion. Do not declare `PRODUCTION READY`.
