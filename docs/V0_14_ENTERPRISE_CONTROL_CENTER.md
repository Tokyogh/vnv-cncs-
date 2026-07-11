# Vinova Pro v0.14 — Enterprise Control Center

## Objetivo

Agregar un centro visual para que la empresa pueda administrar configuración central sin tocar archivos de raíz, plantillas HTML, código ni variables sensibles manualmente para tareas operativas normales.

## Alcance

### Centro empresarial

Rutas:

- `/dashboard/company/`
- `/dashboard/company/profile/`
- `/dashboard/company/public-site/`
- `/dashboard/company/contact/`
- `/dashboard/company/legal/`

Permiso requerido:

- `enterprise.manage`

El módulo administra:

- datos centrales de la empresa única de la instalación;
- logo y colores corporativos;
- textos de portada pública;
- visibilidad de precios y sucursales públicas;
- contacto, WhatsApp, horarios y redes;
- footer y textos legales;
- base para protección de datos personales.

### SRI base

Rutas:

- `/dashboard/company/sri/`
- `/dashboard/company/sri/establishments/`
- `/dashboard/company/sri/sequences/`

Permiso requerido:

- `sri.manage`

Modelos agregados:

- `SriConfiguration`
- `SriEstablishment`
- `SriSequence`

La integración queda preparada para:

- RUC;
- razón social;
- nombre comercial;
- ambiente pruebas/producción;
- estado de configuración;
- tipo de emisión;
- obligado a llevar contabilidad;
- resoluciones;
- certificado electrónico en storage privado;
- referencia segura a secreto de clave;
- establecimientos;
- puntos de emisión;
- secuenciales por tipo de comprobante.

Esta versión no afirma emisión oficial completa ante SRI. La activación final requiere certificado real, clave segura, datos tributarios reales, validación XML/firma y pruebas con ambiente correspondiente.

### Políticas de aprobación

Ruta:

- `/dashboard/company/approval-policies/`

Permisos:

- `enterprise.manage`
- `approvals.manage` queda sembrado para separar en fases posteriores.

Modelo agregado:

- `ApprovalPolicy`

Acciones base:

- cambio de precio;
- descuento comercial;
- confirmación de venta;
- anulación de comprobante;
- ajuste de stock;
- eliminación permanente;
- cambio de estado crítico.

Modos:

- automático;
- requiere aprobación;
- solo si supera umbral;
- desactivado.

Criterio de producto:

- no frenar ventas normales;
- sí filtrar acciones críticas;
- dejar configuración editable por empresa.

## API REST

Endpoints nuevos:

- `/api/company-public-settings/`
- `/api/approval-policies/`
- `/api/sri-configurations/`
- `/api/sri-establishments/`
- `/api/sri-sequences/`

## Seeds

Nuevo comando:

```bash
python manage.py seed_enterprise_control_center
```

También se actualizó:

```bash
python manage.py seed_demo_organization
```

Ahora crea configuración pública, configuración SRI base, establecimiento demo, secuencias demo y políticas de aprobación.

## Validación

```bash
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado validado en este entorno:

```text
57 passed
```
