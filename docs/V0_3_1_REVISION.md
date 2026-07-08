# Vinova Pro v0.3.1 - Revisión de paquete

Esta revisión se preparó después de inspeccionar el ZIP actual de Vinova Pro v0.3.

## Correcciones incluidas

- Se actualizaron las pruebas de roles para respetar la regla de negocio: los roles operativos requieren sucursal al asignarse.
- Se agregó una prueba explícita para comprobar que un rol operativo sin sucursal sea rechazado por el servicio.
- Se agregó una prueba explícita para comprobar que un rol global pueda asignarse sin sucursal.
- `config.settings.test` ahora usa caché local en memoria, evitando fallos de pruebas por Redis no disponible fuera de Docker.
- `config.settings.test` permite ejecutar pruebas con SQLite local, sin afectar el entorno principal Docker/PostgreSQL.
- La API de empresas y sucursales ahora valida permisos internos mediante `companies.manage` y `branches.manage`.
- `.gitignore` se reforzó para excluir artefactos locales como `celerybeat-schedule*`.

## Validaciones realizadas

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
pytest -q
python manage.py migrate
python manage.py seed_roles
python manage.py seed_demo_organization
```

Rutas verificadas con usuario superadmin:

- `/`
- `/accounts/profile/`
- `/accounts/users/`
- `/companies/`
- `/branches/`
- `/vehicles/`
- `/admin/`
- `/api/companies/`
- `/api/branches/`

## Nota de seguridad del paquete

El ZIP entregable no debe incluir:

- `.env`
- `.git/`
- `celerybeat-schedule`
- `__pycache__/`
- `.pytest_cache/`
- bases de datos locales
- backups
- archivos privados reales
- notas con contraseñas o enlaces internos
