# RCT — Checkpoint activo / Active checkpoint

> **Propósito.** Punto único de reanudación de la misión RCT de refinamiento,
> optimización y certificación final. Está dirigido a desarrollo, QA, Seguridad
> y Operaciones; no sustituye evidencias históricas ni autoriza producción.

Actualizado: 2026-11-25. Rama: `integration/lite-pro`.

## Estado de bloques / Block status

| Bloque | Estado | Resultado o siguiente control |
|---|---|---|
| RCT-00 Inventario y medición | PASS | Inventario selectivo y línea base local registrados abajo |
| RCT-01 GA4 y privacidad | PASS | OFF por defecto, consentimiento, CSP/RBAC y E2E multibrowser verificados |
| RCT-02 Multimedia y Open Graph | PASS | Original privado, derivados acotados, retirada por visibilidad y OG público verificados |
| RCT-03 Frontend y UX | PASS | CSS por superficie, galería y matriz responsive verificadas con medición comparable |
| RCT-04 Backend e infraestructura | PASS | Consultas acotadas, estáticos versionados/comprimidos y runtime reconstruible verificados |
| RCT-05 Facturación centralizada | PASS | Operación económica única, expediente SRI separado y descargas privadas verificadas |
| RCT-06 Usuarios verificados | PASS | Política central revocable, insignia accesible y no elevación de permisos verificadas |
| RCT-07 Claridad | PASS | Distinciones comerciales, tributarias, de identidad e integración verificadas |
| RCT-08 Documentación | PASS | Índice central, documentos vigentes, manuales y guías beta verificados |
| RCT-09 Seguridad | BLOCKED_EXTERNAL | Controles locales completos; D-025 espera parche o aceptación Owner/Seguridad y D-010 evidencia operativa |
| RCT-10 Certificación | PASS QA LOCAL | R6 reproducible, escaneado y release integral 17/17; E2E 123/123 |
| RCT-11 Cierre | PASS CONDICIONADO | Matriz, manifiesto y publicación fast-forward cerrados; gates externos abiertos |

## RCT-00 — Evidencia de partida

- Git: `f12d167023b3ad8442088f902324afba9365cbf3`, upstream
  `origin/integration/lite-pro`, divergencia `0/0`.
- Cambios del propietario preservados y excluidos de commits RCT:
  `.gitignore`, `AGENTS.md` y eliminación de `docs/ui/reference-v2.png`.
- `AGENTS.md` reemplazado por el propietario: revisado; contiene el alcance y
  los controles RCT aplicables, por lo que no se modificó.
- Servicios QA locales: PostgreSQL 16, Redis 7, Celery worker/beat y Mailpit
  activos y sanos. No se identificó staging remoto autorizado.
- `python manage.py check`: 0 incidencias. `makemigrations --check --dry-run`:
  sin cambios; el aviso de resolución `db` corresponde a ejecutar el chequeo
  del host fuera de la red Compose.
- Presupuesto SQL con PostgreSQL local: `1 passed`; 24 superficies Staff entre
  20 y 44 consultas. Máximo: analítica 44; inicio 35; reportes 31; clientes y
  facturación 23. Presupuesto vigente: 45 por superficie.
- Recursos fuente propios: 54 CSS / 279.257 bytes; 7 JS / 61.077 bytes;
  41 imágenes estáticas o locales / 3.220.871 bytes. Son tamaños en disco, no
  transferencia comprimida ni RUM.
- Imagen R5.2 histórica presente: 703.159.044 bytes, digest
  `sha256:d920a046b7c917a178adce64000dded6db2a496fed8438eb2fe380871eb2afd7`.
- Disco C: 17.401.802.752 bytes libres al inicio. Docker reportó 18,8 GB en
  imágenes y 12,5 GB de caché de build; no se eliminó evidencia ni volumen.
- LCP, CLS, TBT, transferencia y capturas por los ocho anchos: pendientes de
  una corrida comparable sobre el servidor candidato. No se reutilizan como
  medición RCT los valores históricos de otro commit.

Commit de checkpoint e inventario: `a3964261`.

## Inventario funcional resumido

- Privacidad: cookie firmada por versión con categorías separadas, rechazo y
  revocación; todavía no existía carga GA4.
