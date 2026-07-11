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

## Seguridad avanzada v0.19

- TOTP compatible con aplicaciones autenticadoras.
- Secreto TOTP cifrado; códigos de recuperación almacenados como hashes y de un solo uso.
- Políticas configurables de longitud, complejidad, historial y vencimiento de contraseña.
- Registro y revocación de sesiones, cierre por inactividad y máximo simultáneo.
- Rate limiting mediante Redis por IP y combinación IP/usuario.
- CSP, `X-Frame-Options`, `Permissions-Policy`, `Referrer-Policy` y `nosniff`.
- En producción se exigen HTTPS, cookies Secure y HSTS desde `config.settings.production`.
- Los documentos privados se filtran por alcance de sucursal; los roles globales deben ser explícitos.
- La obligatoriedad de 2FA queda desactivada al instalar y debe habilitarse después del enrolamiento administrativo.
- La clave de cifrado TOTP depende de `SECRET_KEY`; no rotarla sin procedimiento.
