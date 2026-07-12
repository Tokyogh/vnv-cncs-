# Vinova Pro v0.20 — Producción y DevOps

## Objetivo

Preparar una instalación por empresa con una topología reproducible y operable. No introduce multi-tenancy, Kubernetes, login social ni una nueva capa frontend.

## Topología

- `nginx`: único servicio expuesto públicamente.
- `web`: Gunicorn/Django en red interna.
- `app_init`: job de una sola ejecución para dependencias, `check --deploy`, migraciones y `collectstatic`.
- `celery_worker`: colas `default` y `backups`.
- `celery_beat`: un único planificador.
- `redis`: broker, resultados, cache y heartbeat.
- `db`: PostgreSQL 16.
- La imagen de aplicación instala `postgresql-client-16`; esto evita ejecutar `pg_dump` 15 contra un servidor PostgreSQL 16.

Los volúmenes `private` no se montan en Nginx. Los documentos y backups privados continúan entregándose únicamente por vistas Django con permisos.

## Decisiones de despliegue

### Migraciones

Solo `app_init` ejecuta migraciones. Web, Worker y Beat esperan a que termine correctamente. No se ejecutan migraciones desde múltiples réplicas.

### Liveness y readiness

- `/health/live/`: confirma que Django responde; no consulta dependencias.
- `/health/ready/`: comprueba PostgreSQL, Redis, almacenamiento y, en producción, el heartbeat Celery. El probe interno usa `VINOVA_HEALTHCHECK_HOST` y `X-Forwarded-Proto: https`, por lo que no confunde una redirección SSL con readiness real.
- `/health/dependencies/`: diagnóstico detallado, solo para usuarios `is_staff`.

El heartbeat demuestra el flujo Beat → Redis → Worker → cache. No expone host, credenciales ni trazas al endpoint público.

### Celery y backups

La causa principal detectada en v0.19 fue que `config/__init__.py` no cargaba la aplicación Celery. La publicación desde el proceso web podía quedar enlazada a la app por defecto. v0.20 exporta `celery_app`, unifica `-A config` y añade pruebas de broker/result backend y tareas registradas.

Estados visibles:

- En cola (`pending`).
- En ejecución (`running`).
- Completado.
- Verificado.
- Fallido.

Cada registro conserva `celery_task_id`, `queued_at`, `execution_mode` y un error de cola saneado.

`VINOVA_BACKUP_SYNC_FALLBACK`:

- local: `True` por comodidad operativa;
- producción: `False` y forzado por Compose.

`VINOVA_AUTOMATED_BACKUPS_ENABLED` permanece `False`. Al activarlo, Beat evalúa `BackupPolicy`; no crea otro backup si ya existe uno en cola o ejecución.

### Seguridad del contenedor

- usuario `vinova` no root;
- `no-new-privileges`;
- capacidades Linux eliminadas para la aplicación;
- filesystem de aplicación de solo lectura en producción;
- `/tmp` en tmpfs;
- secretos solo por entorno;
- logs a stdout con redacción básica.

### Nginx y HTTPS

El contenedor Nginx elige una plantilla:

- `NGINX_TLS_ENABLED=False`: HTTP, pensado para pruebas o para un balanceador TLS controlado;
- `NGINX_TLS_ENABLED=True`: certificados montados, puerto 80 redirige a 443.

En HTTP, `NGINX_FORWARDED_PROTO` vale `http` por defecto. Solo debe fijarse en `https` cuando un balanceador controlado haya terminado TLS. Nginx no confía en el `X-Forwarded-Proto` enviado por el cliente. Por defecto también reemplaza cualquier `X-Forwarded-For` con la IP que observa. `NGINX_TRUSTED_PROXY_CIDR` permite confiar en una IP/CIDR literal del balanceador y recuperar la IP real; vacío significa que no se confía en ningún proxy anterior. Django solo confía en estos headers cuando `VINOVA_TRUST_PROXY_HEADERS=True` y el contenedor web no es accesible desde Internet.

## Gunicorn

Configuración en `config/gunicorn.conf.py`:

- workers por entorno;
- worker `gthread` y threads configurables;
- timeout y graceful timeout;
- `max_requests` con jitter;
- access/error logs a stdout.

Como punto de partida use 2–3 workers y mida memoria/latencia. No aplique ciegamente la fórmula por CPU en servidores pequeños.

## Observabilidad

- Django/Celery: JSON a stdout.
- Gunicorn: stdout/stderr.
- Nginx: formato JSON.
- Docker: rotación `10m × 5` por contenedor.
- Sentry: opcional, `send_default_pii=False`.

Nunca deben registrarse contraseñas, cookies, secretos TOTP, tokens, claves SRI ni contenidos de documentos privados.

## Compatibilidad

La única migración de v0.20 añade metadatos operativos a `continuity.BackupRecord`; no elimina ni transforma backups existentes. Los registros históricos reciben `execution_mode=async` por defecto y conservan estado, hashes y manifiestos.
