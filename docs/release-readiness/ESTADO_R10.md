# VINOVA PRO — Estado de cierre R10

> **Propósito:** registrar la identidad, las pruebas, los riesgos y la decisión
> de promoción del candidato técnico R10. **Alcance:** artefactos construidos
> desde `integration/lite-pro`, validación automatizada en staging local aislado
> y evaluación de promoción a `main`; no comprende despliegue productivo.
> **Audiencia:** propietario, Desarrollo, QA, Seguridad, Operaciones y
> responsables de aceptación empresarial. **Actualización:** 29-nov-2026.

## Índice

1. [Veredicto ejecutivo](#1-veredicto-ejecutivo)
2. [Checkpoint y cambios](#2-checkpoint-y-cambios)
3. [Identidad del candidato](#3-identidad-del-candidato)
4. [Seguridad y cadena de suministro](#4-seguridad-y-cadena-de-suministro)
5. [Clasificación de posibles secretos](#5-clasificación-de-posibles-secretos)
6. [Staging local y smoke](#6-staging-local-y-smoke)
7. [Continuidad](#7-continuidad)
8. [SRI y límites tributarios](#8-sri-y-límites-tributarios)
9. [Evaluación de promoción a main](#9-evaluación-de-promoción-a-main)
10. [Bloqueos y próxima acción](#10-bloqueos-y-próxima-acción)

## 1. Veredicto ejecutivo

El candidato R10 construido desde `b985c03c` **aprobó la validación técnica
automatizada en staging local aislado**: 35 controles aprobados, cero fallos y
un control opcional omitido por ausencia de un documento privado visible. El
artefacto, sus SBOM, los escaneos y el backup quedaron identificados mediante
digest o SHA-256.

El veredicto de promoción es **NO APTO TODAVÍA** para `main` y producción. No se
autoriza merge ni despliegue porque permanecen riesgos altos o críticos en
imágenes oficiales de terceros, ocho posibles credenciales locales requieren
decisión del propietario, la validación TLS fue local y autofirmada, y siguen
pendientes staging real, proveedores, validación SRI, revisión legal,
aceptación humana y beta. Este cierre no declara `PRODUCTION READY`.

## 2. Checkpoint y cambios

| Campo | Estado R10 |
|---|---|
| Bloque | Cierre de seguridad, artefacto identificable y staging local |
| Resultado | Validación local aprobada; promoción bloqueada |
| Base remota previa | `a68332918cc88f17bfaa866e33e49b355e3d48ea` |
| Corrección de build | `6c34acaf` — normalización LF del entrypoint Nginx |
| Fuente final del artefacto | `b985c03c29db780f2815586e9c22287b5ff8335e` |
| Corrección de smoke | `b985c03c` — flujos, cookies, recursos y datos sintéticos |
| Documentación | Este checkpoint; el commit de cierre se consulta en el HEAD remoto |
| SRI y proveedores | OFF; no se usaron servicios reales ni credenciales de pago |
| Producción y `main` | No modificados |

La corrección Nginx responde a un defecto reproducido: un contexto generado en
Windows conservaba CRLF en el shebang y el contenedor no podía ejecutar el
entrypoint. El Dockerfile normaliza el archivo durante el build y una regresión
impide retirar esa garantía.

El smoke externo fue alineado con los flujos reales sin debilitar permisos:
selecciona el formulario de autenticación correcto, gestiona el consentimiento
opcional, interpreta las cookies `__Host-`, evita sondear URI `data:` o `blob:`,
usa campos sintéticos válidos y trata el endpoint SRI ausente como aislamiento
esperado cuando el módulo está desactivado.

## 3. Identidad del candidato

### Artefactos propios

| Componente | Etiqueta | Identidad OCI exacta | Usuario |
|---|---|---|---|
| Aplicación | `vinova-pro:2.0.0-r10-b985c03c` | `sha256:95ee1160ec39d38bc9188cbd377aff628072db2dbb146f2911041cbd7e200cc9` | `vinova` |
| Nginx | `vinova-pro-nginx:2.0.0-r10-b985c03c` | `sha256:20c58d3f15f63d11e548a9da811ea38b2ead74005a989266ade055a17a22b256` | `101:101` |

Ambas imágenes declaran `org.opencontainers.image.revision=b985c03c`. La
aplicación mide 767.857.556 bytes y Nginx 84.847.924 bytes según la inspección
local. El entrypoint de Nginx fue verificado con shebang LF y el contenedor
inició saludable.

### Bases fijadas

| Uso | Referencia fijada |
|---|---|
| Python | `python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016` |
| Nginx | `ghcr.io/nginx/nginx-unprivileged:1.30.7-alpine3.24@sha256:0c53a1f2890c3526bfd201440f0fd3970e5b78f80630f58284aad0d34b5ec7bd` |
| PostgreSQL | `postgres@sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d` |
| Redis | `redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe` |

### SBOM CycloneDX

| Artefacto | Componentes | Bytes | SHA-256 del SBOM |
|---|---:|---:|---|
| Aplicación | 163 | 306.287 | `BEC58EAB72AD662C9940A4E1328DFB57EB61F3339DC0C37BCA5F2C3B5E6E45CB` |
| Nginx | 71 | 124.558 | `BF5BDB95FE5030E2D532B3E56A9FA7D3F34FC1C28290BA25F5BA8988878CAE81` |
| PostgreSQL | 51 | 83.541 | `18B744A48616C7B1AA7752686880FCF4E3F115364D937A44AA8AC01FF0362163` |
| Redis | 21 | 36.296 | `D3D6725C12982DFB2A34654F7BA7902BD105DBCFD91D8E1ED69FCBFA052E8C2A` |

Los requisitos Python y las imágenes base están fijados, pero `apt` y `apk`
todavía resuelven paquetes desde el estado vigente de sus repositorios. Por
ello, el proceso es trazable y repetible por fuente y bases, pero **no se afirma
reproducibilidad bit a bit** de builds futuros.

## 4. Seguridad y cadena de suministro

Los escaneos se realizaron con Trivy 0.76.2 fijado por digest
`sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb`
y su base vigente el 29-nov-2026.

| Imagen exacta | Critical | High | Medium | Low | Unknown | Con corrección indicada | Decisión |
|---|---:|---:|---:|---:|---:|---:|---|
| Aplicación R10 | 0 | 56 | 95 | 103 | 16 | 0 | Riesgo residual sin versión corregida reportada |
| Nginx R10 | 0 | 0 | 7 | 4 | 0 | 11 | Rebuild oficial pendiente |
| PostgreSQL 16.16 | 1 | 32 | 40 | 10 | 1 | 84 | Bloqueante |
| Redis 7.4.12 | 0 | 2 | 7 | 6 | 0 | 15 | Bloqueante |

El hallazgo crítico de PostgreSQL es `CVE-2025-68121` en Go stdlib 1.24.6,
corregido según Trivy en 1.24.13 o 1.25.7. Redis incluye
`CVE-2026-124709` en `libcrypto3` y `libssl3` 3.5.9-r0, corregido en r2. Son
imágenes oficiales de terceros, pero esa procedencia no elimina el riesgo. R10
no acepta unilateralmente estos hallazgos ni fabrica imágenes paralelas sin una
decisión de mantenimiento.

El escaneo de secretos de la imagen final de aplicación reportó cero
hallazgos. Los reportes detallados permanecen en evidencia privada ignorada por
Git; este documento publica conteos e identidades, no contenido sensible.

## 5. Clasificación de posibles secretos

Gitleaks 8.30.1 produjo 38 coincidencias en el árbol local: 30 referencias
`GPG_KEY` dentro de reportes Trivy fueron clasificadas como falsos positivos
probables y ocho requieren revisión. Ninguna de las ocho rutas está versionada,
ninguna tuvo coincidencia en el historial Git examinado y no se demostró
publicación externa. Los valores no se reproducen aquí.

| ID | Ruta ignorada | Categoría de clave | Riesgo | Tratamiento requerido |
|---|---|---|---|---|
| GL-R10-01 | `.env` | `SECRET_KEY` | Medio | Rotar si es real, reutilizada o compartida |
| GL-R10-02 | `.env` | `VINOVA_API_TOKEN_PEPPER` | Medio | Rotar si es real, reutilizada o compartida |
| GL-R10-03 | `.env.staging` | `SECRET_KEY` | Alto | Reemplazar antes de staging real |
| GL-R10-04 | `.env.staging` | `POSTGRES_PASSWORD` | Alto | Reemplazar antes de staging real |
| GL-R10-05 | `.env.staging` | `REDIS_PASSWORD` | Alto | Reemplazar antes de staging real |
| GL-R10-06 | `.env.staging` | `VINOVA_API_TOKEN_PEPPER` | Alto | Reemplazar antes de staging real |
| GL-R10-07 | `private/qa_reports/r14-stack.env` | `SECRET_KEY` | Medio | Regenerar si se reutilizará |
| GL-R10-08 | `private/qa_reports/r14-stack.env` | `VINOVA_API_TOKEN_PEPPER` | Medio | Regenerar si se reutilizará |

La ausencia de evidencia de exposición no demuestra que una credencial siga
siendo segura. El propietario debe confirmar origen y reutilización; solo
entonces corresponde rotar o descartar cada valor sin divulgarlo.

## 6. Staging local y smoke

Se levantó un stack aislado `vinova-r10-local` con backend interno, único puerto
host `127.0.0.1:18443`, certificado autofirmado para `localhost`, límites de
recursos, SRI OFF, respaldos automáticos OFF y proveedores externos OFF. App,
Nginx, PostgreSQL, Redis, worker y beat alcanzaron estado saludable.

Los endpoints `/nginx-health`, `/health/live/`, `/health/ready/`, `/`,
`/citas/` y los recursos estáticos versionados respondieron 200. Se observaron
CSP, HSTS de 3.600 segundos, `X-Frame-Options: DENY`, `nosniff`, política de
referencia y política de permisos. La configuración efectiva confirmó
`sri_enabled=False`; el 404 del endpoint SRI fue el aislamiento esperado.

| Evidencia final | Resultado |
|---|---|
| Ejecución | `deployment-smoke-20261129-112824-dc52dea003ba` |
| Estado | `passed`; `deployment_ready=true` dentro del alcance seleccionado |
| Controles | 35 aprobados, 0 advertencias, 0 fallos, 1 omitido |
| Duración | 275,094 s |
| Roles | 13 roles activos evaluados; matriz de 468 celdas |
| Cuenta adicional | 1 usuario inactivo comprobado |
| SHA-256 de `summary.json` | `D2F3B3408DF7503406E6BC9D46627615D63C94B613408079F4DFCCAA866B82C0` |

El único omitido fue `security.private_download`, opcional, porque no existía
un documento privado visible. Los recursos sintéticos creados por el smoke
fueron archivados, cancelados o anulados mediante los flujos del producto. Las
14 cuentas técnicas quedaron inactivas.

El escenario TLS se excluyó deliberadamente del gate final: el entorno local
usa un certificado autofirmado y no expone un puerto HTTP para probar redirección
HTTP→HTTPS. Por tanto, la ejecución usó `tls_verification=false`; DNS, cadena de
confianza, renovación, redirección y configuración perimetral deben validarse
en staging real.

El stack fue desmontado sin eliminar volúmenes. Los secretos efímeros y
contextos temporales se eliminaron; reportes y backup privados se conservaron
fuera de Git.

## 7. Continuidad

Antes del backup se ejecutó la comprobación de integridad comercial con
resultado «Integridad comercial validada». El dump final, posterior a la
desactivación de las cuentas técnicas, presenta:

| Control | Resultado |
|---|---|
| Archivo privado | `private/qa_reports/r10/backup-r10-b985c03c.dump` |
| Tamaño | 1.020.468 bytes |
| SHA-256 | `788DD7A20503A60DC051C81142A8FF2CC086ACE90CED35F825120AD66C96B8E7` |
| `pg_dump` | Completado en 0,941 s |
| `pg_restore -l` | Aprobado; 1.954 entradas |

Este control confirma formato y catálogo del backup R10, no una restauración
completa. La restauración temporal integral y la comprobación de integridad ya
fueron aprobadas en VINOVA LAB post-R9 y permanecen como evidencia histórica
separada. Siguen pendientes restore en infraestructura real, custodia externa,
PITR y recuperación ante desastre autorizada.

## 8. SRI y límites tributarios

SRI permanece desactivado. La revisión de la fuente oficial identificó como
vigente la ficha técnica de comprobantes electrónicos Offline v2.34, actualizada
en julio de 2026. Su sección 6.8 mantiene RSA-SHA1, clave de 2.048 bits, PKCS#12,
XAdES-BES y pruebas obligatorias en el ambiente de certificación del SRI.

- [Facturación electrónica — SRI](https://www.sri.gob.ec/web/intersri/facturacion-electronica)
- [Ficha técnica Offline v2.34 — SRI](https://www.sri.gob.ec/o/sri-portlet-biblioteca-alfresco-internet/descargar/fbb05cf5-32f2-4cc3-bc8a-b539c9e0ed74/FICHA%2BTECNICA%2BCOMPROBANTES%2BELECTRO%EF%BF%BDNICOS%2Boffline.pdf)
- [Registro de proveedores de facturación electrónica — SRI](https://www.sri.gob.ec/detalle-noticias?idnoticia=1318&marquesina=1)

El valor RSA-SHA1 por defecto conserva compatibilidad con el documento oficial,
pero SHA-1 constituye un riesgo criptográfico residual. Antes de habilitar SRI
se requiere criterio tributario y de seguridad especializado, certificado real
protegido, pruebas en certificación, verificación de XSD/firma/autorización y
confirmación de las obligaciones para proveedores introducidas por la
Resolución NAC-DGERCGC26-00000027. R10 no declara cumplimiento legal.

## 9. Evaluación de promoción a main

Al evaluar las referencias remotas del 29-nov-2026:

- `integration/lite-pro` remoto estaba en
  `a68332918cc88f17bfaa866e33e49b355e3d48ea` antes de publicar R10;
- `main` estaba en `5246e42a3e810f2804c1d5bc0127a83338c90736`;
- el ancestro común era `fbeaaf9d91488980c71e5cdcbc7a8fd64fcb4ef6`;
- el candidato estaba 431 commits por delante y 2 por detrás de `main`;
- `git merge-tree --write-tree origin/main b985c03c` detectó un conflicto real
  en `README.md`;
- los dos commits exclusivos de `main` eran una ampliación del README y la
  creación de `LICENSE.md`.

La promoción automática no es segura ni fast-forward. Resolver el conflicto
requiere una misión explícita de integración, revisión de licencia y repetición
de los gates afectados. R10 no modifica `main`.

## 10. Bloqueos y próxima acción

### Bloqueos externos o de decisión

1. El propietario debe clasificar y, cuando corresponda, rotar los ocho
   posibles secretos antes de cualquier staging real.
2. Seguridad debe exigir rebuilds oficiales corregidos de PostgreSQL, Redis y
   Nginx, o elevar una decisión formal sin ocultar CVE.
3. Operaciones debe proporcionar staging real con DNS, TLS confiable,
   redirección HTTP→HTTPS, monitorización, almacenamiento, backup y restore.
4. Especialistas deben validar SRI, certificado, proveedor, normativa y pruebas
   oficiales antes de activar el módulo.
5. Siguen reservadas la revisión visual del propietario, pruebas humanas por
   rol, beta real y aceptación empresarial/jurídica.
6. La reconciliación con `main` debe resolver el conflicto de README y revisar
   `LICENSE.md` en una misión autorizada; no se debe forzar el merge.

### Próxima acción exacta

Confirmar con el propietario el origen o reutilización de GL-R10-01 a
GL-R10-08 y rotar únicamente los valores reales; después seleccionar nuevas
imágenes oficiales sin hallazgos críticos/altos corregibles, reconstruir desde
el commit publicado, fijar nuevos digests y repetir Trivy, SBOM, restore y smoke
completo en un staging con DNS/TLS confiable. Solo con esos gates y las
aceptaciones externas puede abrirse una misión separada para reconciliar
`integration/lite-pro` con `main`.
