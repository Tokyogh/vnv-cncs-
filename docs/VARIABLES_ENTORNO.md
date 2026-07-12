# Variables de entorno v0.23

Use `.env.example` para desarrollo y `.env.production.example` para servidor. Nunca suba `.env` real.

## Núcleo

- `SECRET_KEY`: estable y secreta; su rotación afecta 2FA, sesiones y firmas.
- `DEBUG`: siempre `False` en producción.
- `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`.
- `VINOVA_HEALTHCHECK_HOST`: dominio incluido en `ALLOWED_HOSTS` usado por el probe interno.
- `DATABASE_URL`, `DB_CONN_MAX_AGE`.
- `REDIS_URL`, `REDIS_CONNECT_TIMEOUT`, `REDIS_SOCKET_TIMEOUT`.
- `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`.

## API e integraciones

- `VINOVA_API_TOKEN_PEPPER`: secreto HMAC independiente y estable. Cambiarlo invalida todos los tokens API.
- `VINOVA_API_CLIENT_DEFAULT_RATE`: límite predeterminado, por ejemplo `600/hour`.
- `VINOVA_IDEMPOTENCY_TTL_HOURS`: tiempo de conservación de respuestas idempotentes.
- `VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS`: mantener `False` en producción para bloquear SSRF hacia redes internas.
- `CELERY_WEBHOOK_QUEUE`: cola para entregas webhook; predeterminado `webhooks`.

Los secretos de clientes API y webhooks se generan desde la aplicación y no deben escribirse en `.env` ni en el repositorio.

## Celery y backups

- `CELERY_WORKER_CONCURRENCY`.
- `CELERY_BACKUP_QUEUE`.
- `CELERY_WEBHOOK_QUEUE`.
- `VINOVA_REQUIRE_CELERY_READY`.
- `VINOVA_BACKUP_SYNC_FALLBACK`: `False` en producción.
- `VINOVA_AUTOMATED_BACKUPS_ENABLED`: `False` hasta validar política y capacidad.
- `VINOVA_BACKUP_SOFT_TIME_LIMIT`, `VINOVA_BACKUP_HARD_TIME_LIMIT`.
- `VINOVA_BACKUP_PUBLISH_MAX_RETRIES`.

El Worker predeterminado debe consumir `default,backups,webhooks`.

## Seguridad web

- `SECURE_SSL_REDIRECT`.
- `SECURE_HSTS_SECONDS`.
- `VINOVA_TRUST_PROXY_HEADERS`: solo si Nginx/LB controlado es el único acceso al web.
- `VINOVA_API_DOCS_PUBLIC`: `False` en producción.
- `VINOVA_MAX_UPLOAD_MB` y `NGINX_CLIENT_MAX_BODY_SIZE` deben ser coherentes.

## Gunicorn/Nginx

- `GUNICORN_WORKERS`, `GUNICORN_THREADS`, timeouts y `max_requests`.
- `NGINX_TLS_ENABLED`, `NGINX_SERVER_NAME` y rutas de certificados.
- `NGINX_FORWARDED_PROTO`: `http` directo; `https` solo detrás de un terminador TLS controlado.
- `NGINX_TRUSTED_PROXY_CIDR`: IP/CIDR literal del proxy anterior; vacío por defecto.

## Correo, storage y observabilidad

- variables `EMAIL_*`.
- `PRIVATE_STORAGE_ROOT`.
- variables S3/R2/GCS cuando se habilite el backend.
- `SENTRY_DSN`, entorno, release y sample rate.
- `LOG_LEVEL`, `DJANGO_LOG_LEVEL`.

## SRI

La configuración SRI sigue siendo preparatoria. No guarde claves reales de certificados en el repositorio ni declare integración oficial sin pruebas tributarias y ambientes reales.

## Automatización QA v0.23.1

| Variable | Uso | Valor recomendado |
|---|---|---|
| `CELERY_QA_QUEUE` | Cola exclusiva del QA Bot | `qa` |
| `VINOVA_QA_EXECUTION_ENABLED` | Permite publicar ejecuciones desde panel/API | `False` por defecto |
| `VINOVA_QA_AUTOMATED_ENABLED` | Habilita comprobación rápida programada | `False` por defecto |
| `VINOVA_QA_AUTOMATED_MIN_INTERVAL_HOURS` | Intervalo mínimo entre ejecuciones programadas | `24` |
| `VINOVA_QA_MAX_CONCURRENT_RUNS` | Límite global de ejecuciones activas | `1` |
| `VINOVA_QA_STALE_AFTER_MINUTES` | Cierra ejecuciones abandonadas | `150` |
| `VINOVA_QA_RETENTION_DAYS` | Conserva archivos y salida detallada | `90` |
| `VINOVA_QA_ENVIRONMENT` | Nombre mostrado en reportes | `local` o identificador controlado |
| `VINOVA_QA_REPORT_ROOT` | Almacenamiento privado de evidencia | `private/qa_reports` |
| `VINOVA_QA_DATABASE_ADMIN_URL` | PostgreSQL administrativo exclusivo para crear bases efímeras | Solo en runner QA |
| `VINOVA_QA_ALLOWED_DB_HOSTS` | Allowlist del servidor PostgreSQL QA | `qa_db` |
| `VINOVA_QA_REDIS_URL` | Redis temporal del runner | Solo en Compose QA |

No apunte `VINOVA_QA_DATABASE_ADMIN_URL` a la base empresarial ni copie sus credenciales a reportes.
