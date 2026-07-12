# Checklist v0.20 — Producción y DevOps

## Antes del despliegue

- [ ] Backup completo creado, verificado y copiado fuera del servidor.
- [ ] `.env` conservado y comparado con `.env.production.example`.
- [ ] `SECRET_KEY` estable; no rotarla sin procedimiento para 2FA y sesiones.
- [ ] `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` corresponden al dominio HTTPS.
- [ ] PostgreSQL y Redis tienen credenciales distintas y robustas.
- [ ] SMTP probado.
- [ ] Certificados TLS instalados o balanceador TLS configurado.
- [ ] `VINOVA_BACKUP_SYNC_FALLBACK=False`.
- [ ] `VINOVA_API_DOCS_PUBLIC=False`.
- [ ] Directorio/volumen privado no está montado en Nginx.

## Despliegue

- [ ] `docker compose -f docker-compose.prod.yml build` finaliza.
- [ ] `app_init` termina con código 0.
- [ ] `web`, `celery_worker`, `celery_beat`, `redis`, `db` y `nginx` están healthy.
- [ ] `/health/live/` responde 200.
- [ ] `/health/ready/` responde 200 después del primer heartbeat.
- [ ] `python manage.py check_celery` confirma workers y tareas.
- [ ] `python manage.py check --deploy --settings=config.settings.production` no informa problemas.

## Prueba funcional

- [ ] Login y 2FA.
- [ ] Dashboard por rol.
- [ ] Catálogo público.
- [ ] Staticfiles y media pública.
- [ ] `/private/` responde 404 desde Nginx.
- [ ] Documento privado solo se descarga con autorización.
- [ ] Backup manual queda primero “En cola”, luego “En ejecución” y “Completado”.
- [ ] El backup tiene archivo, tamaño, SHA-256 y manifiesto.
- [ ] Swagger/OpenAPI no es público.
- [ ] Auditoría e integridad verificadas.

## Después

- [ ] Revisar logs sin secretos.
- [ ] Configurar alertas de disco, CPU, memoria, errores 5xx y readiness.
- [ ] Configurar copia externa de backups.
- [ ] Programar simulacro de restauración.
- [ ] Documentar versión, fecha, responsable y rollback.
