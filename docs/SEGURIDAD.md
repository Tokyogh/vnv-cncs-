# Seguridad

- Nunca subir `.env`, `.git`, `venv`, bases `.db`, backups reales ni archivos privados.
- Facturas y documentos privados deben ir en storage privado, no en `static/`.
- Usar permisos granulares y auditoría para acciones críticas.
- En producción usar `DEBUG=False`, HTTPS, cookies seguras y `ALLOWED_HOSTS` explícito.
