# Vinova Pro v0.19 — Seguridad avanzada y hardening

## Objetivo

Reforzar la autenticación, las sesiones, las contraseñas, la API, los documentos privados y la configuración de producción sin cambiar la arquitectura de una empresa por instalación.

## Funcionalidades

### Autenticación en dos pasos

- TOTP de seis dígitos compatible con aplicaciones autenticadoras.
- Secreto cifrado en base de datos.
- Ocho códigos de recuperación de un solo uso, almacenados únicamente como hashes.
- Activación y desactivación confirmadas con contraseña y código.
- Restablecimiento administrativo auditado y cierre de sesiones del usuario afectado.
- Políticas opcionales para exigir 2FA a superusuarios y roles administrativos.

La obligatoriedad queda desactivada inicialmente para evitar bloquear instalaciones existentes. Debe activarse desde `/dashboard/security/policy/` después de que los administradores configuren 2FA.

### Contraseñas

- Longitud y composición configurables.
- Historial para impedir reutilización.
- Vencimiento configurable.
- Cambio obligatorio después de un restablecimiento administrativo.
- Reinicio de contadores de bloqueo tras un cambio válido.

### Sesiones

- Registro de sesiones activas por usuario.
- IP transformada mediante SHA-256; no se muestra ni persiste en texto claro en el módulo.
- Identificación de navegador/dispositivo mediante user agent.
- Cierre por inactividad.
- Límite configurable de sesiones simultáneas.
- Revocación individual por el titular.
- Eliminación de la sesión real de Django al revocar.

### Rate limiting y bloqueo

- Límite por IP y por combinación IP/usuario mediante cache Redis.
- Bloqueo temporal existente por cuenta después de intentos fallidos.
- Eventos de rate limiting registrados en auditoría.
- `X-Forwarded-For` solo se considera cuando `VINOVA_TRUST_PROXY_HEADERS=True` y existe un proxy controlado.

### Hardening HTTP

- Content Security Policy base.
- `X-Frame-Options: DENY`.
- `Referrer-Policy` restrictiva.
- `Permissions-Policy` para desactivar cámara, micrófono, geolocalización y pagos.
- `X-Content-Type-Options: nosniff`.
- Cookies HttpOnly y SameSite.
- HTTPS, cookies Secure y HSTS en configuración de producción.

### Documentos y API

- Consultas de documentos privados limitadas por sucursal, salvo roles globales autorizados.
- Descargas privadas con `Cache-Control: private, no-store` y auditoría.
- Endpoints de seguridad de solo lectura.
- Throttling global para API anónima y autenticada.
- Documentación OpenAPI revisada.

## Rutas

- `/dashboard/security/`
- `/dashboard/security/policy/`
- `/security/2fa/setup/`
- `/security/2fa/challenge/`
- `/security/2fa/disable/`
- `/security/password/change/`
- `/security/sessions/`

API:

- `/api/security-policies/`
- `/api/security-sessions/`

## Permisos

- `security.view`: consultar el centro de seguridad y endpoints de lectura.
- `security.manage`: editar políticas y restablecer 2FA de usuarios.

## Variables y secretos

`SECRET_KEY` debe ser extensa, aleatoria y estable. La clave de cifrado de 2FA se deriva de ella en esta versión. Cambiar `SECRET_KEY` sin un procedimiento de rotación invalida los secretos 2FA existentes y también afecta sesiones y firmas de Django.

Nunca incluir `.env`, secretos TOTP, códigos de recuperación, contraseñas, cookies ni bases reales dentro del ZIP o Git.

## Comandos de revisión

```bash
python manage.py check
python manage.py check --deploy --settings=config.settings.production
python manage.py security_review
python manage.py verify_audit_integrity
pytest -q
```

## Limitaciones deliberadas

- 2FA no se activa obligatoriamente por migración para no bloquear cuentas existentes.
- La CSP conserva `unsafe-inline` porque las plantillas actuales todavía usan estilos y scripts embebidos. Debe eliminarse en una fase posterior de frontend/UX mediante nonces o archivos estáticos.
- Un hash de IP sirve para correlación operativa, no para identificar jurídicamente a una persona.
