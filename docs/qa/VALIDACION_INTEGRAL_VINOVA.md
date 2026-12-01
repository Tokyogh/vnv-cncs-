# Validación integral de VINOVA — R13

> **Propósito:** consolidar la evidencia técnica verificable de R13 y separar
> resultados locales, antecedentes reutilizados, riesgos residuales y gates
> externos. **Alcance:** código de `integration/lite-pro` evaluado en el commit
> `38a3395c9ec9d931fde74953f961fb187eae87e9`, imágenes locales exactas y
> evidencias fechadas hasta el 30 de noviembre de 2026 (UTC-5). **Audiencia:**
> tribunal académico, propietario, desarrollo, QA, Seguridad y Operaciones.
> Este documento no certifica producción, cumplimiento jurídico, autorización
> tributaria ni satisfacción humana.

## Índice

1. [Veredicto y método](#1-veredicto-y-método)
2. [Entorno y candidato](#2-entorno-y-candidato)
3. [Validación funcional](#3-validación-funcional)
4. [Defectos corregidos](#4-defectos-corregidos)
5. [Ciberseguridad](#5-ciberseguridad)
6. [Rendimiento](#6-rendimiento)
7. [Concurrencia, resiliencia y backups](#7-concurrencia-resiliencia-y-backups)
8. [Satisfacción humana](#8-satisfacción-humana)
9. [Tabla 1 para la tesis](#9-tabla-1-para-la-tesis)
10. [Tabla 4 para la tesis](#10-tabla-4-para-la-tesis)
11. [Matriz de cobertura](#11-matriz-de-cobertura)
12. [Limitaciones y próximas validaciones](#12-limitaciones-y-próximas-validaciones)

## 1. Veredicto y método

R13 ejecutó pruebas nuevas cuando el código vigente o la evidencia faltante lo
exigían y reutilizó resultados originales cuando el cambio posterior no
afectaba su alcance. No se suman campañas superpuestas como si fueran casos
únicos. El resultado local es:

- **2.997 pruebas backend aprobadas**, 66 omitidas justificadamente y cero
  fallos en la corrida final de 156,65 s;
- **156/156 E2E aprobadas**: 52 Chromium, 52 Firefox y 52 WebKit, sin skips;
- Django checks, migraciones, Ruff, auditor bilingüe y plantillas Nginx
  aprobados;
- cero fallos conocidos abiertos en las suites automatizadas obligatorias del
  alcance documentado;
- riesgos de cadena de suministro y gates externos todavía abiertos, por lo que
  el candidato **no es `PRODUCTION READY`**.

Los 66 skips backend no se ocultaron: 52 corresponden a E2E ejecutadas por su
runner dedicado, 9 requieren locks PostgreSQL reales y 5 dependen de Linux,
ClamAV, un XSD oficial, Mailpit o una precondición específica. Las pruebas de
concurrencia PostgreSQL y restore también cuentan con evidencia aislada previa
vigente, descrita en la sección 7.

## 2. Entorno y candidato

| Elemento | Valor evaluado |
|---|---|
| Rama | `integration/lite-pro` |
| Commit funcional final | `38a3395c9ec9d931fde74953f961fb187eae87e9` |
| Sistema anfitrión | Windows, Docker Desktop 29.8.2 |
| Python / Django / Pytest | 3.12.10 / 5.2.16 / 9.1.1 |
| Playwright | 1.60.0; Chromium, Firefox y WebKit |
| Aplicación | `vinova-pro:2.0.0-r13-38a3395c`, ID `sha256:228f1e1a1e1e8e4b630232c4221447ea6037f7ac5a21d505125028ab9f590197`, 767.995.598 bytes, usuario `vinova` |
| Nginx | `vinova-pro-nginx:2.0.0-r13-38a3395c`, ID `sha256:1991e01f465db8b10c27baf2092069091bd92a8207b2efe036ed919c46ee2117`, 93.443.642 bytes, usuario `101:101` |
| PostgreSQL / Redis | Imágenes exactas R11, versiones 16.16 y 7.4.12, reescaneadas en R13 |
| SBOM aplicación | CycloneDX: 163 componentes, SHA-256 `98B26855A30C3BFB72A353A9AF139490D6B73579C330937D8AAD0C4D78090A5B`; SPDX: 164 paquetes, SHA-256 `CA23D4EA99668BD878F0DC413F20C88475BA6917437F43A80F31B63CA60EEB88` |

Los workers usan la misma imagen de aplicación; no existe una imagen de código
independiente que deba contarse dos veces. El logotipo oficial
`static/img/branding/VINOVA.svg` conserva su SVG original de 4.110 bytes y
SHA-256 `53E68B2D8150F3995AE06B25C2E4D54E5EC412C548DC863F7942A7DC4A849A7E`.

## 3. Validación funcional

### 3.1 Backend y gates

| Control | Resultado final |
|---|---|
| Pytest integral | 2.997 passed, 66 skipped, 0 failed |
| Django `check` | 0 issues |
| Migraciones | `makemigrations --check --dry-run`: sin cambios; advertencia esperada porque `db` resuelve dentro de Compose |
| Ruff integral | PASS |
| Auditor bilingüe | 690 módulos Python, 210 símbolos complejos, 240 HTML, 54 CSS, 8 JS y 74 archivos operativos; cero faltantes |
| Nginx HTTP/HTTPS | Templates válidos dentro de contenedor Linux con Nginx y OpenSSL |

La suite cubrió autenticación, registro, MFA, sesiones, recuperación, RBAC,
ownership, aislamiento por sucursal, empresa, clientes, vehículos, inventario,
CRM, leads, ventas, facturación, citas, documentos, notificaciones, reportes,
analítica, API, importaciones, continuidad, privacidad, portal público, portal
cliente, Staff y administración.

### 3.2 Navegadores

| Navegador | Passed | Failed | Skipped | Duración |
|---|---:|---:|---:|---:|
| Chromium | 52 | 0 | 0 | 1.103,703 s |
| Firefox | 52 | 0 | 0 | 1.386,953 s |
| WebKit | 52 | 0 | 0 | 1.604,094 s |
| **Total** | **156** | **0** | **0** | campañas separadas |

Las pruebas incluyen accesibilidad, teclado, responsive, roles, branch IDOR,
flujos comerciales, documentos, seguridad, portal, mapas, citas, aprobaciones,
GA4 consentido, BI y branding R12. La matriz responsive automatizada cubre 320,
360, 375, 390, 430, 768, 1024 y 1440 px según el escenario.

La identidad visible fue comprobada en código y navegador: marca `VINOVA`, logo
clicable y proporcional, navegación pública simplificada, “Nosotros” y
“Servicios” fuera de la navbar principal, y ausencia de indicadores técnicos
de release o textos visibles obsoletos en las superficies vigentes.

## 4. Defectos corregidos

R13 no cambió reglas de negocio. Corrigió problemas reproducidos durante la
certificación y añadió regresiones:

1. cierre no determinista de procesos Playwright en Firefox/WebKit;
2. carreras de navegación en filtros de vehículos y confirmación F19;
3. restauración de foco del drawer móvil para teclado;
4. aserciones E2E obsoletas respecto del contrato vigente;
5. cookie CSRF de producción no marcada HttpOnly;
6. versión de Nginx expuesta y CORP demasiado amplio (`same-site`);
7. CSS/JavaScript MapLibre fijados por versión pero sin integridad SRI.

El cierre de procesos quedó bajo ownership explícito, las navegaciones esperan
el evento real y MapLibre 4.7.1 ahora usa SHA-384 y `crossorigin="anonymous"`.
La integración tributaria SRI permaneció desactivada; “integridad SRI” en este
párrafo significa *Subresource Integrity* del navegador, no activación fiscal.

## 5. Ciberseguridad

### 5.1 Herramientas realmente ejecutadas

| Herramienta | Versión | Alcance | Resultado |
|---|---:|---|---|
| Bandit | 1.9.4 | `apps`, `config`, `scripts`, `tests` | 2 High, 30 Medium, 4.241 Low; clasificados abajo |
| Trivy | 0.76.2, imagen fijada por digest | app, Nginx, PostgreSQL y Redis | app: 0 Critical, 56 High/13 CVE únicos, 92 Medium, 106 Low, 16 Unknown; otras tres: 0 vulnerabilidades |
| Gitleaks | 8.30.1 | 440 commits y archivos locales seleccionados | historial: 0; locales ignorados: 8 posibles secretos, sin imprimir valores |
| pip-audit | 2.10.1 | 55 dependencias de `production.lock` | 0 vulnerabilidades conocidas |
| OWASP ZAP | 2.17.0 | baseline pasivo, público y anónimo sobre LAB local | 132 URL, 0 FAIL, 61 PASS, 7 reglas WARN/INFO clasificadas |
| Semgrep | no instalado | disponibilidad local | **NO EVALUADO**; no se instaló ni se transfirió código |
| Strix | no instalado | disponibilidad y autorización | **NO EVALUADO**; no se requirió proveedor/LLM externo |

Hypothesis tampoco estaba instalado y no se atribuye a R13. Las 214 pruebas
generativas históricas de VINOVA LAB fueron un generador determinista propio;
se preservan como antecedente separado y no se suman a Pytest R13.

### 5.2 Bandit y firma tributaria

Los dos High son B324 en `apps/sri_integration/xml_signing.py`, líneas 60 y 66,
por SHA-1. Dos Medium B303 adicionales señalan la misma compatibilidad. La ficha
oficial SRI revisada previamente mantiene XAdES-BES/RSA-SHA1; el código también
admite SHA-256, pero no se cambió unilateralmente el valor contractual. El
módulo SRI y los proveedores permanecen OFF. Riesgo: **abierto y condicionado a
validación oficial externa**.

Los demás Medium se agrupan en paths `/tmp` declarativos de QA, `urlopen` sobre
URL Cloudinary generada con HTTPS, XML de fixtures de pruebas, contexto TLS no
verificado exclusivamente para smoke con certificado local autofirmado, clave
RSA débil de fixture y binding del servidor local. No se confirmó un defecto
explotable en el runtime productivo. Los Low son principalmente `assert` y
credenciales sintéticas de tests; no se filtraron para alterar el conteo.

### 5.3 Trivy y 13 CVE High únicos

La base se actualizó durante la corrida final. Ningún High tenía versión fija
informada para Debian 13.8. Los 13 continuaban abiertos en el tracker Debian
consultado y ninguno aparecía en CISA KEV 2026.11.27. La ausencia en KEV no se
interpreta como ausencia de riesgo.

| Grupo | CVE | Componente / uso en VINOVA | Exposición y decisión |
|---|---|---|---|
| Terminal | CVE-2025-69720 | `ncurses`; dependencia del runtime, no lógica web | No se procesan secuencias de terminal no confiables; mantener abierto hasta parche Debian |
| TLS/QUIC | CVE-2026-107494, CVE-2026-124709 | `libssl3t64`; HTTPS sí, servidor QUIC no | Rutas vulnerables descritas para QUIC no se habilitan; riesgo mitigado, no resuelto |
| SQLite | CVE-2026-119373, CVE-2026-119374, CVE-2026-119379 | `libsqlite3`; producción usa PostgreSQL | No se usa FTS5/session SQLite en producción; mantener abierto por presencia del paquete |
| Identidad Linux | CVE-2026-16742 | `libsystemd0`; no existe `systemd-homed` operativo | Ruta vulnerable ausente; riesgo abierto del paquete base |
| ACL | CVE-2026-54369 | `libacl1`; sin operación ACL expuesta al usuario | Runtime no-root, filesystem de solo lectura y capabilities eliminadas |
| Montajes/namespaces | CVE-2026-76642, CVE-2026-78408, CVE-2026-78409, CVE-2026-78410 | `util-linux` | Contenedor no-root, `no-new-privileges`, sin helper de montaje ni `nsenter` expuesto |
| Archivo TAR | CVE-2026-9538 | Perl `Archive::Tar`; aplicación usa parsers Python controlados | No forma parte del flujo de importación de la app; mantener abierto hasta parche base |

Controles compensatorios: usuario `vinova`, Nginx `101:101`, capabilities
eliminadas, `no-new-privileges`, raíz de solo lectura y red backend privada. No
constituyen aceptación unilateral del riesgo. La aplicación no puede promoverse
mientras la política de release considere bloqueantes estos High sin parche o
sin aceptación formal de Seguridad/propietario.

### 5.4 Gitleaks y ocho hallazgos locales

No se muestran valores. Los tres archivos están ignorados por Git y el historial
completo quedó limpio.

| Ubicación privada | Conteo | Clasificación | Tratamiento |
|---|---:|---|---|
| `.env` | 2 | potencial real local: `SECRET_KEY` y pepper API; exposición no demostrada | no publicar; rotar si se reutilizó fuera del equipo o se demuestra exposición |
| `.env.staging` | 4 | potencial real de staging: secreto Django, PostgreSQL, Redis y pepper; vigencia externa no confirmada | validar con responsable y rotar antes de un staging real si fueron desplegados |
| `private/qa_reports/r14-stack.env` | 2 | QA sintético aislado | conservar privado; no usar como credencial real |

Resultado: 2 sintéticos QA, 6 potenciales reales no confirmados, 0 exposición
demostrada, 0 secretos en la imagen y 0 en 440 commits. La rotación externa no
se ejecutó porque requiere comprobar vigencia y autorización.

### 5.5 ZAP y cabeceras

El baseline final fue pasivo y anónimo; no equivale a pentest. Corrigió y
revalidó CORP, ocultación de versión en Nginx, cookie CSRF HttpOnly de producción
y SRI de MapLibre. ZAP marcó PASS para CSP, anti-CSRF, SRI, CORP, mixed content,
redirects y bibliotecas JavaScript vulnerables.

Las siete reglas restantes se explican así:

- cookie CSRF no HttpOnly y cabecera `Server`: artefactos del perfil de prueba y
  `runserver`; producción está cubierta por tests de settings y Nginx;
- COEP ausente: decisión de compatibilidad con MapLibre/GA4 consentidos; no se
  fuerza `require-corp` sin una necesidad de aislamiento demostrada;
- atributo HTML controlable: aviso informativo sobre `next` y filtros; existen
  allowlists, safe redirect y escape contextual probados;
- contenido cacheable: respuestas públicas o 404 del servidor de desarrollo;
- solicitud de autenticación y gestión de sesión: detecciones informativas
  esperadas, no vulnerabilidades.

## 6. Rendimiento

### 6.1 Carga concurrente reutilizada

El archivo original de la campaña Gunicorn conserva SHA-256
`1E3EF06E79B5A2E68DC3A7D5BB16AA7EF873847FDE5A687809E49D7903B96076`.
No se repitió porque R13 corrigió harness E2E y cabeceras/plantillas, no la ruta
de negocio medida.

| Servidor | VU | Solicitudes | req/s | p50 | p95 | p99 | Errores | Checks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gunicorn + PostgreSQL, Docker local | 25 | 745 | 20,943 | 473,09 ms | 1.595,90 ms | 4.243,04 ms | 0 % | 1.490/1.490 |

La campaña duró aproximadamente 35,6 s por la relación solicitudes/tasa. CPU y
RAM no fueron instrumentadas en ese archivo y no se inventan. Es una medición
local controlada, no una declaración de capacidad productiva ni SLA.

### 6.2 Navegador Chromium

En seis combinaciones de ruta/viewport, el máximo observado fue LCP 496 ms, CLS
0, TBT 44 ms, 44 recursos, 694.629 bytes codificados y 422.841 bytes
transferidos. Estas métricas son de experiencia sintética local y no sustituyen
k6 ni datos RUM de usuarios reales.

## 7. Concurrencia, resiliencia y backups

Se reutiliza la evidencia R11 porque el código posterior no modificó el formato
de backup ni la topología de datos medida:

- PostgreSQL 16.16, Redis 7.4.12 y 108 migraciones en recursos Docker aislados;
- prueba sintética de 20 padres/100 hijos, cero FK huérfanas y rollback;
- lock de fila: segunda transacción esperó cerca de 2.010 ms y valor final 2;
- Redis SET/GET y recuperación AOF después de reinicio;
- dump privado de 847.389 bytes, SHA-256
  `04EE2E66F231C4F87C9A43A0358BB18482C5463CC0F369A3880A933F6F6F68F5`;
- restore en segunda instancia/volumen: **19.549 ms**, 20/100 registros y 108
  migraciones comprobados.

Esto demuestra restauración local aislada y un RTO observado de 19,549 s para
ese dataset. No demuestra RPO productivo, capacidad a escala, recuperación de
desastre real ni restauración sobre infraestructura empresarial.

## 8. Satisfacción humana

No existen encuestas, respuestas, tamaño de muestra ni beta humana ejecutada
que respalden el 85 %. La cifra debe figurar como **estimación previa no medida**
o retirarse de resultados. Actualmente existen 252 casos manuales únicos en
`docs/testeo-beta/`; los 252 permanecen `pendiente`.

Instrumento breve recomendado para una ronda posterior:

1. “Pude completar mi tarea principal sin ayuda” (1–5).
2. “La información y los mensajes fueron claros” (1–5).
3. “En general, quedé satisfecho/a con VINOVA” (1–5).
4. Campo abierto: “¿Qué fue lo más difícil o qué debería cambiar?”.

Registrar commit, rol, tarea, dispositivo, fecha y una respuesta por participante
sin datos personales innecesarios. Fórmula propuesta para el indicador global:

`satisfacción (%) = respuestas 4 o 5 a la pregunta 3 / respuestas válidas × 100`

El informe humano debe publicar muestra `n`, distribución por rol, escala,
pregunta y fórmula. Las métricas técnicas de R13 no sustituyen satisfacción.

## 9. Tabla 1 para la tesis

| Indicador | Unidad | Valor verificable | Procedencia / interpretación |
|---|---|---:|---|
| Pruebas backend aprobadas | casos | 2.997 | Pytest R13 sobre `38a3395c`; 66 skips justificados |
| Tasa de aprobación backend ejecutada | % | 100 | 2.997 aprobadas / 2.997 ejecutadas; no mide cobertura absoluta |
| Pruebas E2E aprobadas | casos | 156/156 | 52 por cada motor Chromium, Firefox y WebKit |
| Fallos automatizados obligatorios abiertos | casos | 0 | alcance local documentado; no significa cero defectos posibles |
| Tasa de error en carga | % | 0 | k6/Gunicorn, 745 solicitudes, 25 VU |
| Throughput de carga | solicitudes/s | 20,943 | campaña local Gunicorn + PostgreSQL |
| Latencia p95 / p99 | ms | 1.595,90 / 4.243,04 | campaña local; no SLA productivo |
| Restore aislado observado | s | 19,549 | dataset sintético R11, segunda instancia/volumen |
| Dependencias Python con CVE conocida | hallazgos | 0 | pip-audit, 55 dependencias del lockfile |
| CVE High únicas en imagen app | CVE | 13 | Trivy; abiertas, sin versión fija informada |
| Satisfacción de usuarios | % | **NO MEDIDA** | 85 % era estimación; faltan respuestas humanas |

## 10. Tabla 4 para la tesis

| Prueba | Herramientas realmente ejecutadas | Resultado |
|---|---|---|
| Backend, integración y autorización | Pytest, Django | 2.997 aprobadas, 66 omitidas justificadamente, 0 fallos |
| Navegador, responsive y accesibilidad | Playwright: Chromium, Firefox, WebKit | 156/156 aprobadas, 0 fallos/skips |
| Estilo, configuración y documentación técnica | Ruff, Django checks, auditor bilingüe, Nginx/OpenSSL | PASS; sin drift de migraciones |
| SAST Python | Bandit 1.9.4 | 2 High RSA-SHA1 condicionados a SRI tributario OFF; resto clasificado |
| Dependencias Python | pip-audit 2.10.1 | 55 dependencias, 0 vulnerabilidades conocidas |
| Imágenes y SBOM | Trivy 0.76.2 | app: 13 CVE High únicas abiertas; Nginx/PostgreSQL/Redis: 0; 0 secretos |
| Secretos | Gitleaks 8.30.1 | 0 en 440 commits; 8 locales ignorados clasificados sin exposición |
| Seguridad web pasiva | OWASP ZAP 2.17.0 | 132 URL, 0 FAIL; 61 PASS y 7 reglas advertencia/informativas explicadas |
| Carga concurrente | k6 + Gunicorn + PostgreSQL | 25 VU, 745 solicitudes, 20,943 req/s, 0 errores |
| Continuidad | `pg_dump`, `pg_restore`, PostgreSQL, Redis, Docker | restore aislado 19,549 s; integridad y locks verificados |
| Generativa histórica separada | generador determinista VINOVA LAB | 214/214; no se suma a R13 ni se atribuye a Hypothesis |

## 11. Matriz de cobertura

`B` = backend integral; `E` = Playwright en tres motores; `S` = pruebas de
seguridad/RBAC; `C` = continuidad aislada; `Z` = ZAP público pasivo.

| Módulo / superficie | Funcionalidad verificada | Seguridad verificada | Pruebas | Resultado | Evidencia | Riesgo | Estado |
|---|---|---|---|---|---|---|---|
| Cuentas, login, registro, MFA, sesiones | flujos y navegación | rate limit, CSRF, sesión, revocación | B/E/S | sin fallos | JUnit + E2E auth/security | beta humana pendiente | APROBADO |
| Roles, permisos y Staff Access | roles múltiples | RBAC, IDOR, sucursal, cuentas inactivas | B/E/S | sin fallos | E2E roles y branch IDOR | modo real requiere autorización | APROBADO |
| Empresa y sucursales | configuración y directorio | alcance y permisos | B/E/S/Z | sin fallos | Pytest + instituciones E2E | mapa externo consentido | APROBADO |
| Clientes | expediente y creación | ownership e identificación | B/E/S | sin fallos | E2E customers | validación oficial externa no realizada | APROBADO |
| Vehículos | catálogo, alta, ficha y multimedia | sucursal, publicación, acceso | B/E/S | sin fallos | E2E vehicles + branding | dispositivos físicos no probados | APROBADO |
| Inventario y repuestos | artículos, stock, movimientos | locks, permisos y aislamiento | B/E/S | sin fallos | E2E inventory | capacidad productiva pendiente | APROBADO |
| Leads y CRM | captura, pipeline y actividad | validación, scope y rate limit | B/E/S | sin fallos | backend + flujo comercial E2E | beta por rol pendiente | APROBADO |
| Cotizaciones, reservas y ventas | ciclo económico | transacción, idempotencia, concurrencia | B/E/S/C | sin fallos | sales E2E + pruebas PostgreSQL | aceptación empresarial pendiente | APROBADO |
| Facturación interna | documento, pago y saldo | integridad, permisos, auditoría | B/E/S | sin fallos | sales/invoice E2E | revisión fiscal/jurídica pendiente | APROBADO |
| SRI tributario opcional | aislamiento y firma local | certificado privado; Bandit SHA-1 | B/S | local condicionado | pruebas SRI + Bandit | proveedor, XSD y validación oficial | PENDIENTE EXTERNO |
| Citas y aprobaciones | solicitud, confirmación y doble aprobación | conflictos, separación de funciones | B/E/S | sin fallos | F19 E2E | atención humana real pendiente | APROBADO |
| Postventa opcional | gate y órdenes locales | permisos y feature flag OFF | B | sin fallos | Pytest | uso empresarial no aceptado | APROBADO |
| Documentos e importaciones | carga, descarga e importación | ownership, cuarentena, path traversal | B/E/S | sin fallos | documents E2E | ClamAV real pendiente | APROBADO |
| Notificaciones | preferencias y proveedores simulados | minimización y fallo cerrado | B | sin fallos | Pytest | proveedores reales no validados | PENDIENTE EXTERNO |
| Reportes, exportaciones y BI | reportes y paneles | permisos, scope y ausencia de PII analítica | B/E/S | sin fallos | E2E analytics/reports | aceptación humana pendiente | APROBADO |
| API y webhooks | scopes y contratos | autorización, firma e idempotencia | B/S | sin fallos | Pytest API/security | consumidor externo pendiente | APROBADO |
| Portal público | catálogo, solicitudes, branding | CSP, consentimiento, ZAP | B/E/Z | sin fallos | E2E public + ZAP | pentest no realizado | APROBADO |
| Portal cliente | dashboard y recursos propios | ownership horizontal | B/E/S | sin fallos | E2E portal | beta cliente pendiente | APROBADO |
| Staff y administración | navegación y operaciones | RBAC, sucursal, reautenticación | B/E/S | sin fallos | E2E staff/roles | pruebas humanas por rol pendientes | APROBADO |
| PostgreSQL, Redis, Celery | persistencia y tareas | locks, red privada, aislamiento | B/C | sin fallos locales | R11 restore + R13 regresión | staging real pendiente | APROBADO |
| Backup y restauración | dump/restore | integridad y aislamiento | C | restore 19,549 s | evidencia privada R11 | DR/RPO productivo no probado | APROBADO |
| Satisfacción y beta | instrumento preparado | privacidad de respuestas definida | manual | sin respuestas | 252 casos pendientes | falta muestra humana | NO EVALUADO |

## 12. Limitaciones y próximas validaciones

Permanecen fuera de la validación local:

1. remediación oficial de las 13 CVE High o aceptación formal del riesgo;
2. validación SRI con XSD, certificado y servicio oficial, manteniendo el módulo
   OFF hasta autorización;
3. confirmación y eventual rotación de seis secretos locales potenciales si se
   demuestra que fueron desplegados o compartidos;
4. staging real con DNS, cadena TLS confiable, monitorización, almacenamiento,
   proveedores, capacidad y restauración;
5. pentest autorizado, Semgrep/Strix si aportan cobertura local segura, y
   revisión de seguridad independiente;
6. revisión visual manual del propietario, 252 casos beta, encuesta de
   satisfacción, aceptación empresarial y jurídica;
7. autorización productiva explícita.

Las evidencias pesadas permanecen en `run/r13/`, `private/qa_reports/` y el LAB
externo autorizado; son locales/ignoradas y no se publican. Los hashes del
informe permiten comprobar los artefactos principales sin copiar secretos ni
datos privados al repositorio.

**VALIDACIÓN TÉCNICA LOCAL COMPLETADA PARA EL ALCANCE DOCUMENTADO.**
