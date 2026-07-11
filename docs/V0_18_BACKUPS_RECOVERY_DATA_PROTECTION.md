# Vinova Pro v0.18 — Backups, recuperación y protección de datos

## Objetivo

Reducir el riesgo de pérdida de información y crear un flujo trazable para solicitudes de datos personales, sin introducir restauraciones destructivas ni borrados automáticos inseguros.

## Componentes

### `apps/continuity/`

- `BackupPolicy`: frecuencia, retención, componentes y copia externa requerida.
- `BackupRecord`: archivo, estado, manifiesto, tamaño, SHA-256 y responsables.
- `RestoreDrill`: simulacro de restauración, checklist, resultado y evidencia.
- Tareas Celery y comandos de administración.

### `apps/privacy/`

- `ConsentRecord`: finalidad, versión, origen y evidencia.
- `DataSubjectRequest`: solicitud, identidad, responsable, plazo y resolución.
- `DataExportJob`: archivo privado, hash, vencimiento y auditoría.
- `RetentionPolicy`: categoría, días, acción y revisión legal.
- `AnonymizationRecord`: evidencia irreversible del proceso.

## Decisiones de seguridad

1. Los backups se guardan en `private/backups/`.
2. El archivo incluye manifiesto y se verifica con SHA-256.
3. `private/backups/` se excluye al respaldar `private/` para impedir recursión.
4. La interfaz no ejecuta una restauración destructiva.
5. La extracción exige `--confirm PREPARE_RESTORE` y un directorio vacío.
6. Las exportaciones de datos se guardan en `private/privacy/exports/` y vencen.
7. La identidad debe verificarse antes de exportar.
8. La anonimización exige solicitud aprobada y ausencia de retención legal.
9. Facturas, ventas y documentos no se eliminan automáticamente.
10. Todas las acciones sensibles generan auditoría.

## Límites actuales

- La copia externa R2/S3/GCS queda configurada como obligación operativa, pero no se integra automáticamente en esta versión.
- No existe restauración automática de producción desde el navegador.
- Los plazos legales son configurables y deben validarse para cada empresa.
- La eliminación física de documentos requiere revisión legal y documental.
