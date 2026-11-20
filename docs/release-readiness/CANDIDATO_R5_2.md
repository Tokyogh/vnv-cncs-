# Candidato técnico R5.2 / R5.2 technical candidate

Fecha de consolidación: 2026-11-19. Alcance: limpieza y hardening de
preproducción, sin cambios funcionales posteriores a F22.

## Identidad / Identity

- Rama: `integration/lite-pro`.
- Commit de código del candidato: `4ed676740e8e54fadc7b17f73c003b45b9766d82`.
- Imagen: `vinova-pro:2.0.1-r5.2` y alias local
  `vinova-pro:2.0.1-r5.2-final`.
- Digest local: `sha256:c2780d42fb7c75d9245a867691833afe18cb1724c5c6c8eada20a5ae44ef37b0`.
- Tamaño: 703.104.450 bytes; R5.1: 704.741.552 bytes; reducción:
  1.637.102 bytes.
- Etiqueta OCI `revision`:
  `4ed676740e8e54fadc7b17f73c003b45b9766d82`.
- Archivo de producción: 1.543 archivos en host y 1.543 en imagen, sin
  faltantes, extras ni diferencias.

**EN.** R5.2 is the reproducible local candidate built from commit
`4ed67674`. The archived source and the image contain the same 1,543 files.
This document identifies a candidate; it does not authorize production.

## Hardening del runtime / Runtime hardening

- Base oficial fijada por digest: Debian 13 Trixie (`debian 13.7` en el
  escaneo), en lugar de Debian 12 Bookworm.
- Usuario efectivo UID/GID 10001 (`vinova`), raíz de solo lectura,
  `cap_drop: ALL` y `no-new-privileges` en la topología endurecida.
- `curl` y `pip` ausentes del runtime; healthcheck implementado con la
  biblioteca estándar de Python.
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
- Gitleaks 8.30.1: 350 commits y 97,13 MB examinados; 0 filtraciones.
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
- Informe `--ignore-unfixed`: 0 vulnerabilidades, 0 secretos y 0
  configuraciones; no equivale a ausencia de riesgo.
- SBOM CycloneDX: 162 componentes.
- D-025 permanece abierto y pendiente de aceptación del Owner/Seguridad o de
  una actualización oficial compatible. Revisión máxima: 2026-12-15.

Hashes SHA-256 de evidencia privada:

| Evidencia | SHA-256 |
|---|---|
| Trivy completo | `15BB6B0A8B39FD8D833CDA1C4B2587335DC6CD0C270C4EC386A9609BFE3176C8` |
| Trivy accionable | `D8992EC40756F2006C47EBC806ADA3F8766D59E20704A432B6CBBD402382AA7A` |
| SBOM CycloneDX | `010B4884EB9349A7C3A953F8AC2E9AF21A41FE8FB57779764AF5A1F35A3F3805` |
| Release JSON | `582C5FCDF1CD54054A4E86D0274E5C7EC59209FFEA205E71D37FA87966CAA83E` |
| Quick final JSON | `636FCF48156BF671691B572C2020633C86DC6501F39CC7E0ACC14B57C6681A8C` |
| Gitleaks JSON | `37517E5F3DC66819F61F5A7BB8ACE1921282415F10551D2DEFA5C3EB0985B570` |

## Archivos reproducibles / Reproducible inputs

| Archivo | SHA-256 |
|---|---|
| `Dockerfile` | `D15C2F75BE7A1B05AF14268243C54486E7884A7DCC2E97B68CEDADFB03DCFCA2` |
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
