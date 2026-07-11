# Vinova Pro v0.18 — Continuidad, recuperación y protección de datos

Vinova Pro es una plataforma empresarial modular para gestión automotriz. Esta entrega conserva todos los módulos anteriores e incorpora backups verificables, simulacros de restauración seguros, consentimientos, solicitudes de titulares, exportación privada, políticas de retención y anonimización controlada.

## Versión actual

`v0.18_backups_recovery_data_protection`

Base utilizada: `v0.17_crm_leads_analytics_comercial`.

## Continuidad y recuperación

- Backups completos, solo base de datos o solo archivos.
- PostgreSQL mediante `pg_dump` en formato custom.
- SQLite para pruebas y desarrollo aislado.
- Inclusión de `media/` y `private/`, evitando recursión sobre `private/backups/`.
- Archivo `.tar.gz` privado con `manifest.json`.
- Hash SHA-256, tamaño, responsable, fechas y estado.
- Verificación posterior del archivo y manifiesto.
- Historial visual y API de solo lectura.
- Simulacros de restauración con checklist y evidencia hash.
- Comandos de administración para crear, verificar y preparar restauraciones.
- La interfaz web nunca sobrescribe producción automáticamente.

## Protección de datos

- Registro de consentimientos generados desde leads públicos.
- Formulario público `/privacy/request/` para solicitudes del titular.
- Estados de verificación de identidad, proceso, aprobación y cierre.
- Exportación JSON privada del perfil, leads, ventas, facturas, documentos, consentimientos, notas e intereses.
- Exportaciones con SHA-256, vencimiento y descarga protegida.
- Políticas configurables de retención.
- Anonimización irreversible del perfil y relaciones no legales, solo con solicitud aprobada.
- Conservación explícita de transacciones y documentos sujetos a revisión o retención.
- Auditoría de acciones sensibles.

## Permisos nuevos

- `continuity.view`
- `continuity.manage`
- `continuity.restore`
- `privacy.view`
- `privacy.manage`
- `privacy.export`
- `privacy.anonymize`

Solo superadministración y administración general reciben todos los permisos automáticamente. Auditoría obtiene lectura de continuidad y privacidad. La anonimización queda reservada a los rangos más altos.

## Rutas principales

### Continuidad

- `/dashboard/continuity/`
- `/dashboard/continuity/backups/`
- `/dashboard/continuity/policy/`

### Protección de datos

- `/privacy/request/`
- `/dashboard/privacy/`
- `/dashboard/privacy/requests/`
- `/dashboard/privacy/consents/`
- `/dashboard/privacy/retention/`

### API

- `/api/backups/`
- `/api/backup-policies/`
- `/api/restore-drills/`
- `/api/privacy-consents/`
- `/api/data-subject-requests/`
- `/api/data-exports/`
- `/api/retention-policies/`

## Aplicación local con Docker

Copia y reemplaza los archivos dentro del proyecto principal, conservando `.env`, `media/`, `private/` y los datos locales.

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_privacy_policies
docker compose up
```

No uses `docker compose down -v`, porque elimina la base y los volúmenes.

## Backups por comando

```bash
docker compose run --rm web python manage.py create_vinova_backup --type full
docker compose run --rm web python manage.py create_vinova_backup --type database
docker compose run --rm web python manage.py create_vinova_backup --type files
```

Verificación:

```bash
docker compose run --rm web python manage.py verify_vinova_backup UUID_DEL_BACKUP
```

Preparación en directorio aislado:

```bash
docker compose run --rm web python manage.py prepare_vinova_restore UUID_DEL_BACKUP --destination /tmp/vinova_restore --confirm PREPARE_RESTORE
```

Ese comando solo extrae y verifica. No reemplaza producción ni ejecuta `pg_restore` automáticamente.

En Windows también está disponible:

```powershell
.\scripts\backup_all.ps1
.\scripts\verify_backup.ps1 -BackupId "UUID_DEL_BACKUP"
```

## Verificación técnica

```bash
docker compose run --rm web python manage.py check
docker compose run --rm web python manage.py makemigrations --check --dry-run
docker compose run --rm web pytest -q
docker compose run --rm web python manage.py verify_audit_integrity
```

## Alcance legal

El módulo proporciona controles técnicos y operativos. Las políticas y plazos deben ser revisados por la empresa con asesoría legal y tributaria aplicable. Vinova Pro no elimina automáticamente facturas, contratos, XML, comprobantes ni otros documentos que puedan estar sujetos a conservación.

## Validación realizada

- Django check correcto.
- Migraciones consistentes.
- Suite completa: `94 passed`.
- Creación y verificación SHA-256 de backups probada.
- Formulario público, consentimiento, exportación privada y anonimización probados.
- Queda pendiente la prueba visual y operativa en Docker Desktop/Windows y la prueba real de `pg_dump` contra tu PostgreSQL local.

## Commit sugerido

```bash
git add .
git commit -m "feat(continuity): agregar backups recuperacion y proteccion de datos v0.18"
```