- Empresa: configuración pública editable con permiso `enterprise.manage` y
  auditoría transaccional; es el punto de extensión autorizado para GA4.
- CSP: nonce por respuesta, sin `unsafe-inline` en scripts; dominios externos
  limitados. Debe ampliarse sólo en respuestas públicas con GA4 consentido.
- Catálogo/multimedia: selectores con `select_related`/`prefetch_related`, media
  pública explícita, `ui_assets`, `srcset` y prioridad LCP parcial. Falta un
  pipeline general de variantes para uploads empresariales.
- Facturación/SRI: modelos y servicios existentes para venta, comprobante,
  XML/XSD, firma, SOAP, autorización y RIDE; no crear un sistema paralelo.
- Verificación: evidencia real separada para correo y teléfono, con invalidez
  automática al cambiar el dato. No existe todavía una política central de
  «perfil verificado» ni su insignia accesible.

## Archivos activos

`apps/accounts/`, verificaciones de contacto, citas, portal/Staff y este
checkpoint. Los artefactos visuales y de infraestructura
permanecen en `run/qa/rct03-*` y `run/qa/rct04-*`; no se versionan.

## RCT-01 — Resultado

- Configuración empresarial auditada con permiso global, `OFF` por defecto,
  identificador `G-` validado y allowlist de eventos no extensible con scripts.
- El servidor exige simultáneamente visitante anónimo, namespace público,
  configuración válida y consentimiento `analytics`; las respuestas privadas
  no amplían CSP ni incluyen metadatos de GA4.
- URL de página sin query string, sin búsquedas libres ni parámetros de
  formularios; Ads, GTM, Meta Pixel y señales publicitarias permanecen fuera.
- La revocación impide nuevas cargas e intenta retirar cookies GA4 de primera
  parte conocidas. La versión del aviso cambió para invalidar decisiones
  anteriores de forma segura.
- QA focal: 44/44. Red E2E aislada: 3/3 en Chromium, Firefox y WebKit; el
  endpoint externo fue interceptado y abortado, y la página siguió operativa.
  No se usó una propiedad real ni se afirma recepción por Google.

Commit de implementación: `24645441`.

## RCT-02 — Resultado

- Los uploads JPEG/PNG/WebP se decodifican en backend, exigen imagen estática
  entre 320×180 y 40 MP y conservan el original con `PrivateMediaStorage`.
- Cada recurso público tiene como máximo tres anchos WebP y tres AVIF si el
  codec está disponible. La clave única `(resource, format, width)`, el hash y
  el nombre estable hacen idempotente la regeneración; EXIF no se copia.
- Las plantillas usan `<picture>`, `srcset`, dimensiones explícitas, carga lazy
  por defecto y `fetchpriority=high` sólo en la imagen crítica. API, Open Graph
  y vistas públicas seleccionan derivados; nunca resuelven `original_file`.
- Ocultar, archivar, desvincular o quitar visibilidad retira derivados cuando
  no existe otro uso público. Publicar los regenera desde el original privado.
- La migración operativa es dry-run por defecto. En PostgreSQL local se aplicó
  `vehicles.0009`; se creó el backup interno
  `/tmp/vinova-rct02-pre-images.dump` con SHA-256
  `d8797d91e9220e1a2d89f005974055b9c8e1866fed7ba41426cdb5eaab812bc2`.
  La única imagen demo heredada era PNG 1×1: el registro se preservó, el
  original pasó a privado y la URL pública se retiró sin inventar reemplazo.
- Muestra real del repositorio (`07_showroom-about.webp`, 1670×942,
  253.382 bytes): 480 WebP 37.092 bytes (−85,4 %), 480 AVIF 30.398
  (−88,0 %), 1440 WebP 181.674 (−28,3 %) y 1440 AVIF 152.558
  (−39,8 %). Son tamaños de laboratorio, no RUM ni garantía universal.
- QA: dominio vehículos `63 passed, 1 skipped`; superficies afectadas
  dashboard/portal/GA4 `78 passed`; presupuesto y estabilización `27 passed`.
  Las 24 superficies Staff quedaron entre 19 y 43 consultas (vehículos 23).
  `check`, migraciones, Ruff, compilación y `diff --check` resultaron limpios.
