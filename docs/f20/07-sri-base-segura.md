# F20 — Base SRI segura y opcional

Fecha de corte: 2026-11-04.

## Resultado real

El módulo queda deshabilitado por defecto mediante
`VINOVA_MODULE_SRI_ENABLED=false`. Aunque el operador habilite el módulo en la
instalación, cada empresa debe activar expresamente su propia configuración.
Mientras el flag global está apagado, las pantallas responden 404, la API no
autoriza acceso y el centro empresarial no muestra enlaces SRI.

La factura interna (`InvoiceRecord`) sigue siendo un documento comercial. El
nuevo `SriElectronicDocument` guarda solamente el estado tributario, la clave de
acceso, la huella del XML y referencias de trazabilidad. No copia XML ni
respuestas SOAP con datos personales en columnas de texto.

## Controles implementados

- el navegador ya no puede elegir el estado de configuración;
- el backend calcula `no configurado`, `borrador` o `listo para pruebas`;
- producción se rechaza salvo un gate de configuración separado, apagado por
  defecto;
- la preparación exige factura, empresa y sucursal coherentes;
- el secuencial se reserva dentro de una transacción con bloqueo de fila;
- un segundo intento sobre la misma factura devuelve el mismo documento y no
  consume otro número;
- la clave de acceso tiene 49 dígitos y dígito verificador módulo 11;
- el XML generado permanece en `XML_GENERATED (sin validar)` y conserva una
  huella SHA-256;
- los estados `XSD_VALIDATED`, `SIGNED`, `RECEIVED` y `AUTHORIZED` existen para
  modelar transiciones futuras, pero este bloque no ofrece ninguna acción que
  permita alcanzarlos.

## Referencia oficial revisada

Se contrastó la página técnica oficial del SRI vigente al corte. Publica la
ficha del esquema off-line 2.34 (julio de 2026) y esquemas de factura hasta la
versión XML/XSD 2.1.0. El propio SRI indica que el ambiente de pruebas no tiene
validez tributaria y que la validez legal exige firma electrónica:

- https://www.sri.gob.ec/web/intersri/facturacion-electronica
- paquete oficial anunciado por el SRI:
  `XML y XSD Factura.zip` (no se redistribuye en este repositorio).

## Gates pendientes — no verificados

| Gate | Estado | Motivo |
|---|---|---|
| XSD oficial completo | **PENDIENTE EXTERNO** | falta aprobar incorporación/licencia del paquete oficial y un validador mantenido |
| XAdES-BES | **NO IMPLEMENTADO** | requiere certificado QA autorizado, custodia de clave y verificación criptográfica |
| recepción/autorización SOAP | **NO IMPLEMENTADO** | no se invocaron endpoints del SRI ni se simularon como éxito real |
| reintentos/contingencia oficial | **PENDIENTE** | depende del contrato de transporte y códigos reales de respuesta |
| RIDE | **NO IMPLEMENTADO** | solo debe emitirse desde un comprobante autorizado y datos validados |
| producción | **BLOQUEADA** | requiere evidencia QA, aprobaciones empresariales/tributarias y doble control |

`VINOVA_SRI_SIGNING_PROVIDER` y `VINOVA_SRI_TRANSPORT_PROVIDER` permanecen en
`disabled`. No se almacenó ni solicitó una contraseña de certificado y no se
realizó ninguna transmisión externa.

## Verificación ejecutada

```text
python -m pytest apps/sri_integration/tests/test_sri_base.py \
  apps/enterprise/tests/test_global_scope_v170.py -q
12 passed

python manage.py check
System check identified no issues

python manage.py makemigrations --check --dry-run
No changes detected

ruff check apps/sri_integration apps/common/modules.py apps/enterprise/views.py
All checks passed
```

La suite cubre OFF global, activación por empresa, bloqueo de producción,
estado no manipulable, separación de factura, idempotencia, consumo único de
secuencial, formato de clave y clasificación explícita del XML como no validado.
