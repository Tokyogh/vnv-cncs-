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


## API e integraciones v0.21

- Los tokens API se muestran una sola vez y se almacenan como HMAC-SHA-256 con `VINOVA_API_TOKEN_PEPPER`.
- El pepper debe ser distinto de `SECRET_KEY`; su rotación exige renovar todos los clientes API.
- Cada operación requiere token activo, alcance, permiso del usuario de servicio y sucursal compatible.
- Puede limitarse cada cliente por vencimiento, CIDR y rate limit.
- Los endpoints de administración de credenciales solo aceptan sesión interna; un token no puede crear o rotar otros secretos.
- La idempotencia almacena hashes de claves y evita duplicados sin persistir la clave original.
- Los webhooks usan HMAC-SHA-256, timestamp, reintentos controlados y no siguen redirecciones.
- Por defecto se bloquean localhost, redes privadas, link-local, reservadas y destinos DNS no públicos.
- Los logs de integración guardan hashes y metadatos mínimos; no guardan tokens, cookies ni payloads completos.
- Los datasets BI de clientes y leads omiten datos de contacto y documentos personales.


## Centro de ayuda v0.22

El Centro de ayuda no concede permisos sobre módulos. `help.view` permite entrar a la biblioteca, pero cada artículo puede exigir además un permiso funcional y roles específicos. La búsqueda y el acceso directo aplican el mismo filtro; un artículo no autorizado responde 404 para no revelar su contenido. El progreso de checklists es privado por usuario y sus cambios se registran en auditoría.

## Estabilización v0.23

- `script-src` ya no requiere `'unsafe-inline'`; las interacciones revisadas viven en `static/js/vinova.js`.
- HTMX y `model-viewer` usan URLs con versiones explícitas.
- Se agregan `Cross-Origin-Resource-Policy: same-site` y `X-Permitted-Cross-Domain-Policies: none`.
- `style-src 'unsafe-inline'` se conserva temporalmente por estilos empresariales dinámicos; retirarlo requiere una migración visual controlada.
- `check_release_readiness` detecta scripts/eventos inline, rutas de plantilla inexistentes y exposición de `/private/` en Nginx.

## Seguridad del QA Bot

- No recibe ni ejecuta comandos arbitrarios.
- La API de ejecución acepta solo sesiones internas con CSRF, 2FA y permiso `quality.run`.
- Los clientes API y tokens de integración no pueden iniciar pruebas.
- El código se monta como solo lectura en el runner.
- La base y Redis de QA son temporales y distintos de producción.
- Los reportes se guardan en `private/qa_reports/` y se descargan mediante vistas autorizadas.
- Cada descarga queda auditada y se entrega como adjunto con caché desactivada y una CSP de sandbox.
- La salida se limita y sanea para reducir exposición de secretos.
- Nunca se debe montar `/var/run/docker.sock` dentro de la aplicación.