- Observación para RCT-04: la imagen Compose local existente está obsoleta y
  carece de `lxml`; la validación PostgreSQL se completó desde el host. Debe
  reconstruirse el candidato desde dependencias bloqueadas antes de certificar.

Commit de implementación: `14efc715`.

## RCT-03 — Resultado

- Se mantuvo el diseño aprobado y el CSS fuente modular. El núcleo compartido
  ahora carga estilos específicos por superficie y namespace; una página
  pública ya no descarga hojas de Staff, portal, login ni páginas ajenas.
  `model_viewer.js` se limita al namespace de vehículos en la base pública.
- La primera regresión E2E descubrió que `<picture hidden>` impedía cambiar a
  la segunda foto aunque el controlador activara su `<img>`. El atributo pasó
  al elemento controlado y la galería volvió a alternar imagen, miniatura y
  `aria-current` sin incorporar Swiper ni otra dependencia.
- Comparación Chromium local, sin throttling ni RUM:

| Ruta / viewport | CSS | Recursos | Bytes codificados | LCP ms base→final | CLS | TBT final |
|---|---:|---:|---:|---:|---:|---:|
| Inicio 390 | 53→31 | 60→37 | 434.065→313.040 (−27,9 %) | 1.276→1.248 | 0 | 50 ms |
| Catálogo 390 | 53→32 | 62→41 | 527.998→421.223 (−20,2 %) | 184→180 | 0 | 0 ms |
| Ficha 390 | 53→32 | 60→39 | 392.953→286.178 (−27,2 %) | 148→164 | 0 | 0 ms |
| Inicio 1440 | 53→31 | 61→38 | 657.534→536.509 (−18,4 %) | 140→128 | 0 | 0 ms |
| Catálogo 1440 | 53→32 | 62→41 | 527.998→421.223 (−20,2 %) | 108→104 | 0 | 0 ms |
| Ficha 1440 | 53→32 | 60→39 | 392.589→285.814 (−27,2 %) | 104→132 | 0 | 0 ms |

- Las variaciones pequeñas de LCP no se presentan como causalidad; el gate
  reproducible exige LCP ≤4 s, CLS ≤0,1, TBT ≤500 ms, ≤32 CSS y ≤42 recursos.
  La minificación destructiva se descartó: no existe aún un pipeline seguro y
  el beneficio comprobado se obtuvo preservando fuentes legibles. La compresión
  del servidor se evaluará con la imagen reproducible en RCT-04.
- E2E Chromium: matriz F20 `1 passed` sobre público, portal y Staff en 320,
  360, 375, 390, 430, 768, 1024 y 1440 px; accesibilidad `9 passed`; público
  `10 passed`; rendimiento/galería `1 passed`. Se generaron 72 capturas por
  corrida de matriz y se revisaron muestras reales móviles, tablet y desktop.
  No se afirma prueba en dispositivos físicos.
- Unitarias afectadas: `160 passed, 2 skipped`. Ruff, JavaScript, dependencias
  frontend, Django check y `diff --check`: PASS.

Commit de implementación: `1e5c11d4`.

## RCT-04 — Resultado

- Se reprodujo un N+1 público: la representación de `Vehicle` resolvía otra
  vez `model.brand`, duplicaba la marca visible y añadía una consulta por
  tarjeta. También la portada consultaba por segunda vez empresa/configuración
  ya provistas por el context processor y evaluaba dos colecciones de
  vehículos aunque la segunda no se mostrara. La corrección reutiliza el
  contexto global y sólo evalúa el fallback cuando es necesario.
- Presupuesto PostgreSQL real antes/después: portada `16→17` y catálogo
  `18→25` al crecer de 5 a 30 filas antes de corregir; después permanecen
  constantes en portada 11, catálogo 13 y ficha 12 consultas para ambos
  volúmenes. Las 24 superficies Staff continúan entre 19 y 43 consultas. La
  consulta pública medida ejecutó en 2,014 ms sobre la base QA pequeña; el
  planner eligió secuencial correctamente y no se añadió un índice especulativo
  sin volumen ni mejora demostrable.
- Redis local respondió sin evicciones (`evicted_keys=0`, 3,24 MiB usados).
  Se conservó el único agregado global de dashboard con TTL de 60 segundos y
  no se introdujo caché compartida en páginas privadas ni datos financieros.
  Celery respondió con un worker y seis tareas críticas registradas; el broker,
  Beat y healthcheck quedaron operativos.
