# F21 — Estado activo

Fecha de inicio: 2026-11-04.

## Fase

- **F21.0 — inventario y gates:** en curso.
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
| daemon ClamAV | adaptador presente, runtime por verificar | probar solo con firma EICAR de prueba si hay entorno aislado |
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
- **F21.6 inventario responsive:** 1.443 patrones URL clasificados; 778 son
  candidatos HTML. La matriz contiene 6.889 filas para ocho viewports exactos,
  distingue 430 rutas dinámicas bloqueadas y excluye justificadamente API,
  webhooks, health checks, descargas, redirecciones y acciones sin GET.

## Próxima acción

Ejecutar la biblioteca responsive F21 en Chromium QA, conservar evidencia
privada y cerrar los gates de regresión. Los gates externos no se presentarán
como aprobados.
