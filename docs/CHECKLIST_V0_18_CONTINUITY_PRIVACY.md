# Checklist v0.18

## Instalación

- [ ] `docker compose down` ejecutado.
- [ ] Archivos copiados sin reemplazar `.env`, `media/` o `private/`.
- [ ] Imagen reconstruida con `postgresql-client`.
- [ ] Migraciones aplicadas.
- [ ] `seed_roles` ejecutado.
- [ ] `seed_privacy_policies` ejecutado.

## Continuidad

- [ ] `/dashboard/continuity/` abre con usuario autorizado.
- [ ] Backup de tipo `files` completa.
- [ ] Backup de tipo `database` completa usando PostgreSQL.
- [ ] Backup completo incluye manifiesto.
- [ ] La verificación SHA-256 es válida.
- [ ] El archivo se descarga solo con permisos.
- [ ] Se creó un simulacro de restauración.
- [ ] Existe una copia fuera del servidor.

## Protección de datos

- [ ] `/privacy/request/` crea una solicitud con identidad pendiente.
- [ ] El consentimiento de un lead público se registra.
- [ ] El responsable relaciona la solicitud con un cliente.
- [ ] La identidad se marca como verificada.
- [ ] La exportación genera JSON privado con SHA-256.
- [ ] La descarga exige permiso.
- [ ] Una solicitud aprobada puede anonimizar el perfil.
- [ ] Una retención legal bloquea la anonimización.
- [ ] Facturas y documentos no se borran automáticamente.
- [ ] Las acciones aparecen en auditoría.

## Validación

- [ ] `python manage.py check`.
- [ ] `python manage.py makemigrations --check --dry-run`.
- [ ] `pytest -q`.
- [ ] `python manage.py verify_audit_integrity`.