- La entrega webhook ahora reclama la fila con bloqueo, no repite estados
  terminales y usa `SENDING` como lease breve: una ejecución concurrente espera
  y un worker perdido puede reintentarse al vencerlo. PostgreSQL verificó las
  regresiones; no se contactó ningún endpoint real.
- Producción usa `ManifestStaticFilesStorage`. Nginx aplica ETag, una hora con
  revalidación a nombres sin versión y un año inmutable sólo a nombres con hash.
  Gzip nivel 5 se limita a texto estático; no comprime HTML privado ni WebP/AVIF.
  Respuesta real Nginx: CSS de 2.214 a 900 bytes (−59,3 %), `Vary`, ETag y los
  dos perfiles de caché correctos. Las plantillas HTTP y HTTPS pasaron `nginx -t`.
- El build Nginx inicialmente falló porque Alpine 3.24 ya no publicaba los pines
  antiguos de `libexpat` y `zlib`. Se elevaron a `libexpat 2.10.0-r0` y
  `zlib 1.4-r0`, conservando `pcre2 10.49-r0` y `tiff 4.7.2-r0`; la imagen volvió
  a construir sin root. Trivy de configuración reportó 0 HIGH/CRITICAL.
- Imagen Django candidata RCT-04: 715.102.335 bytes, digest local
  `sha256:32d20ee26b858674dd4da0320e32361598baf880475c45b7f1857bf527b6c179`,
  usuario 10001, entrypoint LF, AVIF disponible y sin `pip`, `gcc`, `make` ni
  `curl`. Frente a R5.2 creció 11.943.291 bytes (+1,7 %); se acepta como
  medición, no como candidato definitivo de RCT-10.
- QA afectada: `192 passed, 1 skipped`; PostgreSQL de rendimiento `2 passed` y
  webhooks `3 passed`; release readiness estricto `11/11`, migraciones sin
  cambios, Ruff, JavaScript, auditor bilingüe y `diff --check` aprobados.
- `BLOCKED_EXTERNAL`: Trivy no pudo completar la descarga de la base vigente:
  tanto el mirror GCR como GHCR quedaron detenidos tras mostrar 100 %. El gate
  de vulnerabilidades de imagen **no se declara aprobado** y se traslada a
  RCT-09 con reintento obligatorio. No se modificaron ni eliminaron cachés o
  volúmenes para forzarlo.

Commits de implementación: `67c1fb46`, `378024a6`.

## RCT-05 — Resultado

- La base impide dos documentos económicos activos (`invoice`/`receipt`) para
  una misma venta y reutilizar un pago comercial en otra aplicación. Los
  servicios bloquean venta, documento y pago con `select_for_update`; las
  proformas permanecen informativas y no aplican pagos.
- La migración audita duplicados antes de crear restricciones y falla sin
  modificar datos si hace falta conciliación humana. La base local contenía
  cero ventas/pagos duplicados. Backup previo: 1.295.001 bytes, SHA-256
  `5f902c73b177a1985f3793c2bab03fd9969ea7ac2b600fd8100a83b025139e38`;
  `invoices.0002` y `0003` aplicaron correctamente.
- El centro distingue estado comercial y tributario, filtra por texto, fechas,
  sucursal, tipo y ambos estados. La navegación SRI aparece solo con flag y
  permiso global; lista expedientes, errores y artefactos privados descargables
  con auditoría, sin exponer rutas del storage.
- El PDF se identifica como documento comercial interno, incluye venta,
  líneas, descuentos, impuestos, pagos y saldo. Si no existe autorización real
  declara que no es comprobante tributario; si existe, muestra la referencia
  sin sustituir XML/RIDE. El comprador solo accede a su XML autorizado o RIDE,
  nunca a respuestas SOAP internas ni a documentos de otro cliente.
- Reportes económicos excluyen borradores, proformas y notas para no duplicar
  ingresos. CSV/XLSX neutraliza texto interpretable como fórmula y conserva
  RBAC/alcance/auditoría existentes.
- Contraste oficial al 20-nov-2026: el SRI publica ficha off-line 2.34 (julio
  2026), XML/XSD de factura hasta 2.1.0 y conservación de comprobantes por siete
  años. No se contactó el SRI ni se activaron proveedores; producción continúa
  bloqueada y no se declara cumplimiento legal definitivo.
