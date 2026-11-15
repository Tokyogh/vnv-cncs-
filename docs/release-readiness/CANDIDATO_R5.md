# Candidato técnico R5.1 — Vinova Pro 2.0.1-r5.1

Fecha: 2026-11-15. Estado: **CANDIDATO TÉCNICO VERIFICADO EN QA LOCAL**.
No es un artefacto productivo aprobado y no se ha publicado en un registro.

## Código y artefacto

- Repositorio: `Tokyogh/vnv-cncs-`.
- Rama: `integration/lite-pro`.
- Commit exacto del artefacto: `e353a24af8506823b273d3f81b20961b20bae015`.
- Imagen local: `vinova-pro:2.0.1-r5.1`.
- Image ID/digest local:
  `sha256:a09fc81dfff897d1865bbc579a6a90baac93a3684afc3fc9a74f769fc5a8948d`.
- Creada: `2026-11-15T08:18:09.794099662Z`; tamaño: 704.741.552 bytes.
- Construida desde un `git archive` limpio, no desde el árbol con cambios del
  propietario.
- No existe digest de registro, firma ni attestación publicada.

## Versiones verificadas

| Componente | Versión |
|---|---|
| Python | 3.12.16 |
| Django | 5.2.18 |
| Django REST Framework | 3.18.3 |
| Pillow | 13.0.0 |
| certifi | 2026.10.23 |
| cryptography | 50.0.2 |
| psycopg | 3.3.6 |
| Celery | 5.6.3 |
| redis-py | 8.1.0 |

El build usa `pip wheel --require-hashes` sobre
`requirements/production.lock`, ejecuta `pip check` y elimina `pip` del
runtime. La aplicación importa correctamente y `manage.py check` no informa
problemas.

## Hashes de insumos

| Archivo | SHA-256 |
|---|---|
| `requirements/production.lock` | `3D1B227D82C8E899DD1AA7CB4E0D5DC86D5C6CEA33802686F34214A0EC06BE55` |
| `requirements/base.txt` | `FDD14ED1D32FB78CD8140A377362021F7809A7B53B22D0E273B0FD2080E56722` |
| `requirements/local.txt` | `CD6914653BD8EDB34E872366EFEEB3E1D0242BF449530D4CFC318D73524C25E6` |
| `Dockerfile` | `DBDDB75E23B865E7E390555138A0064B7D2B8BF4CC728EF90494DC111918BBFF` |
| `docker-compose.prod.yml` | `90AC230E60423DB237BDF3475ACE6C043CE9A794BE7A4BA993E166F977377A31` |
| `.gitleaks.toml` | `02A94CF4483D696610ABBDA4AC85CBFAE5054193B1FF81D5DDB1B3AA29DAE70D` |

## Evidencia R5.1

- Perfil oficial `release`: 17/17 checks, 0 advertencias, 0 fallos y
  `release_ready=true`; 2.838 pruebas aprobadas, 42 omitidas y 2 advertencias
  esperadas de rechazo de host inválido.
- E2E completo: Chromium 38/38, Firefox 38/38 y WebKit 38/38; total 114/114.
- Gate rápido posterior al hardening de runtime: 5/5 checks y 58/58 pruebas.
- Regresión focalizada de aislamiento, pisos de dependencias y eliminación de
  `pip`: 11/11.
- `pip-audit 2.10.1` sobre `production.lock`: 0 vulnerabilidades conocidas.
- Gitleaks 8.30.1: 0 hallazgos en 343 commits. Los cuatro avisos del escaneo
  bruto pertenecen solo a evidencia privada ignorada (credenciales sintéticas
  y metadatos GPG públicos de Trivy).
- Backup recuperado: 208/208 archivos con tamaño y SHA-256 correctos.

### Artefactos privados

| Evidencia | SHA-256 |
|---|---|
| `qa-9d34e23f7501410691f3275caccc9856.json` | `40F7E92E66B47CBA4E69B4C7BE63B4E7DFB8CB56A990C3826AD8096ABF50BA10` |
| `qa-9d34e23f7501410691f3275caccc9856.html` | `109E25A03B0F57CD578EB24C9B5FDCD89F1E0C579D416EC880D66DC1C6049BDE` |
| `qa-9d34e23f7501410691f3275caccc9856-e2e-evidence.zip` | `51C3A1B8153409F7019AD999BB42E9B25EAF0B84F37A061E78CC00ED51E0AE52` |
| `trivy-vinova-pro-2.0.1-r5.1-exact.json` | `EA28637843DAF9F247A210ECDF60EFBC733C686917B335EAF9D4F162A3CAE6D5` |
| `trivy-vinova-pro-2.0.1-r5.1-actionable.json` | `7DF86A71990005DE55C76671DE339E11DFA59122B1BEF90B0D126B41F2F3BED5` |

## Vulnerabilidades del sistema base

Trivy 0.76.0, con base actualizada al 2026-11-15, informa 452 ocurrencias en
paquetes Debian: 116 HIGH/CRITICAL, correspondientes a 38 CVE únicas. Ninguna
de esas 116 ocurrencias tiene `FixedVersion`: 97 están marcadas `affected`, 18
`fix_deferred` y una `will_not_fix`. El informe filtrado con
`--ignore-unfixed --severity HIGH,CRITICAL` contiene 0 hallazgos accionables.

Esto no equivale a ausencia de riesgo. D-025 permanece abierto: hay que
reconstruir y reescanear cuando Debian publique correcciones o cuando exista
una base compatible más segura. Este riesgo, además de los gates externos,
impide declarar el candidato apto para producción.

## Límites

- No desplegado en staging ni producción.
- Sin TLS público, proveedores reales, Strix, prueba formal de capacidad, beta
  humana ni aceptación empresarial o jurídica.
- Sin firma de imagen ni publicación en registro.
- SRI, WhatsApp, ClamAV/CDR y demás integraciones opcionales permanecen según
  su clasificación y desactivadas cuando falta configuración.
- No declarar `PRODUCTION READY` con este manifiesto.
