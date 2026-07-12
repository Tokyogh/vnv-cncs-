# Backups de Vinova Pro

## Flujo web asíncrono

Desde `/dashboard/continuity/` el registro pasa por:

```text
En cola → En ejecución → Completado/Verificado
                         ↘ Fallido
```

Se almacena el ID Celery, hora de encolado, modo de ejecución y cualquier fallo de publicación saneado. El archivo se construye con nombre temporal y solo se publica con su nombre final después de cerrar correctamente el TAR.GZ.

## Aviso de v0.18/v0.19

El mensaje “Celery no estaba disponible; el backup se ejecutó de forma síncrona” significaba que la publicación al broker falló y la vista ejecutó el trabajo dentro del proceso web. Si el registro terminó completado con archivo, tamaño y SHA-256, el archivo probablemente se generó.

v0.20 corrige la carga de la aplicación Celery y los healthchecks. En producción el fallback está deshabilitado para evitar bloquear Gunicorn; en local sigue siendo configurable.

## Backup completo por comando

```bash
docker compose run --rm web python manage.py create_vinova_backup --type full
```

En producción:

```bash
docker compose -f docker-compose.prod.yml exec web python manage.py create_vinova_backup --type full
```

El comando es síncrono deliberadamente y registra `execution_mode=command`.

## Verificación

```bash
docker compose run --rm web python manage.py verify_vinova_backup UUID_DEL_BACKUP
```

## Diagnóstico de cola

```bash
docker compose ps
docker compose logs redis
docker compose logs celery_worker
docker compose logs celery_beat
docker compose exec web python manage.py check_celery
docker compose exec celery_worker celery -A config inspect registered
```

Confirme que `apps.continuity.tasks.run_backup_task` esté registrada y que el Worker consuma la cola `backups`.

## Recuperación

Lea `docs/EMERGENCY_RECOVERY.md`. No restaure por primera vez sobre producción.

```bash
docker compose run --rm web python manage.py prepare_vinova_restore UUID --destination /tmp/vinova_restore --confirm PREPARE_RESTORE
```

## Copia externa

Una copia local no es suficiente. Use R2/S3/GCS u otro almacenamiento externo con cifrado, versionado, MFA para borrado, retención y pruebas de restore. No incluya `private/backups` dentro de sí mismo.
