# F20 — Inventario focalizado de capacidades

Fecha de corte: 2026-11-03

## Clasificación

| Área | Estado inicial | Evidencia real | Brecha autorizada F20 |
|---|---|---|---|
| Mensajes Staff → cliente | **IMPLEMENTADO F20 / PROVEEDOR PENDIENTE** | vista previa, scope, preferencias, cola Celery, idempotencia, intentos y estados separados | configurar y homologar un proveedor real fuera de QA |
| Campañas | **EXISTE Y FUNCIONA** para canal interno | segmentación, consentimiento vigente, snapshot, revisión, confirmación y auditoría | `Campaign.Channel` solo admite `in_app`; no afirmar entrega externa |
| Citas y avisos | **VERIFICADO F20** | F19 cubre ownership, estados, capacidad, contacto humano y avisos internos; F20 enlaza correo transaccional por preferencia, cola e idempotencia | proveedor SMTP real pendiente; QA usa buzón en memoria y no afirma entrega final |
| WhatsApp Business | **ADAPTADOR LOCAL / PROVEEDOR PENDIENTE** | contrato común, preferencia, consentimiento, cola y webhook HMAC; cerrado por defecto | integrar y homologar Meta u otro proveedor autorizado sin llamadas reales en QA |
| Validación de archivos | **EXISTE Y FUNCIONA** | extensión, tamaño, contenido contextual y storage privado | no equivale a antivirus ni CDR |
| Antivirus/CDR | **PIPELINE F20 / GATES EXTERNOS** | cuarentena, integridad SHA-256, ClamAV INSTREAM local, reintentos y bloqueo de portal/descarga | daemon ClamAV real no probado; CDR sin proveedor homologado falla cerrado |
| Onboarding por sucursal | **IMPLEMENTADO F20** | selector RBAC, 8 pasos requeridos y SRI opcional calculados desde datos actuales | beta humana y enlaces condicionados por permisos específicos pendientes |
| Simulador financiero | **IMPLEMENTADO F20** | precio publicado, entrada, tasa, plazo, cuota/interés/total con `Decimal` y CTA al CRM con consentimiento | no integra ni representa condiciones de una entidad financiera |
| Analítica comercial | **AMPLIADA F20** | leads, ventas, pagos, funnel, antigüedad desde alta, umbral explícito y desempeño por alcance | coste/margen vehicular sigue no disponible en el modelo |
| Rentabilidad de repuestos | **IMPLEMENTADA COMO POTENCIAL** | precio/coste/stock reales, salidas confirmadas, margen unitario/potencial y ratio simple | no equivale a utilidad contable realizada; artículos sin coste se excluyen y contabilizan |
| SRI base | **BASE LOCAL F20 / GATES EXTERNOS** | doble activación, estado calculado, secuencial transaccional, clave de acceso, borrador tributario separado y XML sin firma | faltan validación con XSD oficial, XAdES-BES, SOAP, autorización real y RIDE; producción bloqueada |
| Factura interna | **EXISTE Y FUNCIONA** | comprobantes internos, líneas, pagos, PDF y portal | debe permanecer separada del comprobante tributario |
| Responsive | **EXISTE Y FUNCIONA PARCIALMENTE** | drawers, tablas adaptables, CSS modular y F19 en ocho anchos | ampliar cobertura de superficies F20; comparación pixel a pixel sin imagen accesible queda pendiente |
| Strix | **DEPENDIENTE DE HERRAMIENTA/PROVEEDOR** | Docker local disponible; herramienta externa no instalada | no hay clave LLM suministrada ni autorización de transferencia a proveedor; solo factibilidad documental |

## Decisiones de reutilización

1. Extender `notifications` para entregas externas; no crear un segundo centro de mensajes.
2. Integrar WhatsApp como adaptador del mismo contrato de entrega.
3. Crear seguridad de archivos como servicio transversal y enlazar documentos
   privados/importaciones/certificados gradualmente, sin confundir validación con
   inspección.
4. Calcular onboarding desde los modelos vigentes de cada sucursal.
5. Ubicar simulación financiera en el dominio comercial, separada de ventas y
   sin representar una oferta bancaria.
6. Extender `analytics`/`inventory`; no introducir datos de mercado.
7. Evolucionar `sri_integration` y protegerlo con feature flag; no mezclar sus
   estados con `InvoiceRecord`.

## Límites inmediatos

- Ningún proveedor externo se invoca en QA.
- SMTP/API aceptado no se registra como “entregado” sin callback o evidencia.
- Un documento pendiente o fallido no se libera cuando la política exige
  inspección.
- El ambiente oficial SRI y sus endpoints quedan excluidos de las pruebas.
- Strix no se ejecuta hasta disponer de clave QA autorizada, política de datos y
  target efímero explícito.
