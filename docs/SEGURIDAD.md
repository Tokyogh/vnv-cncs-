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

## CRM y privacidad v0.17

- El formulario público exige consentimiento de tratamiento de datos.
- La IP y la clave de sesión se transforman con SHA-256 y la clave del sistema; no se persisten en texto claro.
- El dataset BI no incluye correo, teléfono, WhatsApp, mensajes ni notas internas.
- Los datos de contacto solo se exportan con `leads.export`.
- El alcance interno se limita por permisos, sucursal y asesor.
- Los cambios de estado, asignaciones, conversiones, cotizaciones y test drives se auditan.
- No usar los hashes como autenticación ni como sustituto de controles de acceso.
