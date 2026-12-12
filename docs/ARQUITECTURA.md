# Arquitectura

> **Propósito.** Explica fronteras de dominio, capas, datos, integraciones y
> controles para desarrollo, arquitectura y Seguridad. Describe la rama activa,
> no una certificación externa ni una topología productiva aprobada.
> **Estado:** vigente durante RCT.

Cada app debe separar: `models.py`, `views.py`, `forms.py`, `services.py`, `selectors.py`, `permissions.py`, `api/`, `tests/` y `docs/`.

## Roles múltiples

Un usuario puede tener varios roles al mismo tiempo y esos roles pueden ser globales o por sucursal. Esto evita depender de un rol genérico llamado trabajador.

Roles base: superadmin, admin_general, admin_sucursal, gerente_comercial, jefe_inventario, vendedor, asesor_postventa, facturacion, bodega, marketing, soporte_cliente, auditor y cliente.

## Vehículos

El vehículo soporta galería de fotos, modelo 3D opcional, fallback visual cuando no hay 3D, recursos reutilizables y especificaciones por partes con imagen propia. Los originales fotográficos residen en almacenamiento privado; `VehicleImageVariant` limita los derivados públicos WebP/AVIF por recurso, formato y ancho. Publicación, ocultación y desvinculación sincronizan esos derivados desde servicios transaccionales, y las plantillas públicas nunca resuelven el original.

## CRM, analítica y onboarding

`apps/leads/` contiene modelos, formularios, selectores, servicios, vistas, API, pruebas y comando demo del pipeline comercial.

`apps/analytics/` conserva interacciones del catálogo y genera agregados
comerciales. F20 añade antigüedad y rotación calculadas desde los datos
registrados, con alcance de sucursal. No inventa coste vehicular ni consulta un
mercado externo. El onboarding se calcula por sucursal desde ocho condiciones
operativas; no persiste un porcentaje manipulable.

Los archivos fuente CSS permanecen modulares y legibles. El include común
`components/head_assets.html` carga el núcleo compartido y selecciona estilos
de página según superficie (`public`, `portal`, `staff`, `auth` o error) y
namespace resuelto. Así se evita enviar CSS de Staff o portal al catálogo sin
introducir un pipeline frontend paralelo.

Flujo principal:

```text
Catálogo público → Lead → Seguimiento/Test drive → Cliente → Cotización/Venta → Analítica
```

## Topología de producción

Nginx es el único servicio expuesto. Web, PostgreSQL, Redis, Celery Worker y Celery Beat comparten una red interna. `app_init` ejecuta una sola vez checks, migraciones y collectstatic. El volumen privado no se monta en Nginx.


## API, integraciones y BI

`apps/api/` actúa como frontera de integración. Separa autenticación, permisos, alcance por sucursal, servicios de idempotencia, tareas webhook, datasets y vistas internas. Los tokens API se vinculan a usuarios de servicio y nunca sustituyen los permisos de negocio.

Flujo de entrada:

```text
Sistema externo → APIClient → alcance + permiso + sucursal → idempotencia → servicio de negocio → auditoría/log
```

Flujo de salida:

```text
Cambio de negocio → señal mínima → WebhookEvent → Celery/webhooks → entrega HMAC → reintento/log
```

Los datasets BI son contratos de lectura versionados; no consultan una base paralela ni introducen multi-tenancy.


## Ayuda y capacitación

`apps/help_center/` mantiene separados los contenidos formativos de la lógica operativa. Los artículos y checklists se cargan mediante un seed idempotente, se filtran por permisos y roles y se asocian a nombres de URL reales para ayuda contextual. El progreso pertenece a cada usuario y los cambios relevantes se auditan. Las copias Markdown viven en `docs/manuals/`.

## Capas y límites

- `views.py`/`api/views.py`: frontera HTTP, método, autenticación y permiso;
- `forms.py`/serializers: tipos, formatos, relaciones y choices autorizadas;
- `selectors.py`: querysets con sucursal, ownership y estados visibles;
- `services.py`: mutaciones, transacciones, locks, auditoría y efectos secundarios;
- `models.py`: relaciones, constraints y estado persistente;
- `tasks.py`: trabajo asíncrono idempotente y acotado.

La UI nunca es una frontera de seguridad. Ocultar un botón no reemplaza el
permiso en vista/servicio, y conocer un ID no evita el selector scoped.

## Configuración modular

Los módulos opcionales se resuelven en backend y navegación. Cuando postventa o
SRI están OFF, navegación, GET, POST, URL directa y API permanecen cerrados. El
SRI requiere además activación por empresa. Los flags no deben dejar tareas,
exports o APIs laterales activas.

