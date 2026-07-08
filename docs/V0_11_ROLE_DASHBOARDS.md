# Vinova Pro v0.11 - Dashboards por rol

## Objetivo

Esta versión corrige la dirección del área interna: Vinova Pro no debe comportarse como si existiera un único dashboard para todos. La pantalla de entrada `/dashboard/` ahora funciona como enrutador inteligente y envía al usuario al panel que corresponde a su rol principal y permisos activos.

## Decisión de producto

- El usuario/cliente común no entra al área operativa: se mantiene en `/accounts/profile/`.
- Administración general tiene un dashboard global.
- Administración de sucursal tiene un dashboard operativo por sucursal.
- Gerencia comercial tiene un dashboard comercial.
- Vendedor tiene un dashboard de trabajo diario distinto.
- Inventario/bodega tiene dashboard de stock.
- Facturación tiene dashboard de ventas/documentos.
- Atención al cliente/postventa tiene dashboard de clientes y mensajes.
- Marketing/catálogo tiene dashboard de contenido comercial y recursos.
- Auditoría tiene dashboard de lectura/control.

## Rutas nuevas

```txt
/dashboard/                -> enrutador por rol
/dashboard/admin/          -> administración general
/dashboard/branch/         -> administración de sucursal
/dashboard/commercial/     -> gerencia comercial
/dashboard/seller/         -> vendedor/asesor comercial
/dashboard/inventory-home/ -> inventario y bodega
/dashboard/billing/        -> facturación/documentos
/dashboard/support/        -> atención al cliente/postventa
/dashboard/marketing/      -> catálogo y marketing
/dashboard/auditor/        -> auditoría/solo lectura
/dashboard/worker/         -> panel mínimo por permisos
/dashboard/internal/       -> compatibilidad legado
```

## UX corregida

El sidebar interno ya no muestra enlaces públicos como `Inicio público` o `Catálogo público`. La navegación interna se divide por grupos:

- Panel
- Operación
- Seguimiento
- Administración
- Control

Cada opción aparece solo si el usuario tiene permisos. Para el rol inferior, una sección no permitida no existe visualmente.

## Seguridad

Esta versión no solo oculta elementos visuales. Cada dashboard tiene validación de acceso en la vista. Los módulos internos mantienen sus permisos propios. El enrutador `/dashboard/` solo decide la experiencia inicial, no reemplaza la autorización real.

## Compatibilidad

La URL `dashboard:staff_home` se mantiene apuntando a `/dashboard/`, pero ahora redirige al dashboard correcto. Las rutas anteriores de módulos internos no cambian.

## Validación

Se validó con:

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado esperado:

```txt
System check identified no issues
No changes detected
39 passed
```
