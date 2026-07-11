# Vinova Pro v0.15.1 — Importaciones seguras y plantillas de catálogo

Vinova Pro es una plataforma web empresarial modular para gestión automotriz: página pública, catálogo, vehículos, clientes, inventario, ventas, documentos, multimedia, notificaciones, facturación, reportes, usuarios, roles, permisos y operación interna.

## Versión actual

`v0.15.1_imports_catalog_templates_hotfix`

Incluye todo lo anterior hasta `v0.14` y agrega el módulo de importaciones masivas. v0.14 conserva:

- Centro de configuración empresarial en `/dashboard/company/`.
- Perfil empresarial editable desde la web: razón social, nombre comercial, RUC, logo, colores y contacto base.
- Portada pública editable sin tocar HTML: hero, textos de catálogo, botones, footer y visibilidad de precios/sucursales.
- Contacto público editable: WhatsApp, correo, teléfono, dirección, horarios y redes.
- Textos legales base: privacidad, términos y tratamiento de datos.
- Módulo `sri_integration/` con configuración SRI base para Ecuador.
- Establecimientos, puntos de emisión y secuenciales SRI configurables desde panel visual.
- Certificado electrónico cargado en storage privado; la clave real no se guarda en texto plano, se referencia por secreto seguro.
- Políticas de aprobación configurables: automático, requiere aprobación, por umbral o desactivado.
- Permisos nuevos para rango alto: `enterprise.manage`, `sri.manage`, `approvals.manage`.
- API REST base para configuración pública, aprobaciones y SRI.
- Tests nuevos para Enterprise Control Center y SRI base.

## Decisiones del módulo

- No hay multi-tenant. Cada empresa mantiene su propia instalación, dominio, base de datos, archivos y configuración.
- `Company` representa la empresa dueña de esta instalación.
- SRI queda preparado arquitectónicamente, pero no se afirma emisión oficial completa sin certificado, datos reales, validación tributaria y pruebas contra ambiente correspondiente.
- Las aprobaciones no deben frenar ventas normales: las políticas permiten acciones automáticas o aprobación solo en casos críticos.


## Hotfix v0.15.1

Esta versión mejora el módulo de importaciones antes de continuar con nuevos módulos grandes:

- Los archivos originales de importación se guardan en `private/imports/originals/`, no en `media/`, porque pueden contener cédulas, RUC, correos, precios internos o stock.
- El formulario de importación permite seleccionar una **sucursal por defecto** para completar filas que no traen `sucursal_codigo` o `sucursal`.
- Puede activarse **exigir sucursal para vehículos** cuando la empresa no quiera vehículos sin ubicación operativa.
- Las plantillas de vehículos ahora alimentan mejor el catálogo público con campos comerciales: `publicar_en_catalogo`, `destacado`, `descripcion_publica`, `motor`, `transmision`, `seguridad`, `interior`, `tecnologia`, `garantia`, `consumo`, `capacidad` y `etiquetas`.
- Se agregan plantillas Excel `.xlsx` con hojas de instrucciones, sucursales y valores válidos.
- La multimedia de vehículos no se importa por Excel/ZIP. Fotos, galería, modelo 3D, videos y manuales se suben desde la ficha del vehículo para mantener control y claridad.

## Aplicación local con Docker

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_demo_organization
docker compose run --rm web python manage.py seed_enterprise_control_center
docker compose run --rm web python manage.py seed_demo_vehicles
docker compose run --rm web python manage.py seed_demo_customers
docker compose run --rm web python manage.py seed_demo_inventory
docker compose run --rm web python manage.py seed_demo_sales
docker compose run --rm web python manage.py seed_demo_documents
docker compose run --rm web python manage.py seed_demo_notifications
docker compose run --rm web python manage.py seed_demo_invoices
docker compose up
```

No uses `docker compose down -v` salvo que quieras borrar la base y volúmenes.

## Rutas principales

### Públicas

- `/` — portada pública editable desde Centro Empresarial.
- `/vehicles/` — catálogo público.
- `/accounts/profile/` — perfil del usuario.

### Internas existentes

- `/dashboard/` — entrada interna por rol.
- `/dashboard/admin/` — dashboard administrador.
- `/dashboard/billing/` — dashboard facturación.
- `/dashboard/vehicles/` — gestión interna de vehículos.
- `/dashboard/customers/` — gestión de clientes.
- `/dashboard/inventory/` — inventario.
- `/dashboard/sales/` — ventas, cotizaciones y reservas.
- `/dashboard/documents/` — documentos y recursos multimedia.
- `/dashboard/notifications/` — bandeja de notificaciones.
- `/dashboard/invoices/` — facturación y comprobantes.
- `/dashboard/reports/` — reportes empresariales.

### Rutas v0.14

- `/dashboard/company/` — Centro de configuración empresarial.
- `/dashboard/company/profile/` — perfil de empresa, branding base y logo.
- `/dashboard/company/public-site/` — portada pública y catálogo.
- `/dashboard/company/contact/` — contacto, horarios y redes.
- `/dashboard/company/legal/` — privacidad, términos y datos personales.
- `/dashboard/company/sri/` — configuración SRI base.
- `/dashboard/company/sri/establishments/` — establecimientos y puntos de emisión.
- `/dashboard/company/sri/sequences/` — secuenciales de comprobantes.
- `/dashboard/company/approval-policies/` — políticas de aprobación.


### Nuevas v0.15

- `/dashboard/imports/` — centro de importaciones masivas.
- `/dashboard/imports/new/` — subir CSV/XLSX y validar.
- `/dashboard/imports/templates/vehicles/` — plantilla de vehículos.
- `/dashboard/imports/templates/customers/` — plantilla de clientes.
- `/dashboard/imports/templates/inventory/` — plantilla de inventario.
- `/dashboard/imports/templates/stock/` — plantilla de stock por sucursal.

### API v0.15

- `/api/imports/`
- `/api/import-rows/`
- `/api/imports/<id>/rows/`

### API v0.14

- `/api/company-public-settings/`
- `/api/approval-policies/`
- `/api/sri-configurations/`
- `/api/sri-establishments/`
- `/api/sri-sequences/`

## Validaciones ejecutadas

```bash
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado esperado de esta versión:

```text
61 passed
```

## Nota sobre datos

Los datos operativos se guardan en PostgreSQL. Los comandos `seed_demo_*` crean registros demo en base de datos. No son tablas HTML estáticas.


## v0.15 Importaciones masivas

Agrega `/dashboard/imports/` para cargar vehículos, clientes, inventario y stock desde CSV/XLSX con validación por fila, vista previa, confirmación, trazabilidad, hash del archivo y API interna. También mejora la sidebar interna con scroll para que módulos como Reportes e Importaciones no queden ocultos.