El catálogo público de repuestos reutiliza `InventoryItem`, `InventoryCategory`
y `BranchStock`; no crea un inventario paralelo. Su selector proyecta solo
campos públicos y disponibilidad cualitativa, y el flag
`VINOVA_PUBLIC_PARTS_CATALOG_ENABLED` bloquea navegación y URL directa.
La publicación se activa por artículo desde su ficha interna, exige
`inventory.manage_stock`, rechaza servicios/mantenimientos y registra auditoría;
tener existencias no publica automáticamente un SKU.

Los responsables de clientes, leads y ventas se eligen entre cuentas con una
asignación vigente que otorgue permisos comerciales y cubra la sucursal. Las
cuentas de cliente y los roles exclusivamente de bodega/inventario no son
asesores válidos. El directorio `/accounts/users/` se presenta como
**Trabajadores**, conserva el alcance RBAC y excluye perfiles solo cliente.

## Perímetros de seguridad y privacidad

El middleware de acceso Staff evalúa red, sesión y una señal mínima de
navegador antes de paneles y APIs privilegiadas. Los modos `off`, `monitor` y
`enforce` viven en `SecurityPolicy`; una excepción es temporal, contextual,
auditada y requiere otra cuenta de rango superior con 2FA y
`security.approve_staff_access`. No asigna roles ni reemplaza RBAC.

Las tecnologías opcionales siguen un gate previo al renderizado:

```text
petición → cookie firmada/versionada → categoría permitida
         → contexto mínimo → JavaScript/proveedor opcional
```

Sin consentimiento no se renderizan MapTiler/MapLibre ni se registra analítica
de catálogo. Sesión y CSRF siguen siendo tecnologías necesarias y conservan
sus controles independientes.

GA4 es una integración pública distinta del BI interno. El servidor exige
configuración empresarial válida, visitante anónimo y consentimiento
`analytics`; las superficies Staff, administración, CRM, facturación y portal
privado nunca amplían CSP ni cargan la etiqueta. Las URLs enviadas omiten query
strings y los eventos pertenecen a una allowlist sin campos libres.

## Verificación de perfiles

`CustomerIdentityVerification` conserva revisión humana, evidencia y
revocación. La insignia «Usuario verificado» se deriva únicamente cuando la
cuenta, el expediente, correo, teléfono y revisión siguen vigentes y
coincidentes. Validar el formato de una cédula o revisar identidad para una
solicitud de privacidad no equivale a comprobación oficial. La insignia nunca
otorga permisos: RBAC, sucursal y ownership siguen siendo obligatorios.

## Datos y archivos

PostgreSQL 16 es el motor operativo. Redis soporta caché, throttling y Celery.
Los documentos privados no están bajo el árbol público de media; las descargas
pasan por autorización y auditoría. S3-compatible y Cloudinary son adaptadores
opcionales con fallback controlado, no requisitos implícitos.

Los validadores inspeccionan contenido y contenedores antes de persistir. ZIP,
Office, CSV/XLSX y TAR de continuidad tienen límites configurables de miembros,
filas, columnas y expansión. F20 añade una cuarentena opt-in, huella de
integridad, estados de inspección y un adaptador ClamAV limitado a loopback. F21
verificó ese contrato contra un daemon oficial real en QA aislado, con archivo
benigno y patrón EICAR de prueba. Sin evidencia limpia el archivo no se libera. CDR sigue pendiente; si una política
lo exige sin proveedor homologado, la inspección falla cerrada.

## Comunicaciones externas

La notificación interna y su entrega externa son registros distintos. Una
entrega captura canal, proveedor, idempotencia, intentos y estado. El cliente
puede retirar su preferencia antes de que el worker invoque el adaptador. Los
callbacks cambian estado únicamente tras verificar HMAC y replay; una
aceptación local no equivale a entrega final. Correo y WhatsApp están
deshabilitados por defecto. F21 comprobó SMTP contra Mailpit local y mantiene
WhatsApp detrás del contrato Meta simulado, sin credenciales ni tráfico real.

## Base SRI separada

`InvoiceRecord` conserva el documento comercial interno. `SriElectronicDocument`
modela por separado clave de acceso, secuencial, huella del XML y estado
tributario. La capa técnica valida XSD 2.1.0 sin red e incluye firma local,
transporte SOAP restringido, estados, artefactos privados y RIDE solo desde
`AUTHORIZED`. Permanece en QA, con proveedores OFF y producción bloqueada.
Consulte [Configurar SRI](CONFIGURAR-SRI-VINOVA.md).

Detalle: [base de datos](BASE_DATOS.md), [API](API.md) y
[estado actual](ESTADO_ACTUAL.md).
