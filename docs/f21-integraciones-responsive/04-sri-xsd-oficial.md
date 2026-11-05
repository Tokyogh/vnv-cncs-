# F21 — SRI: XML y XSD oficial

Fecha de consulta y prueba: 2026-11-04.

## Fuentes

- [portal oficial de facturación electrónica del SRI](https://www.sri.gob.ec/web/intersri/facturacion-electronica);
- [ficha técnica SRI de comprobantes electrónicos off-line 2.34](https://www.sri.gob.ec/o/sri-portlet-biblioteca-alfresco-internet/descargar/f8d9bb36-5632-4f96-b463-b9265b55338c/FICHA%20TE%CC%81CNICA%20COMPROBANTES%20ELECTRO%CC%81NICOS%20ESQUEMA%20OFFLINE%20Versio%CC%81n%202.34.pdf),
  actualizada en julio de 2026;
- paquete oficial `XML y XSD Factura.zip`, con factura 2.1.0;
- esquema XMLDSIG publicado por W3C, dependencia declarada por el XSD.

Los artefactos se conservaron únicamente bajo
`private/qa_reports/f21-sri-official-20261104/`, ruta ignorada por Git.

| Artefacto | SHA-256 |
|---|---|
| ficha SRI 2.34 | `7333aebfbdf2cb3ba83f9fc67a7a7f0346ca59506480a260cc42f96dbdfc13c9` |
| paquete factura XSD/XML | `ba1ff0c4e329fe759c3f88dc75f2975780b315b6eb3d0069071b77c1f26fec03` |
| XMLDSIG XSD de W3C | `d102ad3df7664c307e0c2c776ba4a90513b1969974d8a940bae1a77f9f21e15d` |

No se redistribuyen estos archivos en el repositorio.

## Implementado y probado

- dependencia `lxml` fijada con hashes para Python 3.12 en Windows x64 y
  Linux x86-64;
- totales IVA y detalle tributario por línea según la tabla vigente de tarifas;
- rechazo de tarifas no mapeadas y de totales incoherentes;
- parser sin entidades, sin red y sin modo de recuperación;
- XSD configurable mediante ruta privada;
- verificación de huella antes de validar;
- estado `XSD_VALIDATED` únicamente tras `XMLSchema.assertValid`;
- fallo cerrado con código normalizado y auditoría, sin copiar datos del XML al
  error persistido.

Evidencia:

```text
VINOVA_F21_SRI_XSD_PATH=<ruta privada a factura_V2.1.0.xsd>
python -m pytest apps/sri_integration/tests/test_sri_base.py -q
12 passed
```

La factura sintética generada por VINOVA validó contra el XSD oficial 2.1.0.
También se verificó un rechazo con un esquema incompatible.

## No implementado / gates externos

- XAdES-BES 1.3.2 y verificación criptográfica: falta certificado QA autorizado
  y una implementación revisada; la ficha aún especifica RSA-SHA1, decisión que
  requiere evaluación criptográfica y tributaria explícita;
- recepción SOAP y consulta asíncrona de autorización: contrato oficial
  identificado, pero no se transmite un XML sin firma;
- ambiente de pruebas SRI: no usado por falta de certificado/autorización;
- persistencia privada del XML firmado y respuesta autorizada;
- RIDE derivado exclusivamente de un comprobante autorizado;
- entrega al receptor;
- producción: bloqueada.

La respuesta `RECIBIDA` del servicio de recepción no equivale a
`AUTORIZADO`; el gate de autorización debe cerrarse por separado.
