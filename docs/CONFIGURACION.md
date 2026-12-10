# Configuración de Vinova Pro 2.0.0

> **Propósito.** Documenta variables, políticas administradas y proveedores
> opcionales para desarrollo y Operaciones. Cubre los contratos `.example`; no
> contiene secretos ni confirma disponibilidad externa. **Estado:** vigente.

Parta de `.env.example` para desarrollo, `.env.staging.example` para staging y `.env.production.example` para producción. Los archivos `.env` reales nunca deben versionarse.

## Núcleo

- `SECRET_KEY`: secreto estable y único.
- `DEBUG`: siempre `False` en producción.
- `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`: dominios explícitos.
- `DATABASE_URL`: PostgreSQL de la instalación.
- `REDIS_URL`, `CELERY_BROKER_URL` y `CELERY_RESULT_BACKEND`: Redis y Celery.
- `VINOVA_HEALTHCHECK_HOST`: host admitido para probes internos.

## Seguridad e integraciones

- `VINOVA_API_TOKEN_PEPPER`: secreto HMAC independiente; rotarlo invalida tokens API.
- `VINOVA_API_CLIENT_DEFAULT_RATE`: límite predeterminado de clientes API.
- `VINOVA_IDEMPOTENCY_TTL_HOURS`: retención de respuestas idempotentes.
- `VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS`: mantener `False` en producción.
- `VINOVA_API_DOCS_PUBLIC`: mantener `False` en producción.
- `VINOVA_MAX_UPLOAD_MB`: debe concordar con `NGINX_CLIENT_MAX_BODY_SIZE`.
- `VINOVA_ZIP_MAX_ENTRIES`, `VINOVA_ZIP_MAX_UNCOMPRESSED_MB` y
  `VINOVA_ZIP_MAX_COMPRESSION_RATIO`: límites previos a extracción para ZIP/Office.
- `VINOVA_IMPORT_MAX_ROWS` y `VINOVA_IMPORT_MAX_COLUMNS`: límites de trabajo para CSV/XLSX.
- `VINOVA_ARCHIVE_MAX_MEMBERS` y `VINOVA_ARCHIVE_MAX_UNCOMPRESSED_MB`: límites para
  backups y paquetes de transferencia; dimensionarlos con la capacidad real.
- `VINOVA_PUBLIC_FORM_MAX_SUBMISSIONS` y `VINOVA_PUBLIC_FORM_WINDOW_SECONDS`: límites de formularios públicos.
- `VINOVA_PUBLIC_PARTS_CATALOG_ENABLED`: habilita o bloquea navegación y URL del catálogo público de repuestos.
- `VINOVA_COOKIE_CONSENT_NAME` y `VINOVA_COOKIE_CONSENT_AGE`: nombre y vigencia de la preferencia firmada; producción exige prefijo `__Host-`.
- `VINOVA_COOKIE_NOTICE_VERSION`: versión del aviso; debe cambiar cuando se
  incorporan finalidades o proveedores para volver a solicitar la elección.
- `VINOVA_MODULE_SRI_ENABLED`: base SRI global, cerrada por defecto; no habilita
  producción ni proveedores.
- `VINOVA_SRI_SCHEMA_VERSION`: versión declarada para el borrador local; no
  sustituye validación contra el paquete oficial.
- `VINOVA_SRI_XSD_PATH`: ruta local privada al XSD oficial y sus dependencias;
  el validador no descarga esquemas ni resuelve entidades o red.
- `VINOVA_SRI_SIGNING_PROVIDER` y `VINOVA_SRI_TRANSPORT_PROVIDER`: `disabled`
  por defecto. `p12_local` y `sri_soap` son adaptadores de QA; no habilitan
  producción ni sustituyen la homologación oficial.
- `VINOVA_SRI_SIGNATURE_ALGORITHM`: `sha1` por defecto, `sha256` seleccionable.
- `VINOVA_SRI_CERTIFICATE_PASSWORD`: se lee del entorno y nunca se persiste.
- `VINOVA_SRI_TRANSPORT_TIMEOUT`: timeout SOAP en segundos.
- `VINOVA_SRI_TRANSPORT_ALLOW_LOCAL_SIMULATOR`: solo QA loopback autorizado.
- `VINOVA_SRI_RECEPTION_URL` y `VINOVA_SRI_AUTHORIZATION_URL`: overrides solo
  para simulador QA; el transporte real se limita a hosts oficiales del SRI.
- `VINOVA_NOTIFICATION_EMAIL_PROVIDER` y
  `VINOVA_NOTIFICATION_WHATSAPP_PROVIDER`: `disabled` por defecto; `memory` es
  solo QA y exige `VINOVA_NOTIFICATION_ALLOW_SIMULATED_PROVIDER=True`.
- `VINOVA_NOTIFICATION_MAX_ATTEMPTS`: límite de reintentos externos.
- `VINOVA_NOTIFICATION_WEBHOOK_SECRET`: secreto independiente para callbacks;
  no reutilice `SECRET_KEY`.
- `VINOVA_WHATSAPP_API_VERSION`, `VINOVA_WHATSAPP_PHONE_NUMBER_ID` y
  `VINOVA_WHATSAPP_ACCESS_TOKEN`: contrato Meta; sin los tres valores el
  proveedor falla cerrado. El token se gestiona fuera de Git.
