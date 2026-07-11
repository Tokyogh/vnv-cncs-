# Seguridad

- Nunca subir `.env`, `.git`, `venv`, bases `.db`, backups reales ni archivos privados.
- Facturas y documentos privados deben ir en storage privado, no en `static/`.
- Usar permisos granulares y auditoría para acciones críticas.
- En producción usar `DEBUG=False`, HTTPS, cookies seguras y `ALLOWED_HOSTS` explícito.

## Auditoría avanzada v0.16

- Los eventos incluyen request ID, IP, user agent, método y ruta.
- Los secretos se redactan antes de persistir.
- Las descargas privadas se marcan como sensibles.
- Los eventos se encadenan con SHA-256.
- Las alertas se gestionan sin modificar el evento original.
- Verificar periódicamente con `python manage.py verify_audit_integrity`.
- No confiar en `X-Forwarded-For` salvo que el proxy sea controlado y `VINOVA_TRUST_PROXY_HEADERS=True`.
