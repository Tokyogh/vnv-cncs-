# Checklist v0.19 — Seguridad avanzada y hardening

## Instalación

- [ ] Ejecutar `docker compose down`.
- [ ] Copiar y reemplazar los archivos de la versión.
- [ ] Conservar `.env`, `media/`, `private/` y volúmenes.
- [ ] Ejecutar `docker compose build`.
- [ ] Ejecutar `python manage.py migrate`.
- [ ] Ejecutar `python manage.py seed_roles`.
- [ ] Levantar con `docker compose up`.

## Validación funcional

- [ ] Abrir `/dashboard/security/` con un usuario autorizado.
- [ ] Abrir `/dashboard/security/policy/` con `security.manage`.
- [ ] Activar 2FA en una cuenta de prueba.
- [ ] Guardar los códigos de recuperación fuera del sistema.
- [ ] Cerrar sesión e ingresar usando TOTP.
- [ ] Probar un código de recuperación y confirmar que no funcione dos veces.
- [ ] Cambiar contraseña y comprobar el bloqueo de reutilización.
- [ ] Abrir `/security/sessions/` y revocar otra sesión.
- [ ] Confirmar que un usuario de sucursal no vea documentos privados de otra sucursal.
- [ ] Ejecutar `python manage.py security_review`.
- [ ] Ejecutar `python manage.py verify_audit_integrity`.

## Producción

- [ ] `DEBUG=False`.
- [ ] `SECRET_KEY` aleatoria, privada y respaldada de forma segura.
- [ ] HTTPS válido.
- [ ] `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` exactos.
- [ ] Cookies Secure activas.
- [ ] HSTS revisado antes de habilitar preload.
- [ ] Redis no expuesto públicamente.
- [ ] `VINOVA_TRUST_PROXY_HEADERS=True` únicamente detrás de Nginx o balanceador controlado.
- [ ] Activar 2FA obligatorio solo después de enrolar las cuentas administrativas.
- [ ] Probar restauración antes de endurecer políticas que puedan bloquear administradores.

## No hacer

- [ ] No usar `docker compose down -v` salvo que se quiera eliminar los volúmenes.
- [ ] No compartir `.env` ni ZIP del proyecto que contenga `.git`, `media/` o `private/` reales.
- [ ] No cambiar `SECRET_KEY` sin plan de rotación y recuperación de 2FA.