- `VINOVA_WHATSAPP_APP_SECRET` y `VINOVA_WHATSAPP_VERIFY_TOKEN`: verifican la
  firma y el challenge del webhook; deben ser secretos independientes.
- `VINOVA_WHATSAPP_API_BASE`: solo admite Graph API oficial; un simulador en
  loopback exige `VINOVA_WHATSAPP_ALLOW_LOCAL_SIMULATOR=True` y se limita a QA.
- `VINOVA_CLAMAV_HOST`, `VINOVA_CLAMAV_PORT` y `VINOVA_CLAMAV_TIMEOUT`:
  adaptador opcional de cuarentena; el host se restringe a loopback.

## HTTPS, proxy y servidor

- `SECURE_SSL_REDIRECT` y `SECURE_HSTS_SECONDS`.
- `VINOVA_TRUST_PROXY_HEADERS`: habilitar solo detrás de un proxy controlado.
- `NGINX_TLS_ENABLED`, `NGINX_SERVER_NAME`, certificados y proxy CIDR.
- `GUNICORN_WORKERS`, `GUNICORN_THREADS`, timeouts y `max_requests`.

## Correo, storage y observabilidad

- `VINOVA_EMAIL_TRANSPORT=mailpit|brevo`; Brevo obtiene la clave exclusivamente
  de `BREVO_SMTP_KEY` y exige `VINOVA_PUBLIC_BASE_URL` HTTPS pública. Los
  parámetros host/puerto/TLS/remitente están fijados por el perfil.
- `EMAIL_*` permanece disponible para Mailpit y entornos de prueba controlados.
- `STORAGE_BACKEND=local|cloudinary` controla avatares. Cloudinary requiere
  `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY` y `CLOUDINARY_API_SECRET`.
- `PRIVATE_STORAGE_BACKEND=local|s3` controla documentos sensibles. S3-compatible
  requiere endpoint, access key, secret, bucket y región; genera URL firmada con
  expiración y cifra objetos con AES-256 del proveedor.
- `PRIVATE_STORAGE_ROOT` sigue siendo el fallback local. Seleccionar un backend
  externo incompleto hace fallar el readiness y la verificación estricta.
- `SENTRY_DSN`, entorno, release y sample rate.
- `LOG_LEVEL` y `DJANGO_LOG_LEVEL`.

## Automatización controlada

- `VINOVA_AUTOMATED_BACKUPS_ENABLED`: activar únicamente tras probar política, almacenamiento y restore.
- `VINOVA_QA_EXECUTION_ENABLED` y `VINOVA_QA_AUTOMATED_ENABLED`: desactivadas por defecto.
- `CELERY_BACKUP_QUEUE`, `CELERY_WEBHOOK_QUEUE` y `CELERY_QA_QUEUE`: colas dedicadas.

## Políticas administradas en la aplicación

`SecurityPolicy` mantiene la política de contraseñas/sesiones y el acceso Staff
`off|monitor|enforce`, incluidas CIDR confiables y ventanas de solicitud y
aprobación. No se configura por una variable de entorno para evitar cambios
opacos sin validación ni auditoría. `enforce` requiere red confiable y otro
aprobador global activo con 2FA; el valor inicial es `off`.

Las categorías de cookies opcionales son `preferences`, `analytics` y
`external_media`. El servidor bloquea su uso antes del renderizado cuando la
cookie firmada no concede la categoría; una bandera frontend no sustituye este
control.

GA4 se administra en **Centro empresarial → Analítica pública**. Permanece OFF
por defecto, acepta sólo un identificador `G-` con diez caracteres
alfanuméricos y una lista cerrada de eventos. No se admiten scripts libres. La
etiqueta sólo aparece en páginas públicas para visitantes anónimos que hayan
aceptado `analytics`; no aparece en Staff, Django Admin, CRM, facturación ni el
portal privado. Antes de activarlo en una instalación real deben completarse la
revisión jurídica, el contrato/proveedor, las transferencias internacionales y
la configuración de retención de la propiedad GA4.

Referencias del contrato implementado: [formato oficial del identificador
GA4](https://support.google.com/analytics/answer/12270356) y [orígenes CSP para
Google Analytics sin Ads](https://developers.google.com/tag-platform/security/guides/csp#google_analytics).

## Imágenes vehiculares y Open Graph

Las fotografías nuevas se validan por contenido y dimensiones, no sólo por la
extensión. El original se guarda mediante `PRIVATE_STORAGE_BACKEND`; nunca se
usa como `src`, `srcset` ni `og:image`. Para vehículos efectivamente publicados
se generan como máximo tres anchos (`480`, `960` y `1440`) en WebP y, cuando el
codec de Pillow está disponible, AVIF. Los derivados no conservan EXIF y se
retiran si el recurso deja de tener una referencia pública. Modelos 3D,
manuales y videos conservan su flujo existente.

Open Graph y la URL canónica se generan sólo en la base pública. La ficha usa
el primer derivado público del vehículo; el resto de páginas usa la identidad
empresarial disponible. La URL se construye sin query string para no incluir
búsquedas, campañas ni datos introducidos por el visitante.

Consulte [Módulos](MODULOS.md) para feature flags y los archivos `.env.*.example` para la lista ejecutable vigente.
