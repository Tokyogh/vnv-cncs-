# VINOVA PRO — Informe técnico para sustentación

> **Propósito:** consolidar evidencia auténtica de R9 y VINOVA LAB para la
> sustentación del 29 de noviembre de 2026. **Alcance:** código de
> `integration/lite-pro`, laboratorio sintético local y artefactos citados.
> **Audiencia:** tribunal académico, propietario, Desarrollo, QA, Seguridad y
> Operaciones. Este informe no autoriza producción ni sustituye validaciones
> humanas, legales, tributarias o de infraestructura real.

## Índice

1. [Veredicto ejecutivo](#1-veredicto-ejecutivo)
2. [Contexto y arquitectura](#2-contexto-y-arquitectura)
3. [Trazabilidad del laboratorio](#3-trazabilidad-del-laboratorio)
4. [Pruebas funcionales](#4-pruebas-funcionales)
5. [Rendimiento](#5-rendimiento)
6. [Seguridad](#6-seguridad)
7. [Continuidad](#7-continuidad)
8. [Correcciones aplicadas](#8-correcciones-aplicadas)
9. [Limitaciones y promoción](#9-limitaciones-y-promoción)
10. [Conclusiones](#10-conclusiones)

## 1. Veredicto ejecutivo

VINOVA PRO es una plataforma funcional, modular, monocompañía y multisucursal
que evolucionó desde el MVP VINOVA LITE. R9 conserva su cierre publicado y el
laboratorio posterior añadió evidencia de carga, resiliencia, restauración,
seguridad y validación generativa. La repetición con Gunicorn eliminó los 14
rechazos iniciales observados con `runserver`: 745 solicitudes y 0 errores.

El resultado defendible es **validación técnica local satisfactoria con riesgos
residuales documentados**. No es una declaración de `PRODUCTION READY`.

## 2. Contexto y arquitectura

La implementación confirmada usa Django y Python, PostgreSQL, Redis, Celery,
Docker, Nginx, templates HTML/CSS/JavaScript y almacenamiento privado. Expone
portal público, portal cliente, Staff y administración; incorpora CRM,
vehículos, inventario por sucursal, ventas, facturación interna, documentos,
analítica propia, auditoría, RBAC, ownership y aislamiento por sucursal.

`web_carros/` permanece como referencia LITE de solo lectura y no fue modificado.
SRI, GA4 y proveedores opcionales permanecen desactivados por defecto.

## 3. Trazabilidad del laboratorio

| Fase | Objetivo real verificado | Estado | Evidencia principal | Limitación |
|---|---|---|---|---|
| LAB-00/01 | Infraestructura aislada y datos sintéticos deterministas | Aprobado | Compose LAB, migraciones, conteos e integridad | No usa datos reales |
| LAB-02 | Telemetría de host, app, DB, Redis y k6 | Ejecutado | CSV muestreado cada 2 s | No es observabilidad productiva |
| LAB-03 | Carga pública de 1, 5, 10 y 25 VU | Condicionado | `lab03-analysis.json` y métricas k6 | `runserver`; 14 rechazos iniciales a 25 VU |
| LAB-04 | Reinicio de Redis, PostgreSQL y app | Aprobado | `lab04-resilience.jsonl` | Reinicios locales, no caos distribuido |
| LAB-05 | Dump, restore temporal e integridad | Aprobado | `lab05-backup-restore.jsonl` | No valida PITR ni almacenamiento externo |
| LAB-06 | Gitleaks, lockfile y smoke público/protegido | Aprobado en alcance | Resultados LAB-06 | Smoke anónimo |
| LAB-07 | SAST, dependencias, imágenes y ZAP | Condicionado | Resumen LAB-07 y reportes originales | ZAP pasivo; riesgos de imágenes y SRI |
| LAB-08 | Generación determinista, cobertura y regresión | Aprobado | Resumen LAB-08 | Cobertura dirigida de validadores: 34,41 % |
| LAB-09 | Análisis temporal de rechazos | Aprobado | `lab09-connection-refused-analysis.json` | Causa inicialmente inferida, no demostrada |
| Validación Codex | Gunicorn, remediación y artefacto actual | Aprobado local | `lab10-r10-*` y Trivy final | 1 CPU, 512 MiB; no staging |

Los resultados reportados se contrastaron con JSON, JSONL, consolas, hashes,
scripts y reportes originales en `C:\VINOVA-LAB-OPENCODE`. No se reconstruyó el
laboratorio ni se sumaron ejecuciones repetidas como casos únicos.

## 4. Pruebas funcionales

### R9, cierre histórico publicado

- 17/17 controles integrales aprobados.
- 2.989 pruebas backend aprobadas, 55 omitidas y 2 advertencias registradas.
- 153/153 E2E: 51 Chromium, 51 Firefox y 51 WebKit.
- `pip-audit`, Gitleaks del archivo versionado, Ruff y gates de release aprobados
  en el alcance documentado por R9.

### VINOVA LAB, evidencia posterior separada

- 214/214 pruebas generativas deterministas aprobadas, semilla `20261129`.
- 2.162 regresiones dirigidas aprobadas y 2 omitidas.
- QA posterior a las correcciones: 5/5 controles; el smoke incluido aprobó
  58/58 pruebas.
- Regresión focalizada final: 38/38 aprobadas.
- Ruff y auditor bilingüe estricto: aprobados.

R9 y LAB se presentan por separado porque comparten parte del código y no
constituyen un total de casos únicos.

## 5. Rendimiento

| Servidor | VU | Solicitudes | req/s | p50 ms | p95 ms | p99 ms | Errores |
|---|---:|---:|---:|---:|---:|---:|---:|
| `runserver` | 1 | 25 | 1,66 | 75,97 | 132,65 | 225,66 | 0 |
| `runserver` | 5 | 150 | 7,05 | 103,48 | 593,41 | 700,14 | 0 |
| `runserver` | 10 | 400 | 14,79 | 89,44 | 495,91 | 738,97 | 0 |
| `runserver` | 25 | 710 | 20,94 | 579,90 | 1.541,31 | 1.701,44 | 14 |
| Gunicorn, artefacto corregido | 25 | 745 | 20,94 | 473,09 | 1.595,90 | 4.243,04 | 0 |

Los 14 fallos originales fueron las primeras peticiones, dentro de 11,79 ms;
la primera respuesta 200 llegó 853,24 ms después. No hubo HTTP 5xx. Gunicorn se
inició y esperó salud antes de k6: produjo 1.490/1.490 checks y salud `ready` 200
posterior. Esto respalda una carrera de arranque/aceptación de `runserver`, no un
defecto sostenido de VINOVA.

Las condiciones no son idénticas: Gunicorn se limitó a 1 CPU y 512 MiB. La RAM
observada fue 186–234 MiB durante la campaña medida; el smoke final llegó a
261 MiB. No se capturó un máximo continuo de CPU, por lo que no se inventa ese
dato. El p99 de Gunicorn fue superior y debe conservarse como riesgo de cola,
aunque p95 cumplió el umbral de 5 s y no hubo errores.

![Latencia p95 por concurrencia](evidencias-lab/latencia-p95.svg)

![Throughput por concurrencia](evidencias-lab/throughput.svg)

![Errores por escenario](evidencias-lab/errores.svg)

## 6. Seguridad

| Control | Resultado verificado | Interpretación |
|---|---|---|
| `pip-audit` | 55 dependencias, 0 vulnerabilidades | Alcance del lock productivo |
| Trivy lockfile | 55 paquetes, 0 vulnerabilidades | No cubre SO de imágenes |
| Bandit | 3.336 hallazgos; 2 HIGH B324 | SHA-1 en firma SRI; módulo OFF |
| Gitleaks | 38 locales ignorados, 0 versionados; historial 0 | 8 requieren revisión; 30 `GPG_KEY` probables falsos positivos |
| ZAP baseline | 544 URL, 61 PASS, 6 INFO, 0 FAIL/WARN | Pasivo, anónimo y sobre servidor de desarrollo |
| Imagen app final | 270 hallazgos: 0 CRITICAL, 56 HIGH, 95 MEDIUM, 103 LOW, 16 UNKNOWN | 0 con versión corregida disponible |
| Nginx construido | 11: 0 CRITICAL/HIGH, 7 MEDIUM, 4 LOW | Revisar revisiones Alpine futuras |

### SRI y SHA-1

Bandit señaló `apps/sri_integration/xml_signing.py:60` y `:66`. El riesgo es
colisión criptográfica al usar SHA-1, pero la integración está desactivada y no
opera sin certificado privado y habilitación explícita. La [ficha técnica
oficial SRI v2.34](https://www.sri.gob.ec/web/intersri/facturacion-electronica)
vigente en julio de 2026 exige XAdES-BES y su sección 6.8 especifica RSA-SHA1.
Cambiar unilateralmente a SHA-256 rompería compatibilidad potencial. No se
suprimió Bandit ni se activó SRI; la salida requiere certificación oficial.

### Gitleaks

Los ocho casos a revisar son nombres de clave en `.env`, `.env.staging` y un
snapshot privado de QA: tres `SECRET_KEY`, tres `VINOVA_API_TOKEN_PEPPER`, una
`POSTGRES_PASSWORD` y una `REDIS_PASSWORD`. Todos están ignorados y no
versionados; no se copiaron valores ni se demostró exposición externa. Deben
rotarse y revocarse solo si el propietario confirma que son reales o reutilizados.

### Imágenes

- PostgreSQL actual redujo 114→84 hallazgos y 54→32 HIGH, pero conserva 1
  CRITICAL en la imagen oficial; el proveedor aún debe publicar un rebuild que
  incorpore las revisiones disponibles.
- Redis actual redujo 24→15 y 5→2 HIGH con la misma limitación de rebuild.
- La base Python trixie actual eliminó los 2 CRITICAL observados en la referencia
  bookworm. El artefacto de aplicación instaló además las tres revisiones Debian
  corregibles y quedó con 0 hallazgos corregibles.
- Nginx conservó su imagen personalizada con 0 HIGH/CRITICAL; cambiar solo el tag
  base aumentaba el conteo HIGH sin reconstruir sus paquetes fijados.

## 7. Continuidad

- Redis, PostgreSQL y aplicación reiniciaron con cinco endpoints 200 y los
  mismos conteos sintéticos.
- `pg_dump` custom produjo 938.844 bytes, 1.969 elementos y SHA-256
  `D46EE571EEDAD33271779EA1E0611CA81831B92E27FD19A8E0E8FC880432B5FE`.
- El dump se restauró en `vinova_lab_restore_test`; los 17 conteos y la integridad
  comercial coincidieron y la base temporal se eliminó.
- Dump/listado tomó aproximadamente 1,08 s; restore, 23,43 s; verificación hasta
  integridad, 27,66 s desde la creación de la base temporal.

No se validaron PITR, retención externa, cifrado del backup, RPO/RTO productivos
ni recuperación ante desastre real.

## 8. Correcciones aplicadas

1. Se actualizaron digest reproducibles de Python, PostgreSQL y Redis.
2. Se instalaron revisiones Debian Security de `libzstd1`, `passwd` y
   `login.defs`; Trivy pasó de 3 corregibles a 0 en la imagen de aplicación.
3. Se detectó que la imagen histórica R6 no contenía `phonenumbers`; se construyó
   el artefacto actual desde el lock vigente y Gunicorn arrancó correctamente.
4. Se excluyeron `VINOVA_IMAGENES_TESIS/` y `VINOVA_EVIDENCIAS_TESIS.zip` del
   contexto Docker; se añadió una regresión para impedir su reintroducción.
5. Se cerró la incertidumbre de carga con Gunicorn y 0 errores a 25 VU.

La corrección focal está en `96eacaaa`. No se modificaron `web_carros/`,
`nd.txt`, datos reales, políticas RBAC, SRI real ni infraestructura productiva.

## 9. Limitaciones y promoción

Siguen pendientes staging, DNS/TLS, monitorización productiva, capacidad formal,
proveedores reales, backup operativo externo, pruebas autenticadas de DAST,
pentest autorizado, SRI/certificados, revisión legal, revisión visual humana y
beta por roles. Los 56 HIGH sin parche de la imagen de aplicación y los riesgos
de las imágenes oficiales deben reevaluarse con bases Trivy vigentes.

**Evaluación de `main`: no promover automáticamente.** La rama de integración
puede publicarse para revisión técnica, pero `main` no equivale a producción. La
promoción requiere decisión explícita del propietario después de revisar riesgos,
artefacto inmutable y gates externos.

## 10. Conclusiones

- **Plataforma funcional:** sí, dentro del alcance implementado y probado.
- **Validación técnica local:** sí, R9 y regresiones posteriores aprobadas.
- **Pruebas empresariales experimentales:** sí, con datos sintéticos y límites
  claramente documentados.
- **Preparación para producción:** incompleta; no autorizada ni declarada.

La evidencia permite sustentar que VINOVA PRO superó su MVP y cuenta con una
arquitectura empresarial comprobada localmente. También permite defender con
honestidad qué falta: infraestructura real, aceptación humana, compatibilidad
tributaria certificada y resolución/aceptación formal de riesgos residuales.
