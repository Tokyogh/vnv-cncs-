# VINOVA PRO — Informe final F21

Fecha de cierre local: 2026-11-05. Rama: `integration/lite-pro`.

## 1. Estado inicial y alcance

F21 partió de `4042bcf5b03724c5a19d3eed28332338b63e6452`, cierre F20 con
2.791 pruebas PostgreSQL y 37 E2E Chromium aprobadas. Se trabajó únicamente en
el repositorio de desarrollo. No se modificaron `web_carros/`, el repositorio
comercial, `main`, el instalador F18 ni infraestructura productiva.

Los cambios locales preexistentes de `.gitignore` y la eliminación de
`docs/ui/reference-v2.png` se preservaron sin incorporarlos a los commits F21.
`nd.txt` continúa presente solo en el árbol local original, ignorado, no
trackeado y fuera del índice; no se leyó ni se publicó. Toda credencial que haya
aparecido en ese archivo o en el historial debe rotarse antes de cualquier
publicación, aunque el archivo actual esté ignorado.

## 2. Estado de integraciones

| Integración | Estado F21 | Evidencia y límite |
|---|---|---|
| SMTP | **PROBADO LOCAL** | Mailpit real en localhost aceptó texto/HTML UTF-8 enviado a `.invalid`; no prueba entrega externa ni rebote |
| WhatsApp Business | **PARCIAL / PROVEEDOR PENDIENTE** | adaptador Meta, plantillas, E.164, firma, replay y estados cubiertos con simulador; sin credenciales, tráfico ni coste real |
| ClamAV | **PROBADO LOCAL** | daemon oficial 1.5.4 en loopback; archivo benigno limpio y patrón EICAR detectado |
| CDR | **NO IMPLEMENTADO / BLOQUEADO** | no existe motor homologado; cuando se exige, la cuarentena falla cerrada |
| SRI/XSD | **PROBADO LOCAL** | XML sintético validado sin red contra factura XSD 2.1.0 oficial configurable |
| SRI/XAdES y SOAP | **NO IMPLEMENTADO / BLOQUEADO** | faltan certificado QA autorizado, firma revisada, recepción, autorización, RIDE y custodia operativa |
| Strix | **NO EJECUTADO** | faltan binario fijado, LLM/credencial autorizada, política de datos, presupuesto y aprobación concreta |

Todos los proveedores permanecen deshabilitados por defecto. Ninguna prueba
contactó clientes, Meta, SRI, un SMTP comercial ni otros destinos productivos.

## 3. SRI: XML, firma y contrato

Se incorporó `lxml` fijado con hashes para los runtimes soportados y un
validador XML seguro: parser sin entidades, sin red y sin recuperación,
verificación de huella, XSD privado configurable, validación de IVA/totales y
auditoría sin copiar el comprobante al error persistido. Solo una validación
realmente satisfactoria produce `XSD_VALIDATED`.

Se consultó la ficha técnica SRI 2.34 y el paquete oficial de factura 2.1.0.
Los originales y sus hashes se conservan en evidencia privada, no en Git.
Doce pruebas aprobaron, incluida validación positiva contra el XSD oficial y
rechazo con esquema incompatible.

No se ejecutó firma XAdES ni se simuló como aprobada. Tampoco se implementó o
invocó SOAP de recepción/autorización. Los estados `GENERATED`,
`XSD_VALIDATED`, `SIGNED`, `RECEIVED` y `AUTHORIZED` siguen diferenciados;
`RECIBIDA` nunca se interpreta como autorización.

Detalle: [SRI/XSD oficial](04-sri-xsd-oficial.md) y
[configuración SRI](../CONFIGURAR-SRI-VINOVA.md).

## 4. Correo y WhatsApp

El correo genera texto y HTML seguro desde contenido administrable escapado,
con enlaces detectados y un `Message-ID` opaco estable. Mailpit aceptó el
mensaje y su API local confirmó asunto, UTF-8, texto y HTML. Esto se clasifica
como aceptación SMTP local, no como entrega final.

WhatsApp añadió configuración empresarial cerrada, plantillas aprobadas,
destinos E.164, endpoint restringido, timeouts, errores transitorios,
challenge, firma HMAC, protección de replay e interpretación monotónica de
`sent`, `delivered`, `read` y `failed`. Veinticinco pruebas aprobaron y una
prueba viva quedó omitida por falta deliberada de proveedor. La documentación
primaria de Meta debe reconfirmarse antes de fijar una versión Graph API.

Detalle: [SMTP QA](01-correo-smtp-qa.md) y
[WhatsApp Business](02-whatsapp-business.md).

## 5. Antivirus y CDR