- QA aislada afectada: `76 passed, 3 skipped` (dos carreras requieren
  PostgreSQL y un XSD oficial privado); ambas carreras PostgreSQL se ejecutaron
  aparte: `2 passed`. PDF/antifórmula: `2 passed`. Ruff, Django check,
  migraciones, auditor bilingüe y `diff --check`: PASS.

## RCT-06 — Resultado

- La regla central exige simultáneamente cuenta activa vinculada, expediente
  natural activo/VIP, correo y teléfono confirmados y coincidentes, y revisión
  humana vigente. La validación matemática o de formato de una cédula no se
  usa como prueba de identidad ni activa la insignia.
- La evidencia conserva método, fecha, responsable, snapshots de identificación
  y nombre, estado separado de comprobación oficial, revocación y motivo. La UI
  ordinaria solo registra revisión humana; no existe integración simulada con
  Registro Civil, biometría u OCR. Cambiar identidad o contacto invalida la
  derivación sin borrar el historial.
- El componente azul/celeste reutilizable incluye marca blanca, texto accesible
  y tooltip exacto «Usuario verificado» por hover y foco. Se muestra al propio
  cliente y a Staff autorizado en perfil, navbar, expediente, listados y citas;
  no aparece si la regla central falla.
- RBAC, ownership y alcance por sucursal continúan siendo las fronteras de
  autorización. Una cuenta con insignia obtuvo `403` al intentar abrir el
  expediente Staff y un gestor de otra sucursal obtuvo `404` al intentar
  registrar evidencia. Las reglas existentes de solicitud y confirmación de
  citas no dependen de la insignia.
- Backup local previo: `run/qa/vinova-rct06-pre-customers.dump`, 1.296.158 bytes,
  SHA-256 `6c0878d91be84c92bdb1744c38dbc60e4d8f40238af207272d64c0d86b709907`.
  `customers.0004` se aplicó correctamente a PostgreSQL y no quedaron
  migraciones pendientes. La imagen Compose de desarrollo obsoleta volvió a
  fallar antes de migrar por ausencia de `lxml`; el host validado aplicó el
  esquema y el defecto de esa imagen permanece documentado para el candidato.
- QA afectada: `118 passed, 3 skipped`; rendimiento y superficies críticas:
  `50 passed, 1 skipped`; política y presupuesto de consultas en PostgreSQL:
  `7 passed`. Ruff integral, Django check, migraciones, auditor bilingüe y
  `diff --check`: PASS.

Commit de implementación: `830f0abc`.

## RCT-07 — Resultado

- Se auditó lenguaje visible y persistente en facturación, SRI, privacidad,
  citas, ventas, pagos, notificaciones, paneles, reportes, búsqueda y ayuda.
  Las rutas, códigos internos y el nombre estable del módulo de facturación se
  conservaron para no romper integraciones ni inventar una arquitectura nueva.
- La interfaz denomina «documento comercial» al registro económico interno y
  reserva «comprobante tributario autorizado por el SRI» para el expediente que
  realmente alcanzó autorización. PDF comercial, XML, RIDE y estado tributario
  permanecen separados; crear el documento no inicia por sí solo un trámite SRI.
- Los estados SRI ahora explicitan procesamiento local, recepción sin
  autorización, producción bloqueada y preparación sujeta a revisión. Un estado
  de configuración no afirma disponibilidad del proveedor ni autorización.
- La revisión de identidad de una solicitud de privacidad ya no se presenta
  como verificación oficial del perfil. Se preservaron además las distinciones
  ya existentes entre solicitud y cita confirmada, reserva y venta, venta y
  pago, aceptación del proveedor y entrega autenticada.
- Menús, acciones rápidas, API, reportes, centro de ayuda, portal y Staff usan
  las mismas etiquetas. Los permisos existentes se renombraron mediante una
  migración de datos; no cambió ningún código RBAC ni se elevó acceso.
- Backup previo: `run/qa/vinova-rct07-pre-terminology.dump`, 1.303.704 bytes,
  SHA-256 `d7f6220ba7556a5fd6e0812bd04ce23cf66f90a36a2b5e724b21de35fac8d093`.
  Se aplicaron correctamente seis migraciones de etiquetas en PostgreSQL y no
  quedaron migraciones pendientes.
