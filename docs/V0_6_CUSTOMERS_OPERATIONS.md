# Vinova Pro v0.6 - Módulo interno de clientes

## Objetivo

Esta versión agrega el módulo empresarial de clientes como base para cotizaciones, reservas, ventas, facturación y documentos privados.

La información de clientes no se expone en la web pública. Solo usuarios internos con permisos pueden acceder desde:

```txt
/dashboard/customers/
```

## Incluye

- Modelo `Customer` con persona natural y empresa.
- Identificación por cédula, RUC, pasaporte u otro documento.
- Contacto principal, email, teléfono, WhatsApp, ciudad, provincia y dirección.
- Estado comercial: prospecto, activo, VIP, inactivo y archivado.
- Sucursal asignada y asesor asignado.
- Observaciones internas.
- Intereses vehiculares del cliente.
- Notas de seguimiento: llamada, visita, correo, WhatsApp, general o importante.
- Auditoría en creación, edición, archivado, activación, notas e intereses.
- Filtros por búsqueda, estado, tipo y sucursal.
- API REST para clientes, notas e intereses.
- Comando demo `seed_demo_customers`.

## Rutas internas

```txt
/dashboard/customers/
/dashboard/customers/new/
/dashboard/customers/<id>/
/dashboard/customers/<id>/edit/
/dashboard/customers/<id>/notes/new/
/dashboard/customers/<id>/interests/new/
```

## API REST

```txt
/api/customers/
/api/customer-notes/
/api/customer-interests/
```

## Permisos

```txt
customers.view
customers.manage
```

`customers.view` permite consultar clientes.
`customers.manage` permite crear, editar, activar, archivar, agregar notas y registrar intereses.

## Pruebas realizadas

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py migrate --noinput
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py seed_roles
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py seed_demo_organization
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py seed_demo_vehicles
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py seed_demo_customers
```

Resultado esperado validado:

```txt
21 passed
System check identified no issues
No changes detected
```

## Nota de arquitectura

El módulo sigue la metodología original:

```txt
models.py
forms.py
views.py
services.py
selectors.py
admin.py
urls.py
api/serializers.py
api/views.py
tests/
templates/
management/commands/
```

Las vistas no concentran la lógica de negocio. La creación, edición, archivado, activación, notas e intereses pasan por `services.py`; las consultas y filtros pasan por `selectors.py`.
