# F21 — Estado activo

Fecha de inicio: 2026-11-04.

## Fase

- **F21 — integraciones, inventario y responsive:** cierre técnico local completado.
- **Rama autorizada:** `integration/lite-pro`.
- **HEAD inicial:** `4042bcf5b03724c5a19d3eed28332338b63e6452`.
- **Exclusiones:** `web_carros/`, repositorio comercial, instalador F18,
  `main`, merge y despliegue.

## Línea base preservada

- F20 cerró el perfil QA `full` con 2.791 pruebas PostgreSQL aprobadas y
  37 E2E Chromium aprobadas.
- Los cambios locales preexistentes de `.gitignore` y la eliminación de
  `docs/ui/reference-v2.png` pertenecen al propietario y no se incorporan.
- El módulo SRI está OFF por defecto, separa la factura interna del documento
  tributario y bloquea producción.
- Correo, WhatsApp y análisis de archivos externos están OFF por defecto.
- ClamAV dispone de un adaptador `INSTREAM` limitado a loopback; CDR falla
  cerrado cuando se exige sin proveedor.
- Strix no forma parte del entorno instalado.

## Gates constatados sin revelar valores

| Gate | Estado inicial | Decisión |
|---|---|---|
| credenciales SMTP externo | ausentes | usar únicamente QA local controlado |
| Meta WhatsApp Business | credenciales ausentes | contrato y mocks; ningún envío real |
| certificado/clave SRI QA | ausentes | no firmar ni transmitir |
| Strix/LLM | ejecutable y credencial ausentes | evaluación reproducible; no ejecutar ataque |
| daemon ClamAV | adaptador y runtime verificados en QA aislado | repetir en infraestructura candidata antes de producción |
| CDR homologado | ausente | mantener bloqueo fail-closed |

## Referencias oficiales contrastadas

- SRI publica el esquema off-line, la ficha técnica 2.34 actualizada a julio
  de 2026 y XSD de factura hasta la versión 2.1.0.
- ClamAV documenta `INSTREAM`, su framing por bloques y el error explícito al
  superar `StreamMaxLength`.
- Strix 1.7.0 declara licencia Apache-2.0, Python 3.12+, Docker, un modelo LLM
  obligatorio y telemetría configurable; la ejecución requiere aprobar antes
  proveedor, transferencia de datos, coste y alcance.
- La documentación de Meta no pudo recuperarse en esta sesión por límites HTTP;
  cualquier adaptador se mantendrá detrás de una interfaz y se validará con
  contratos simulados hasta completar esa revisión primaria.

## Avances

- **F21.2 SMTP local:** implementado y probado. El adaptador genera texto y
  HTML escapado, usa un identificador opaco estable y fue aceptado por Mailpit
  real en localhost. Ocho pruebas aprobaron; no se contactó un proveedor ni un
  destinatario externo.
- **F21.3 WhatsApp:** contrato Meta implementado detrás del proveedor `meta`,
  todavía OFF. Exige plantilla aprobada, E.164, endpoint permitido y
  configuración completa; challenge/firma/callbacks se verifican con mocks sin
  red. La revisión primaria de Meta sigue pendiente por HTTP 429.
- **F21.4 ClamAV:** probado con daemon oficial 1.5.4 y firmas 28173, limitado a
  loopback. Archivo limpio aceptado y patrón EICAR no dañino detectado; 11
  regresiones aprobaron. El stack fue apagado ordenadamente. CDR continúa
  bloqueado y fail-closed por falta de motor homologado.
- **F21.1 SRI/XSD:** paquete oficial de factura 2.1.0 y ficha 2.34 descargados a
  evidencia privada con hashes. El XML sintético de VINOVA validó contra el XSD
  oficial; 12 pruebas aprobaron. Firma XAdES, SOAP, SRI QA, RIDE y producción
  siguen bloqueados y no se presentan como implementados.
- **F21.5 Strix:** reevaluado en versión 1.7.0. No se ejecutó: faltan binario,
  modelo/credencial LLM, aprobación de proveedor/transferencia y presupuesto.
  Se documentó el alcance aislado y el procedimiento de parada requerido.
- **F21.6 inventario responsive:** 1.444 patrones URL clasificados; 697 son
  candidatos HTML. La matriz contiene 6.323 filas para ocho viewports exactos,
  distingue 361 rutas dinámicas bloqueadas y excluye justificadamente API,
  webhooks, health checks, descargas, redirecciones y acciones sin GET.
- **F21.7/F21.8 Chromium:** 386 combinaciones ejecutadas sobre 145 rutas, con
  357 `PASS`, 22 `NOT_APPLICABLE`, 7 `BLOCKED`, 0 `FAIL` y 360 capturas reales.
  Se corrigieron filtros sin etiqueta, el grupo táctil de canales externos,
  la etiqueta de cookies y el favicon. Los bloqueos restantes están documentados.
- **Evidencia responsive:** paquete privado de 62.688.309 bytes, SHA-256
  `0BC932EB794BC37CA9C623A2037C1520238C1D2124E263BC378E0AB52EDE68BE`.
- **Perfil integral final:** 9/9 controles, 2.801 pruebas PostgreSQL aprobadas,
  42 omitidas, 2 advertencias esperadas y 38 E2E Chromium aprobadas. La primera
  corrida detectó una expectativa obsoleta de 14 escenarios; se actualizó a 15
  y la repetición integral quedó verde.
- **Evidencia integral:** paquete privado de 461.656.560 bytes, SHA-256
  `282F074B87AEE29E2E00DF66A6C90E97909F78B47B6841D9F440EDF89202EAF9`.

## Cierre y próxima acción

Los ocho commits F21 hasta `91548af1` se publicaron exclusivamente en
`origin/integration/lite-pro`, sin force push, merge ni despliegue. La próxima
acción es atender los gates externos; permanecen pendientes y no se presentan
como aprobados.
