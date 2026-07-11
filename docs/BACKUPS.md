# Backups de Vinova Pro

## Backup completo recomendado

```bash
docker compose run --rm web python manage.py create_vinova_backup --type full
```

El resultado se registra en el sistema y se guarda en `private/backups/` con manifiesto y SHA-256.

## Verificación

```bash
docker compose run --rm web python manage.py verify_vinova_backup UUID_DEL_BACKUP
```

## Backup PostgreSQL manual

```bash
./scripts/backup_db.sh
```

En Windows:

```powershell
.\scripts\backup_all.ps1
```

## Recuperación

Lea primero `docs/EMERGENCY_RECOVERY.md`. Nunca pruebe una restauración por primera vez sobre producción.

```bash
docker compose run --rm web python manage.py prepare_vinova_restore UUID --destination /tmp/vinova_restore --confirm PREPARE_RESTORE
```

## Copia externa

Una copia local no es suficiente. La empresa debe copiar los backups verificados a R2, S3, GCS u otro almacenamiento externo con control de acceso, versionado y retención.
