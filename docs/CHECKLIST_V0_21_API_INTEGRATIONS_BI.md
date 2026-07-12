# Checklist v0.21 — API avanzada, integraciones y BI

## Antes de actualizar

- [ ] Guardar una copia externa reciente.
- [ ] Conservar `.env`, `media/`, `private/` y volúmenes.
- [ ] Ejecutar `docker compose down` sin `-v`.
- [ ] Revisar que `VINOVA_API_TOKEN_PEPPER` tenga un valor aleatorio estable.
- [ ] Confirmar que `VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS=False` en producción.

## Aplicación

```bash
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose up -d --remove-orphans
docker compose ps
```

- [ ] Web healthy.
- [ ] Redis healthy.
- [ ] Worker healthy.
- [ ] Beat healthy.
- [ ] Worker consume `default,backups,webhooks`.

## Celery

```bash
docker compose exec celery_worker celery -A config inspect ping
docker compose exec celery_worker celery -A config inspect registered
docker compose exec web python manage.py check_celery
```

- [ ] `system_heartbeat` registrada.
- [ ] `run_backup_task` registrada aunque Celery muestre `[rate_limit=2/h]`.
- [ ] `schedule_policy_backups` registrada.
- [ ] `deliver_webhook_task` registrada.

## API

- [ ] `/api/v1/meta/` responde con autenticación.
- [ ] `/api/v1/docs/` respeta la política de producción.
- [ ] Crear usuario de servicio con mínimo privilegio.
- [ ] Crear cliente API y guardar token una sola vez.
- [ ] Comprobar token inválido, vencido y revocado.
- [ ] Comprobar límites por IP y sucursal.
- [ ] Comprobar que lectura y escritura exigen permisos diferentes.

## Idempotencia

- [ ] Crear lead externo con `Idempotency-Key`.
- [ ] Repetir mismo cuerpo y obtener respuesta original.
- [ ] Repetir misma clave con cuerpo diferente y obtener conflicto.

## Webhooks

- [ ] Crear endpoint HTTPS público de prueba.
- [ ] Guardar secreto una sola vez.
- [ ] Probar `integration.test`.
- [ ] Verificar HMAC y timestamp en el receptor.
- [ ] Revisar entrega, código y reintentos.
- [ ] Confirmar que una URL privada/localhost es rechazada.

## BI

- [ ] Consultar catálogo `/api/v1/bi/`.
- [ ] Consultar los seis datasets.
- [ ] Validar JSON y CSV.
- [ ] Validar `updated_since`, `limit` y `offset`.
- [ ] Confirmar que clientes/leads no exponen contacto ni documentos.
- [ ] Confirmar aislamiento por sucursal.

## Final

- [ ] Revisar `/dashboard/integrations/`.
- [ ] Revisar logs de integración y auditoría.
- [ ] Ejecutar una nueva copia de seguridad.
- [ ] Probar actualización de Power BI solo con una credencial de lectura.
- [ ] No avanzar a v0.22 hasta aprobar la revisión operativa.
