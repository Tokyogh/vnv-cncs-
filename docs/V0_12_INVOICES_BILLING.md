# Vinova Pro v0.12 — Facturación, comprobantes y corrección de dashboards

## Objetivo

Esta versión estabiliza la entrada `/dashboard/`, mejora la presentación del perfil público/cliente y agrega el módulo interno de facturación.

El módulo no pretende sustituir una integración tributaria electrónica oficial. Deja una base empresarial para comprobantes internos, proformas, facturas, pagos aplicados, numeración por sucursal, vista imprimible y trazabilidad. La conexión con SRI/ERP externo debe implementarse como integración posterior según cada empresa.

## Correcciones incluidas

- `/dashboard/` ya no depende de una redirección silenciosa para usuarios internos. Ahora muestra una entrada segura con la experiencia recomendada por rol.
- Usuarios comunes sin permiso interno siguen separados del área de trabajadores y son enviados a `/accounts/profile/`.
- `/accounts/profile/` recibió estilos y orden visual de página pública, sin sidebar interno.
- Sidebar interno ahora muestra Facturación solo a usuarios con permiso de facturación.

## Rutas nuevas

```txt
/dashboard/invoices/
/dashboard/invoices/new/
/dashboard/invoices/<id>/
/dashboard/invoices/<id>/print/
/dashboard/invoices/<id>/lines/new/
/dashboard/invoices/<id>/payments/apply/
/dashboard/invoices/<id>/action/<issue|apply_sale_payments|void>/
```

## API nueva

```txt
/api/invoices/
/api/invoices/metrics/
/api/invoices/ready-sales/
/api/invoice-lines/
/api/invoice-payments/
/api/invoice-sequences/
/api/invoice-status-history/
```

## Modelos agregados

- `InvoiceSequence`
- `InvoiceRecord`
- `InvoiceLine`
- `InvoicePaymentApplication`
- `InvoiceStatusHistory`

## Permisos nuevos

```txt
invoices.view
invoices.issue
invoices.manage
invoices.void
```

## UX

Los formularios usan búsqueda en selects grandes cuando aplica, especialmente al seleccionar venta origen, sucursal o pago comercial.

## Comando demo

```bash
python manage.py seed_demo_invoices
```

## Validación realizada

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado: `48 passed`.

También se probó migración completa, seed demo completo y rutas principales de HTML/API.
