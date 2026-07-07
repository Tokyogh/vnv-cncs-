# Vinova Pro v0.2 - Autenticación y roles

Esta fase agrega una primera interfaz interna propia para administrar usuarios, roles múltiples y estado de acceso sin depender únicamente del Django Admin.

## Incluye

- Login propio con usuario o correo.
- Backend de autenticación `EmailOrUsernameBackend`.
- Bloqueo temporal por intentos fallidos.
- Panel `/accounts/users/` para listar usuarios.
- Crear usuarios internos.
- Editar datos principales del usuario.
- Activar/desactivar usuarios.
- Asignar varios roles a un mismo usuario.
- Retirar roles sin borrar historial.
- Roles globales o limitados por sucursal.
- Restablecimiento de contraseña por administrador.
- Auditoría base de acciones críticas de usuarios y roles.
- Nombres del admin en español para módulos principales.

## Variables nuevas

```env
VINOVA_LOGIN_MAX_ATTEMPTS=5
VINOVA_LOGIN_LOCK_MINUTES=15
```

## Rutas principales

```txt
/accounts/login/
/accounts/logout/
/accounts/users/
/accounts/users/new/
/accounts/users/<id>/
/accounts/users/<id>/edit/
```

## Reglas de acceso

Las vistas internas usan permisos por código:

```txt
accounts.manage_users
accounts.assign_roles
```

Un superusuario de Django puede entrar siempre. Para usuarios internos normales, primero debe asignarse un rol con esos permisos, por ejemplo `admin_general`.

## Comandos recomendados después de actualizar

```bash
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose up
```

## Nota

Esta fase todavía no implementa 2FA ni recuperación por correo de usuario final. Quedan preparados para una siguiente fase de seguridad.