- QA afectada: `165 passed, 5 skipped`; regresión PostgreSQL focalizada:
  `18 passed`; contrato terminológico final: `7 passed`. Ruff, Django check,
  migraciones, auditor bilingüe estricto y `diff --check`: PASS.

Commit de implementación: `d0ff1f44`.

## RCT-08 — Resultado

- Se creó [`INDICE.md`](../../INDICE.md) en la raíz como único mapa general:
  475 líneas navegables que describen las 29 aplicaciones propias, capas,
  infraestructura, frontend, pruebas, scripts, documentación y exclusiones
  reales. `web_carros/` solo se menciona como referencia protegida de lectura.
- README enlaza el índice mediante ruta relativa y actualiza estado RCT,
  inventario del runtime (29 apps, 104 modelos propios, 1.458 rutas y 85
  migraciones) y terminología comercial/tributaria. El gate de release exige
  ahora `INDICE.md`.
- Se eliminó `docs/README.md` porque duplicaba el índice general. Los README
  especializados de manuales, mapas y evidencia visual se conservaron como
  guías acotadas a sus colecciones; no se creó ningún README por carpeta.
- Los 29 documentos canónicos de primer nivel y 17 manuales explican propósito,
  audiencia/alcance y estado. Arquitectura, configuración, seguridad, alcance,
  integraciones y Release Readiness reflejan GA4, multimedia privada/derivada,
  facturación centralizada, SRI separado y perfil verificado sin atribuir
  proveedores, cumplimiento ni autorización productiva inexistentes.
- Los mapas y guías beta distinguen documento comercial y comprobante SRI,
  preservan nombres estables de rutas/capturas y mantienen los 252 casos en
  estado pendiente hasta ejecución humana. No se reescribieron informes
  históricos por estética.
- Verificación: 218 Markdown propios con cero enlaces relativos rotos; auditor
  beta, 33 guías/252 casos y cero incidencias; regresión documental/release y
  terminología, `37 passed`. Auditor bilingüe estricto: 668 módulos Python,
  237 HTML, 54 CSS, 8 JS y 72 archivos operativos sin faltantes. Ruff, Django
  check, migraciones y `diff --check`: PASS.

Commits de implementación: `98c0da24`, `48776da5`.

## RCT-09 — Resultado y bloqueos externos

- Trivy `0.76.2` se ejecutó desde la imagen oficial fijada por digest. El
  mirror GCR volvió a estancarse al 100 % y no se reutilizó; una caché nueva
  con `ghcr.io/aquasecurity/trivy-db:2` terminó correctamente. Metadatos:
  `UpdatedAt=2026-11-22T01:10:45Z`, descarga `06:42:42Z`, SHA-256 de
  `trivy.db` `b1acb84c7552b79e3b3458664cb1c145542da75e5cca35860180aa43025ff79a`.
- Los escaneos completos, sin `--ignore-unfixed`, de R5.2 y RCT-04 son
  equivalentes: 353 ocurrencias Debian, 135 CVE únicas y 53 paquetes; 7
  UNKNOWN, 107 LOW, 130 MEDIUM, 109 HIGH y 0 CRITICAL. Hay 28 ocurrencias
  inferiores con parche y 325 sin parche. Frente a la evidencia R5.2 se suma
  `CVE-2026-124709` de OpenSSL/QUIC: 26 HIGH únicas y 109 ocurrencias HIGH.
- Debian Security Tracker se contrastó para las 26 CVE: todas permanecen
  `open` y sin versión corregida para Trixie. VINOVA no sirve QUIC; OpenSSL no
  puede retirarse con seguridad porque sostiene PostgreSQL, TLS, APT,
  Kerberos/LDAP y la cadena de certificados. Las condiciones, mitigaciones y
  decisiones de paquetes están en `D-025_DEBIAN_R5_2.md`.
- Python: `pip-audit 2.10.1`, 53 paquetes y 0 vulnerabilidades conocidas;
  `pip check`, 0 dependencias rotas. El historial de build confirma `pip check`
  antes de retirar `pip` del runtime. SBOM CycloneDX 1.7: 162 componentes,
  SHA-256
  `06F3AB2E6E32088E983BDB3FB3131F312647B1426E15826A08075564FDFBD957`.
