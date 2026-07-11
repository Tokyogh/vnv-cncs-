# Vinova Pro v0.19 — Seguridad avanzada y hardening

Vinova Pro es una plataforma empresarial modular para gestión automotriz. Esta entrega conserva todos los módulos anteriores e incorpora autenticación en dos pasos, políticas de contraseña, control de sesiones, rate limiting, headers de seguridad, revisión de API y aislamiento reforzado de documentos privados.

## Versión actual

`v0.19_security_hardening`

Base utilizada: `v0.18_backups_recovery_data_protection`.

## Funcionalidades principales

- TOTP compatible con aplicaciones autenticadoras.
- Secretos TOTP cifrados y códigos de recuperación almacenados como hashes.
- 2FA opcional u obligatorio según política y nivel administrativo.
- Historial, composición y vencimiento de contraseñas.
- Cambio obligatorio después de restablecimientos administrativos.
- Registro, límite, expiración por inactividad y revocación de sesiones.
- Rate limiting por IP y por combinación IP/usuario mediante Redis.
- Headers HTTP de hardening y configuración segura de producción.
- Dashboard de seguridad con sesiones, alertas y administradores pendientes de 2FA.
- Documentos privados limitados por alcance de sucursal.
- API con permisos, throttling y endpoints de seguridad de solo lectura.
- Comando de revisión operativa de seguridad.

## Rutas principales

```text
/dashboard/security/
/dashboard/security/policy/
/security/2fa/setup/
/security/2fa/challenge/
/security/2fa/disable/
/security/password/change/
/security/sessions/
```

API:

```text
/api/security-policies/
/api/security-sessions/
```

## Aplicación local con Docker

Copia y reemplaza los archivos dentro del proyecto principal, conservando `.env`, `media/`, `private/` y los datos locales.

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose up
```

No uses `docker compose down -v`, porque elimina la base y los volúmenes.

## Revisión de seguridad

```bash
docker compose run --rm web python manage.py security_review
docker compose run --rm web python manage.py verify_audit_integrity
docker compose run --rm web python manage.py check
```

En producción:

```bash
docker compose run --rm web python manage.py check --deploy --settings=config.settings.production
```

Antes de exigir 2FA desde la política, cada administrador debe activarlo en su perfil para evitar bloqueos operativos.

## Documentación

- `docs/V0_19_SECURITY_HARDENING.md`
- `docs/CHECKLIST_V0_19_SECURITY_HARDENING.md`
- `docs/SEGURIDAD.md`
- `docs/PRODUCCION.md`

## Validación técnica esperada

```bash
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

La prueba final local debe realizarse también en Docker Desktop/Windows con PostgreSQL y Redis reales.

## Commit sugerido

```bash
git add .
git commit -m "feat(security): agregar 2fa sesiones y hardening v0.19"
```

## Validación realizada en esta entrega

- `python manage.py check`: correcto.
- `makemigrations --check --dry-run`: sin cambios pendientes.
- Suite dividida para validación estable: `75 passed` + `26 passed` = **101 pruebas aprobadas**.
- `check --deploy` con configuración de producción: sin advertencias.
- Rutas web, API, esquema OpenAPI y Swagger: respuesta 200.
- Migración simulada desde v0.18: datos existentes conservados y perfiles de seguridad creados.
- Cadena SHA-256 de auditoría: íntegra.

Queda pendiente la prueba visual y operativa en Docker Desktop/Windows con PostgreSQL y Redis reales.
