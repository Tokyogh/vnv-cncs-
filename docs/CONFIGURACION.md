# Configuración de Vinova Pro 2.0.0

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
- `VINOVA_PUBLIC_FORM_MAX_SUBMISSIONS` y `VINOVA_PUBLIC_FORM_WINDOW_SECONDS`: límites de formularios públicos.

## HTTPS, proxy y servidor

- `SECURE_SSL_REDIRECT` y `SECURE_HSTS_SECONDS`.
- `VINOVA_TRUST_PROXY_HEADERS`: habilitar solo detrás de un proxy controlado.
- `NGINX_TLS_ENABLED`, `NGINX_SERVER_NAME`, certificados y proxy CIDR.
- `GUNICORN_WORKERS`, `GUNICORN_THREADS`, timeouts y `max_requests`.

## Correo, storage y observabilidad

- Variables `EMAIL_*` para SMTP.
- `PRIVATE_STORAGE_ROOT` o variables del backend externo seleccionado.
- `SENTRY_DSN`, entorno, release y sample rate.
- `LOG_LEVEL` y `DJANGO_LOG_LEVEL`.

## Automatización controlada

- `VINOVA_AUTOMATED_BACKUPS_ENABLED`: activar únicamente tras probar política, almacenamiento y restore.
- `VINOVA_QA_EXECUTION_ENABLED` y `VINOVA_QA_AUTOMATED_ENABLED`: desactivadas por defecto.
- `CELERY_BACKUP_QUEUE`, `CELERY_WEBHOOK_QUEUE` y `CELERY_QA_QUEUE`: colas dedicadas.

Consulte [Módulos](MODULOS.md) para feature flags y los archivos `.env.*.example` para la lista ejecutable vigente.