- Secretos: Gitleaks `8.30.1`, 371 commits y 0 hallazgos, con `nd.txt`
  expresamente excluido; Trivy en la imagen, 0 secretos. Configuración: 0
  HIGH/CRITICAL y dos LOW por `HEALTHCHECK` ausente en Dockerfiles de Nginx y
  QA; producción ya define healthchecks para Nginx/web/Celery en Compose y QA
  no es una imagen productiva, por lo que no se duplicó el control.
- `check --deploy` con configuración sintética aislada: 0 incidencias. Suite
  de seguridad en el runner bloqueado: 1.929 aprobadas y 1 omitida; cubre
  permisos, RBAC, ownership/sucursal, revocación, CSRF, XSS, exposición,
  exportaciones, negociación HTTP y escalada de privilegios. El host global
  no es representativo: 1.919 aprobaron, 1 se omitió y 10 fallaron por DRF,
  Pillow y certifi anteriores al lock; la repetición con DRF 3.18.3, Pillow
  13.0.0 y certifi 2026.10.23 quedó verde.
- Las pruebas fueron locales, aisladas y autorizadas; no se enviaron código o
  datos a servicios externos y no se presentan como pentest independiente.
- D-010 queda `BLOCKED_EXTERNAL`: un escaneo limpio no demuestra rotación de
  credenciales reales compartidas fuera de Git. `docs/ACTUALIZACION.md` define
  revocación, sustitución, smoke y evidencia redactada; Owner/Operaciones debe
  proporcionar el inventario y la prueba legítima.
- D-025 queda `BLOCKED UPSTREAM / OWNER`: no existe parche oficial accionable
  para las 26 HIGH y Codex no acepta el riesgo en nombre del responsable. Los
  controles RCT-09 ejecutables localmente están completos.

Commit de seguridad y evidencia: `46c4391e`.

## RCT-10 — Certificación en curso

- La primera corrida release integral RCT-10
  (`qa-b93408206e1843af98caa40f271d0f3c`) registró 15/17 gates: 2.896
  pruebas aprobadas, 45 omitidas y 2 fallidas en la regresión; Chromium 41/41
  y Firefox 41/41, mientras WebKit quedó 40/41 por LCP de 8.325 ms con video.
- Los dos defectos de regresión eran reales: faltaba `can_manage_sri_settings`
  en el catálogo de capacidades y una prueba histórica fijaba 15 archivos E2E
  pese a que RCT incorporó 17. Ambos se corrigieron y quedaron cubiertos por
  18 pruebas focalizadas.
- La comparación reprodujo la sobrecarga de grabación WebKit: la misma matriz
  sin video aprobó los seis recorridos con LCP entre 257 y 3.853 ms; Chromium
  sin video conservó el límite estricto ≤4 s. La evidencia con video mantiene
  controles funcionales, CSS y recursos, pero declara explícitamente que no es
  una medición LCP comparable. No se amplió el presupuesto.
- Regresión posterior: 2.890 aprobadas, 54 omitidas y 0 fallos; WebKit con
  video y Chromium sin video focalizados aprobaron. Ruff, auditor bilingüe
  estricto y `diff --check`: PASS. Corrección: `253a756f`.
- El candidato se construyó sin caché desde un `git archive` limpio del commit
  `253a756fe608053a68c0263ecf95c29753fa0d83`: 1.583 archivos, archivo fuente
  SHA-256 `E54082FDAF4A7E8D40ED9CC78E5891D56174792AFF7E6E023EA7633D602C1EFB`.
  La imagen `vinova-pro:2.0.1-r6` tiene digest
  `sha256:ee66c7ed5be55006fd62774b016e0628ac331e53d574a56aebd91935f302839e`,
  703.289.363 bytes y usuario UID/GID 10001.
- `check` y deriva de migraciones: limpios. Runtime: Python 3.12.16, Django
  5.2.18, DRF 3.18.3, Pillow 13.0.0, OpenSSL 3.5.9 y `pg_dump` 16.16; sin
  `pip`, `curl`, `gcc` ni `make`.
