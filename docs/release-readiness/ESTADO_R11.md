# VINOVA PRO — Estado de cierre R11

> **Propósito:** consolidar la remediación de seguridad, la identidad de los
> artefactos, la recuperación aislada y la evaluación de staging y promoción
> de R11. **Alcance:** candidato construido desde `integration/lite-pro`,
> validación automatizada local y simulación de integración con `main`; no
> comprende despliegue productivo. **Audiencia:** propietario, Desarrollo, QA,
> Seguridad, Operaciones y responsables de aceptación empresarial.
> **Actualización:** 29-nov-2026.

## Índice

1. [Veredicto ejecutivo](#1-veredicto-ejecutivo)
2. [Checkpoint y commits](#2-checkpoint-y-commits)
3. [Clasificación de secretos](#3-clasificación-de-secretos)
4. [Remediación de imágenes](#4-remediación-de-imágenes)
5. [Aplicación y riesgo residual](#5-aplicación-y-riesgo-residual)
6. [Identidad, SBOM y reproducibilidad](#6-identidad-sbom-y-reproducibilidad)
7. [Compatibilidad, backup y restore](#7-compatibilidad-backup-y-restore)
8. [Staging local y smoke](#8-staging-local-y-smoke)
9. [Simulación de integración con main](#9-simulación-de-integración-con-main)
10. [QA, bloqueos y próxima acción](#10-qa-bloqueos-y-próxima-acción)

## 1. Veredicto ejecutivo

R11 eliminó los hallazgos reportados por Trivy en las imágenes exactas de
PostgreSQL, Redis y Nginx sin cambiar versiones mayores ni debilitar controles.
El staging local aislado aprobó 38 controles automatizados, con cero fallos y
un skip opcional. También se restauró un dump real en una segunda instancia
PostgreSQL y se comprobaron migraciones, claves foráneas y bloqueo concurrente.

El candidato sigue **NO APTO TODAVÍA** para `main` o producción. Permanecen 56
ocurrencias HIGH sin versión corregida reportada en la imagen de aplicación,
ocho posibles credenciales locales necesitan decisión humana, y faltan staging
real con DNS/TLS confiable, proveedores, aceptación humana, beta y revisión
empresarial/jurídica. Este cierre no declara `PRODUCTION READY`, no hace merge
en `main` y no despliega producción.

## 2. Checkpoint y commits

| Campo | Estado R11 |
|---|---|
| Bloque | Remediación de seguridad, restore, staging y simulación de promoción |
| Resultado | Validación local aprobada; promoción todavía bloqueada |
| Base R11 | `d90cc0d7e7d31f82590980efc758a3af82dadbb5` |
| PostgreSQL y Redis | `94078e3e` — imágenes endurecidas y Compose actualizado |
| Nginx | `b6e6362d` — base 1.30.8 corregida y pines Alpine vigentes |
| Aplicación | Construida desde árbol Git limpio en `94078e3e` |
| Documentación | Este checkpoint; el commit de cierre se consulta en el HEAD remoto |
| SRI, GA4 y proveedores | OFF; no se usaron servicios reales ni credenciales externas |
| `main` y producción | No modificados |

Los Dockerfiles propios incorporados en R11 conservan la arquitectura y las
versiones mayores soportadas. PostgreSQL reemplaza únicamente el binario `gosu`
incluido en la base por el paquete Alpine 1.19-r6 compilado con Go 1.26.9 y fija
las revisiones corregidas de OpenSSL y libxml2. Redis fija OpenSSL y zlib. Nginx
avanza de 1.30.7 a 1.30.8 y mantiene usuario no privilegiado.

## 3. Clasificación de secretos

La fuente de Gitleaks 8.30.1 contiene 38 coincidencias. Treinta referencias
`GPG_KEY` dentro de JSON de Trivy son falsos positivos probables. Las ocho
restantes están en rutas ignoradas, no están versionadas, no aparecen en el
historial Git examinado y no tienen exposición externa demostrada. No se
imprimieron, probaron ni rotaron valores.

| ID | Ruta | Clasificación R11 | Decisión requerida |
|---|---|---|---|
| GL-R10-01 | `.env` / `SECRET_KEY` | Posible credencial local real; Compose consume el archivo | Confirmar origen; rotar si fue compartida o reutilizada |
| GL-R10-02 | `.env` / token pepper | Posible credencial local real | Confirmar origen; rotar si fue compartida o reutilizada |
| GL-R10-03 | `.env.staging` / `SECRET_KEY` | Posible credencial de staging real; riesgo alto | Reemplazar antes de staging real |
| GL-R10-04 | `.env.staging` / PostgreSQL | Posible credencial de staging real; riesgo alto | Reemplazar antes de staging real |
| GL-R10-05 | `.env.staging` / Redis | Posible credencial de staging real; riesgo alto | Reemplazar antes de staging real |
| GL-R10-06 | `.env.staging` / token pepper | Posible credencial de staging real; riesgo alto | Reemplazar antes de staging real |
| GL-R10-07 | `private/qa_reports/r14-stack.env` / `SECRET_KEY` | Snapshot QA distinto de ambos `.env`; origen sintético no demostrable | Decidir y regenerar si se reutilizará |
| GL-R10-08 | `private/qa_reports/r14-stack.env` / token pepper | Snapshot QA distinto de ambos `.env`; origen sintético no demostrable | Decidir y regenerar si se reutilizará |

La ausencia de publicación conocida no equivale a ausencia de riesgo. La
rotación automática quedó descartada porque podría invalidar instalaciones o
datos sin confirmar primero la finalidad de cada valor.

## 4. Remediación de imágenes

Los escaneos usaron Trivy 0.76.2 fijado por digest
`sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb`
y la base disponible el 29-nov-2026.

| Imagen exacta R11 | Critical | High | Medium | Low | Unknown | Decisión |
|---|---:|---:|---:|---:|---:|---|
| Aplicación | 0 | 56 | 95 | 103 | 16 | Riesgo residual; ninguna corrección indicada |
| PostgreSQL | 0 | 0 | 0 | 0 | 0 | Remediada |
| Redis | 0 | 0 | 0 | 0 | 0 | Remediada |
| Nginx | 0 | 0 | 0 | 0 | 0 | Remediada |

La base PostgreSQL 16.16 Alpine 3.24.4 tenía 84 hallazgos y la base Redis
7.4.12 Alpine 3.22.8 tenía 15. Las alternativas Debian no fueron adoptadas:
PostgreSQL 16 bookworm presentó 4 Critical/141 High/625 totales, PostgreSQL 16
trixie 2/99/449 y Redis 7 bookworm 1/38/260. Eran objetivamente peores y no
aportaban una remediación compatible.

Nginx 1.30.7 reconstruido todavía presentó 11 hallazgos corregibles. La base
oficial no privilegiada 1.30.8 Alpine 3.24, fijada por digest
`sha256:637c35e46af7bc0dd3d3bcf7162e004e13ab3b370fde7cd416e2ac410b5a985a`,
más `libcrypto3` y `libssl3` r1, dejó el conteo en cero.

## 5. Aplicación y riesgo residual

El rescaneo de la imagen R10 con la base vigente y la imagen R11 produjo el
mismo inventario: 0 Critical, 56 High, 95 Medium, 103 Low y 16 Unknown; Trivy
no indicó versiones corregidas. Los 56 High representan 13 CVE únicos:

- ncurses/`infocmp`: `CVE-2025-69720`;
- OpenSSL QUIC: `CVE-2026-107494` y `CVE-2026-124709`;
- SQLite FTS/session: `CVE-2026-119373`, `CVE-2026-119374` y
  `CVE-2026-119379`;
- systemd-homed y ACL: `CVE-2026-16742` y `CVE-2026-54369`;
- util-linux privilegiado: `CVE-2026-76642`, `CVE-2026-78408`,
  `CVE-2026-78409` y `CVE-2026-78410`;
- Perl Archive::Tar: `CVE-2026-9538`.

Ninguno figuró en el catálogo CISA KEV consultado, versión 2026.11.27. La
exposición está reducida porque el runtime usa PostgreSQL, no opera un servidor
QUIC ni systemd-homed, ejecuta como `vinova`, elimina capabilities, habilita
`no-new-privileges`, usa raíz de solo lectura y conserva la red backend privada.
Son mitigaciones, no una aceptación ni una resolución del riesgo.

Fuentes primarias consultadas: [catálogo CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog),
[Debian CVE-2026-124709](https://security-tracker.debian.org/tracker/CVE-2026-124709)
y [Debian CVE-2025-69720](https://security-tracker.debian.org/tracker/CVE-2025-69720).

## 6. Identidad, SBOM y reproducibilidad

| Componente | Etiqueta | ID OCI exacto | Bytes |
|---|---|---|---:|
| Aplicación | `vinova-pro:2.0.0-r11-94078e3e` | `sha256:fe08062cda4f813b8618c2024893e3b321496c265cfea492066ad8b623fd9103` | 767.903.224 |
| PostgreSQL | `vinova-pro-postgres:16.16-r11-94078e3e` | `sha256:561d379602b9a312cce0943dd41165b0579c74d4c3b31d1c8ad080828446f2fc` | 432.768.371 |
| Redis | `vinova-pro-redis:7.4.12-r11-94078e3e` | `sha256:850894802fe0e54db3bdb4129d7ef53759927c4f2d7e3099f2b37b8bae4de6a2` | 66.867.990 |
| Nginx | `vinova-pro-nginx:2.0.0-r11-b6e6362d` | `sha256:1ae0a7ef3aa361e64fb8d39c351b57d34e687e498f79472e8a3868af7567555c` | 93.439.447 |

La aplicación se construyó desde un `git archive` limpio; su escaneo de
secretos reportó cero hallazgos. App usa usuario `vinova` y Nginx `101:101`.

| Componente | CycloneDX / componentes / SHA-256 | SPDX / paquetes / SHA-256 |
|---|---|---|
| Aplicación | 163 / `B4198A554F84E4D047EEAC71BD4E9A0C8AB0E9E6796B55BF51AC29A8D5830A8B` | 164 / `495EC8ED4D653BCE1E4BD338358C409DA11585420556223B9F30E79C1CB6182D` |
| PostgreSQL | 47 / `E21E742547145BAF925FB5D86E41CF5CA1B527EA638270C2E5D527D32FBF7E05` | 48 / `0FF4B4410F4F4B2F82D13F958038CCBCC94350EE69E426EAD3E59181530B185C` |
| Redis | 21 / `3FB99E4C106CFB7F43DF9E69CFC0009741FADE87188476A863B5DC25503F67FA` | 22 / `FC635298D0C2D3470B0FEEF4E19E84D9366A7E6176BF218E5E8E9632D00F4076` |
| Nginx | 71 / `7D4C38179BC95845EA7FF6714382087D0823A7BB43CB8A91AB8E70C55FAC7C3F` | 72 / `7883BA0077D00A51BDD2B81F17B1867DF08C33707BF1A9C0881A1F592635D1F9` |

Las fuentes, bases e insumos principales están identificados, pero los índices
de paquetes externos pueden cambiar. R11 declara trazabilidad y reconstrucción
controlada, no reproducibilidad bit a bit futura.

## 7. Compatibilidad, backup y restore

En recursos Docker aislados se comprobó PostgreSQL 16.16, Redis 7.4.12 y las
108 migraciones Django. La prueba sintética creó 20 padres y 100 hijos,
preservó restricciones y rollback, y una segunda transacción esperó cerca de
2.010 ms por un bloqueo de fila antes de dejar el valor final en 2. Redis
superó SET/GET y recuperación AOF tras reinicio.

| Control | Resultado |
|---|---|
| Dump privado | `private/qa_reports/r11/backup-r11-compat.dump` |
| Tamaño | 847.389 bytes |
| SHA-256 | `04EE2E66F231C4F87C9A43A0358BB18482C5463CC0F369A3880A933F6F6F68F5` |
| `pg_dump` | 1.765 ms; 1.968 entradas de catálogo |
| Restore aislado | 19.549 ms en una segunda instancia/volumen |
| Verificación | 20/100 registros, 108 migraciones, bloqueo final 2 y cero FK huérfanas |

Los contenedores, redes y volúmenes temporales de compatibilidad fueron
retirados tras la prueba. El backup y el log permanecen como evidencia privada.

## 8. Staging local y smoke

Se levantó `vinova-r11-local` con las cuatro imágenes exactas, backend interno,
límites CPU/RAM, puertos exclusivamente en loopback, TLS autofirmado para
`localhost`, SRI y proveedores OFF. PostgreSQL, Redis, web, worker, beat y
Nginx alcanzaron estado saludable; `app_init` terminó con código 0. La
configuración efectiva mostró `DEBUG=False`, cookies seguras, hosts explícitos
y documentación API no pública.

La primera corrida, en puertos 18080/18443 y base URL `127.0.0.1`, falló 26
controles: el bot derivó HTTP sobre el puerto TLS no estándar y el origen no
coincidió con el CSRF de `localhost`. Se conservó el resumen
`deployment-smoke-20261129-164401-57ce7e35a588` (11 pass, 26 fail, 2 skip,
SHA-256 `80B315848BE22A31D559FE650B61099613F7CEA81AE36E68F7896D9241F23737`).

El override privado se corrigió a `127.0.0.1:80/443`, origen `localhost` y un
certificado sintético de 45 días. No se cambió código ni expectativa del bot.

| Evidencia final | Resultado |
|---|---|
| Ejecución | `deployment-smoke-20261129-164633-ab3c9bc111f5` |
| Estado | `passed`; `deployment_ready=true` para el alcance local |
| Controles | 38 aprobados, 0 advertencias, 0 fallos, 1 omitido |
| Duración | 277,391 s |
| SHA-256 de `summary.json` | `C9C15995155D9EC4D311A474CFB17B2A485E2B557E94B509440C56B201CC42E4` |

El skip opcional fue `security.private_download`: no existía un documento
privado visible. Las 14 cuentas de rol quedaron inactivas. Los contenedores y
redes se desmontaron, los seis volúmenes nombrados se preservaron y el runtime
sintético con sus secretos/certificados se eliminó. Esto no sustituye DNS,
cadena TLS confiable, monitorización ni almacenamiento de un staging real.

## 9. Simulación de integración con main

La simulación se hizo en un worktree temporal detached y se eliminó al cerrar:

- `origin/main`: `5246e42a3e810f2804c1d5bc0127a83338c90736`;
- ancestro común: `fbeaaf9d91488980c71e5cdcbc7a8fd64fcb4ef6`;
- estado simulado: 434 commits de integración y 2 de `main` exclusivos;
- conflicto real único: `README.md`, tratado como binario por Git;
- propuesta verificada: README vigente de integración más `LICENSE.md` de
  `main`; ambos hashes coincidieron con sus fuentes;
- `git diff --cached --check` global detectó whitespace histórico en 12
  archivos ajenos a R11; no se reescribieron evidencias históricas para
  ocultarlo.

La solución está preparada, pero el merge no se ejecutó. Requiere revisión de
la licencia, un gate posterior al merge y autorización específica. `main`
permaneció intacta.

## 10. QA, bloqueos y próxima acción

### QA ejecutada

- regresión de floors de seguridad y Compose: 12/12 aprobadas;
- `manage.py check --deploy --fail-level ERROR`: cero issues en el contenedor;
- `check_commercial_integrity`: aprobado;
- compatibilidad, restore, locks, AOF y smoke: aprobados según las secciones 7
  y 8;
- suite focal de seguridad, smoke, staging y documentación: 57 passed y 1 skip
  esperado en 22,04 s;
- Ruff completo, Django check, migraciones en seco y `git diff --check` de los
  cambios R11: aprobados;
- auditor bilingüe estricto: 686 módulos Python, 209 símbolos complejos, 302
  archivos web y 74 operativos, sin faltantes;
- `pip-audit` 2.10.1 sobre `requirements/production.lock`: cero
  vulnerabilidades conocidas;
- Compose production, staging, production+QA y QA CLI: configuración válida.

### Bloqueos externos o de decisión

1. El propietario debe decidir el origen/reutilización de GL-R10-01 a 08 y
   rotar únicamente los valores reales.
2. Seguridad debe mantener seguimiento de los 13 HIGH únicos de aplicación y
   reconstruir cuando Debian/Trivy publiquen correcciones compatibles.
3. Operaciones debe proporcionar staging real con DNS, TLS confiable,
   monitorización, almacenamiento, backup y restore.
4. SRI, proveedores, beta, revisión visual, pruebas humanas por rol y
   aceptación empresarial/jurídica continúan pendientes y no fueron simulados.
5. La promoción necesita una misión autorizada para revisar licencia, aplicar
   la resolución de README y repetir los gates afectados.

### Próxima acción exacta

Clasificar con el propietario los ocho posibles secretos y reemplazar los que
sean reales; después desplegar estas identidades exactas en un staging externo
con DNS/TLS confiable, repetir restore y smoke completo, y reevaluar la imagen
de aplicación con una base de vulnerabilidades vigente. Solo tras esos gates y
las aceptaciones externas corresponde autorizar la integración preparada con
`main`; producción requiere una autorización separada y expresa.