La composición QA de ClamAV usa la imagen oficial fijada por digest y publica
solo `127.0.0.1:3310`. El flujo `INSTREAM` se probó con contenido benigno y el
patrón EICAR estándar ensamblado en memoria; no se utilizó malware real. El
límite de stream, la caída del motor y la detección mantienen el archivo
bloqueado. Once regresiones aprobaron; la repetición viva focal aprobó dos.

CDR no se presentó como antivirus: no existe proveedor homologado y
`VINOVA_FILE_CDR_REQUIRED=true` produce `cdr_provider_unavailable`, conservando
la cuarentena. Permanecen pendientes campañas vivas ampliadas con archivos
corruptos y contenedores anidados.

Detalle: [antivirus y CDR](03-antivirus-cdr.md).

## 6. Strix y seguridad autorizada

Se evaluó Strix 1.7.0, Apache-2.0, Python 3.12+, Docker y requisito de LLM. No se
ejecutó una prueba ofensiva porque no existen proveedor/modelo aprobado,
credencial QA, presupuesto ni autorización de transferencia y retención. Se
documentaron target loopback, datos sintéticos, allowlist, límites y parada para
una futura ejecución. Por tanto, F21 no reporta hallazgos Strix ni certificación
externa.

Detalle: [gate Strix](05-strix-gate.md).

## 7. Inventario y biblioteca responsive

El generador clasificó 1.444 patrones URL:

| Clase | Patrones | Tratamiento |
|---|---:|---|
| HTML | 697 | matriz en ocho viewports |
| API JSON | 545 | pruebas backend/API; sin captura |
| acción sin GET | 82 | excluida para evitar mutaciones |
| redirección | 97 | sin pantalla independiente |
| descarga/esquema | 18 | validación funcional |
| health | 3 | probe operativo |
| webhook | 2 | máquina a máquina |

De las 697 superficies HTML, 336 tienen URL estática y 361 requieren parámetros
dinámicos. El administrador Django aporta 476 patrones y se verificaron tres
pantallas representativas sin extrapolar esa muestra al resto.

La ejecución final Chromium recorrió 386 combinaciones sobre 145 rutas y los
ocho tamaños requeridos cuando la pantalla era crítica:

| Resultado ejecutado | Cantidad |
|---|---:|
| `PASS` | 357 |
| `NOT_APPLICABLE` | 22 |
| `BLOCKED` | 7 |
| `FAIL` | 0 |
| capturas reales | 360 |

La matriz global contiene 6.323 filas: además de lo ejecutado conserva 2.302
combinaciones `NOT_EXECUTED` y 2.888 combinaciones dinámicas `BLOCKED`. No se
declara cobertura visual total de rutas parametrizadas, estados de error,
modales ni navegador móvil físico.

Los siete bloqueos ejecutados son:

- dos respuestas 403 correctas de Staff Access por falta de 2FA;
- dos respuestas 404 correctas del registro público deshabilitado;
- tres pantallas del administrador Django a 390 px con controles heredados
  menores a 24 px, pendientes de revisión manual o personalización.

## 8. Defectos visuales reproducidos y corregidos

El primer barrido produjo 26 fallos verificables. Se corrigieron:

- etiquetas accesibles en filtros de empresas, sucursales, ayuda, documentos,
  notificaciones e importaciones;
- semántica `fieldset` y objetivos táctiles de canales externos;
- nombre accesible de la categoría necesaria de cookies;
- favicon ausente en superficies heredadas;
- clasificación de 82 acciones POST para no navegarlas como pantallas;
- manejo explícito de rutas con feature flag/2FA y redirecciones;
- autenticación sintética del portal y activación controlada de módulos en QA.

La repetición final dejó cero `FAIL`, cero error de página y cero error de
consola no explicado por un gate registrado. La inspección humana de muestras
móvil/escritorio confirmó navegación y layout legibles; las tablas estrechas
mantienen scroll interno. Esta revisión no equivale a auditoría WCAG completa.

## 9. Evidencia visual

La colección completa permanece fuera de Git:

- paquete: `private/qa_reports/f21-responsive-evidence-20261105.zip`;
- tamaño: 62.688.309 bytes;
- SHA-256: `0BC932EB794BC37CA9C623A2037C1520238C1D2124E263BC378E0AB52EDE68BE`;
- ejecución fuente:
  `private/qa_reports/e2e-targeted-20261104-204904-903/chromium/responsive-f21/`.

Git conserva el [índice](../capturas-responsive/README.md), cuatro muestras
sintéticas representativas, el inventario JSON, la matriz CSV, el resumen y el
procedimiento de regeneración; no conserva la colección completa de 360 PNG ni
el ZIP de 62 MB.