- Trivy 0.76.2, base del 25-nov-2026: 267 ocurrencias, 113 CVE únicas, 56
  HIGH en 13 CVE únicas y 0 CRITICAL; ninguna HIGH con `FixedVersion`.
  Secretos: 0. SBOM CycloneDX: 162 componentes. El contraste oficial confirma
  que Trixie sigue vulnerable, por lo que D-025 permanece abierto.
- Corrida release definitiva `qa-af8ee05f1a4044d4affe4a3ad399370f`:
  17/17 gates, 0 advertencias, 0 fallos, `release_ready=true` local y
  5.181,255 s. Regresión: 2.899 aprobadas, 45 omitidas y 2 warnings esperados;
  smoke esencial 58/58. PostgreSQL aislado fue retirado al terminar.
- E2E 123/123: Chromium, Firefox y WebKit 41/41 cada uno. Chromium sin video
  mantuvo LCP 168–960 ms, CLS 0, TBT máximo 132 ms, 31–32 CSS y 37–41
  recursos. Firefox/WebKit conservaron evidencia con video sin aplicar su
  sobrecarga al gate LCP; WebKit midió 201–989 ms en esta corrida.
- Evidencia release: JSON SHA-256
  `7D37967CCC76525F117C0801826A3751A34260789A6671A60122BD9035CDB2EE`;
  ZIP E2E de 2.129.253.417 bytes SHA-256
  `C4BE00BB94E046B4A7FD9F0D9FE44E3B2AE9A2C1E42E1DDDE452C4F08A05EEAD`.
- Smoke acotado R6/Gunicorn/PostgreSQL temporal: 600/600 HTTP 200. En caliente,
  p95 health 28,86 ms, login 322,42 ms e instituciones 397,24 ms; la primera
  carga de login alcanzó 2.576,37 ms y permanece como observación de warm-up.
  No sustituye capacidad formal ni define SLA.
- RCT-10 queda **PASS QA LOCAL**. El manifiesto
  [`CANDIDATO_R6.md`](CANDIDATO_R6.md) asigna veredicto B, condicionado para
  staging y explícitamente no autorizado para producción.

**EN.** The first full run and its failures remain recorded. The exact R6
candidate then passed the complete release profile and closes RCT-10 locally;
external gates remain open and no production authorization is implied.

## RCT-11 — Cierre condicionado

- Manifiesto R6, riesgo D-025, matriz de gates, registro de defectos, README e
  índice central consolidados en `d078022c` y publicados por fast-forward en
  `origin/integration/lite-pro`; remoto confirmado en ese commit y divergencia
  `0/0` antes de este checkpoint final.
- Validación documental final: 22 pruebas aprobadas; 33 guías y 252 casos beta
  sin incidencias; auditor bilingüe estricto sobre 669 módulos Python, 197
  símbolos complejos, 237 HTML, 54 CSS, 8 JS y 72 archivos operativos sin
  faltantes. Ruff, Django check, migraciones y `diff --check`: PASS.
- Se preservaron fuera de los commits RCT los cambios del propietario en
  `.gitignore`, `AGENTS.md` y la eliminación de `docs/ui/reference-v2.png`.
  `web_carros/` y `C:\VINOVA-COMERCIAL` no se modificaron ni publicaron.
- RCT-11 queda **PASS CONDICIONADO**: la misión técnica local finaliza con
  veredicto B. D-025, D-010, staging/DNS/TLS, proveedores, capacidad formal,
  pentesting autorizado, beta humana y aceptación empresarial/jurídica
  permanecen abiertos y fuera de la autoridad de este cierre.

**EN.** RCT-11 closes the local technical mission with a conditioned verdict.
The published branch is not production authorization; external evidence and
Owner decisions remain mandatory.

## Bloqueos y próxima acción

- `BLOCKED_EXTERNAL`: aceptación o actualización para D-025, evidencia de
  rotación D-010, staging, DNS/TLS, proveedores reales, revisión jurídica,
  beta humana y autorización productiva.
- Próxima acción exacta: cerrar RCT-11 con matriz y publicación fast-forward;
  después, Owner/Operaciones debe resolver D-010 y decidir D-025, habilitar un
  staging autorizado con DNS/TLS y ejecutar allí los gates externos aplicables.

**EN.** This is the sole active RCT resume point. Evidence remains local and
does not imply provider reception, legal approval, staging approval, or
production readiness.
