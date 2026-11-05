# Configurar la base SRI de VINOVA PRO

Fecha de corte: 2026-11-04.

Esta guía describe la base técnica ampliada en F21. **No convierte VINOVA PRO
en un emisor electrónico autorizado**. La validación local contra el XSD
oficial está implementada; firma XAdES, transporte, autorización real y RIDE
siguen pendientes. Producción permanece bloqueada deliberadamente.

## 1. Requisitos previos

Antes de habilitar pruebas, la empresa debe contar con datos tributarios
revisados, establecimientos y puntos de emisión autorizados, y una factura
interna sintética o de QA. Para una futura integración oficial también serán
necesarios un certificado de firma autorizado, custodia segura de su clave y
acceso a los servicios del SRI. No guarde certificados, contraseñas ni secretos
en Git, documentación o variables compartidas sin un gestor de secretos.

La referencia oficial revisada para este corte es:

- <https://www.sri.gob.ec/web/intersri/facturacion-electronica>

El SRI publica allí sus fichas y paquetes XML/XSD. El ambiente de pruebas no
otorga validez tributaria y un comprobante requiere firma electrónica para
tener validez legal. VINOVA no redistribuye esos paquetes en este repositorio.

## 2. Habilitación cerrada para QA

En un entorno aislado, parta del archivo `.env` correspondiente y establezca:

```dotenv
VINOVA_MODULE_SRI_ENABLED=True
VINOVA_SRI_SCHEMA_VERSION=2.1.0
VINOVA_SRI_XSD_PATH=C:\ruta-privada\factura_V2.1.0.xsd
VINOVA_SRI_SIGNING_PROVIDER=disabled
VINOVA_SRI_TRANSPORT_PROVIDER=disabled
```

El valor global está en `False` por defecto. Los proveedores deben conservarse
en `disabled`: F21 no incorpora un firmador ni un transporte homologado. No
existe una variable soportada que habilite producción.

El XSD y `xmldsig-core-schema.xsd` deben proceder de las fuentes oficiales y
permanecer fuera de Git. El validador opera sin red, no resuelve entidades y
comprueba que el XML conserve la huella registrada.

Después de reiniciar la aplicación, una persona con `sri.manage` global puede
abrir el centro empresarial y completar, para la única compañía del despliegue:

1. RUC, razón social, nombre comercial y dirección matriz revisados;
2. ambiente `Pruebas`;
3. establecimientos y puntos de emisión autorizados;
4. secuencial inicial acordado para QA;
5. activación explícita de la configuración de esa empresa.

El formulario no acepta el estado como entrada y no solicita certificado ni
contraseña. El backend calcula si la configuración está incompleta, en borrador
o lista para pruebas.

## 3. Generación local disponible

Desde una factura interna coherente con su empresa y sucursal, el servicio SRI
puede reservar un secuencial de forma transaccional, crear una clave de acceso
de 49 dígitos y generar un XML **sin firma** con impuestos por línea y totales.
Después puede validarlo contra el XSD configurado. La huella SHA-256 y
la referencia a la factura se conservan por separado en
`SriElectronicDocument`.

Repetir la operación sobre la misma factura devuelve el mismo documento y no
consume otro secuencial. Los estados locales son `XML_GENERATED` y, tras una
validación satisfactoria, `XSD_VALIDATED`; nunca se presentan como recibido,
autorizado o entregado al cliente.

## 4. Comprobaciones mínimas de QA

```powershell
$env:DJANGO_SETTINGS_MODULE='config.settings.test'
$env:VINOVA_QA_IGNORE_PROJECT_ENV='1'
python manage.py check
python manage.py makemigrations --check --dry-run
python -m pytest apps/sri_integration/tests/test_sri_base.py `
  apps/enterprise/tests/test_global_scope_v170.py -q
```

Además, una evaluación tributaria real debe comprobar los establecimientos y
secuencias con el SRI. No use datos, certificados ni comprobantes productivos
en una prueba automatizada.

## 5. Gates obligatorios antes de producción

| Gate | Estado F21 | Evidencia necesaria |
|---|---|---|
| XSD oficial | Verificado local | paquete 2.1.0, dependencia XMLDSIG y pruebas positiva/negativa; falta custodia operativa del paquete |
| Firma XAdES | No implementada | certificado QA autorizado, gestor de secretos y verificación criptográfica |
| Recepción/autorización | No implementada | integración contra ambiente de pruebas y respuestas reales auditadas |
| Contingencia y reintentos | Pendiente | códigos oficiales, idempotencia y recuperación probadas |
| RIDE | No implementado | representación derivada únicamente de un comprobante autorizado |
| Producción | Bloqueada | aprobación empresarial/tributaria, doble control y gates anteriores cerrados |

Ni el flag global ni la activación de empresa sustituyen estos gates. La
responsabilidad de autorizar la operación fiscal corresponde al titular y a
sus asesores tributarios; la evidencia local F21 solo valida generación y XSD
en QA, no una emisión ni autorización oficial.

## 6. Desactivación segura

Establezca `VINOVA_MODULE_SRI_ENABLED=False` y reinicie los procesos web y
Celery. La navegación, URLs y API quedan cerradas, pero la trazabilidad ya
persistida no se borra. No elimine secuencias ni documentos para “reiniciar” el
módulo; cualquier corrección histórica requiere una política tributaria y de
auditoría aprobada.