El perfil integral generó además evidencia privada independiente:

- reporte: `qa-2c84ee5d5b2d49268a45c767ecff8505.{json,html}`;
- paquete E2E: `qa-2c84ee5d5b2d49268a45c767ecff8505-e2e-evidence.zip`;
- tamaño: 461.656.560 bytes;
- SHA-256: `282F074B87AEE29E2E00DF66A6C90E97909F78B47B6841D9F440EDF89202EAF9`.

Estos artefactos permanecen ignorados y fuera de Git. El runner marcó los nueve
controles locales como aprobados, pero conservó `release_ready=false` porque el
perfil local no sustituye los gates externos enumerados en este informe.

## 10. Pruebas ejecutadas

| Bloque | Resultado |
|---|---|
| SMTP Mailpit + regresiones F20/F21 | 8 aprobadas |
| WhatsApp/entrega externa | 25 aprobadas, 1 omitida por gate vivo |
| ClamAV/cuarentena F20/F21 | 11 aprobadas; repetición viva 2 aprobadas |
| SRI base + XSD oficial | 12 aprobadas |
| E2E biblioteca F21 | 1 aprobada en 433,87 s; 386 registros internos, 0 `FAIL` |
| Ruff focal y `git diff --check` | aprobados |
| auditor bilingüe estricto | código F21 conforme; el comando global sigue fallando por dos scripts F18 del instalador, fuera del alcance |
| regresión de inventario E2E | 1 aprobada; expectativa actualizada de 14 a 15 escenarios y presencia F21 exigida |
| perfil PostgreSQL `full` | 9/9 controles, 0 advertencias del runner, 0 fallos; 2.801 aprobadas, 42 omitidas y 2 advertencias esperadas; 38 E2E Chromium aprobadas |
| Gitleaks final | aprobado sobre el índice definitivo: 0 hallazgos en 202,18 KB |

La primera corrida integral reprodujo un único fallo: un test de calidad aún
esperaba 14 archivos E2E después de incorporar F21. Se actualizó el contrato a
15 escenarios y se añadió la comprobación explícita de la función F21. La
regresión focal pasó y la segunda corrida integral aprobó los nueve controles.

## 11. Documentación y trazabilidad

Se actualizaron README, arquitectura, módulos, estado actual, permisos, guía
beta, mapa funcional F21, documentación SRI/comunicaciones/archivos/Strix y la
biblioteca responsive. No se añadieron permisos nuevos: SRI reutiliza
`sri.manage`, comunicaciones reutilizan `notifications.*` y archivos conservan
`documents.*` más autorización/ownership.

El auditor bilingüe no detectó encabezados, docstrings complejas ni comentarios
web faltantes en F21. Conserva dos pendientes preexistentes en
`installer/windows_demo/build.ps1` y `installer/windows_demo/runtime/Common.ps1`;
no se modificaron porque F21 excluye expresamente reconstruir el instalador.

## 12. Commits y publicación

Commits estables ya creados antes del bloque responsive final:

- `c4851666` — inventario y gates externos;
- `fb0f08e1` — SMTP QA local;
- `2be9a2af` — contrato WhatsApp Business;
- `87b8c017` — ClamAV real en QA;
- `5b785fa4` — validación XSD oficial SRI;
- `8ed00dfa` — gate Strix;
- `4d5e06a1` — inventario inicial responsive;
- `91548af1` — biblioteca responsive, regresiones y cierre técnico F21.

Los ocho commits F21 hasta `91548af1` se publicaron en
`origin/integration/lite-pro` después de confirmar divergencia 0/8. No se usó
force push, merge ni despliegue. Los cambios preexistentes del propietario
permanecieron fuera del índice.

## 13. Pendientes externos y veredicto

Pendientes externos:

- certificado QA, XAdES, SOAP, autorización, RIDE y custodia SRI;
- SMTP comercial con TLS/autenticación, entrega/rebote y remitente homologado;
- cuenta Meta, plantillas, callbacks, costes y consentimiento aprobados;
- CDR homologado y ClamAV desplegado en infraestructura candidata;
- Strix con modelo/proveedor, transferencia, presupuesto y autorización;
- rutas dinámicas/estados visuales restantes, navegador físico y beta humana;
- staging, DNS/TLS, restore, capacidad, revisión legal y proveedores reales.

**Veredicto:** F21 cierra el trabajo local independiente de integraciones y una
biblioteca responsive reproducible, con el perfil local `full` aprobado, pero
**no declara `PRODUCTION READY` ni integraciones externas operativas**. El
candidato puede continuar hacia beta controlada; la promoción a producción
requiere los pendientes externos anteriores.
