# Vinova Pro v0.15.1 - Hotfix importaciones, plantillas y catálogo

Esta versión corrige y mejora `v0.15_importaciones_masivas_data_center` para que las importaciones sean más útiles en una empresa real y alimenten mejor el catálogo público sin mezclar multimedia en Excel.

## Cambios principales

- Los archivos originales de importación se guardan con `PrivateMediaStorage` en `private/imports/originals/`.
- Se agrega `default_branch` al lote de importación para usar una sucursal por defecto cuando el archivo no trae sucursal por fila.
- Se agrega `require_vehicle_branch` para exigir sucursal en importaciones de vehículos cuando la empresa lo configure.
- Las plantillas CSV de vehículos incluyen campos comerciales para el catálogo público.
- Se agregan plantillas Excel `.xlsx` con hojas:
  - `datos`
  - `instrucciones`
  - `sucursales`
  - `valores_validos`
- Las importaciones de vehículos crean/actualizan datos reales de `Vehicle` y alimentan:
  - catálogo público si el estado es disponible;
  - destacados comerciales;
  - especificaciones por parte como motor, transmisión, seguridad, interior y tecnología.
- La multimedia de vehículos se mantiene fuera de la importación masiva: fotos, galería, modelo 3D, videos y manuales se cargan desde la ficha del vehículo.

## Rutas relevantes

- `/dashboard/imports/`
- `/dashboard/imports/new/`
- `/dashboard/imports/templates/vehicles/`
- `/dashboard/imports/templates/vehicles/?format=xlsx`
- `/dashboard/imports/templates/customers/?format=xlsx`
- `/dashboard/imports/templates/inventory/?format=xlsx`
- `/dashboard/imports/templates/stock/?format=xlsx`

## Reglas funcionales

### Vehículos

La importación de vehículos ahora puede usar:

```csv
marca,modelo,año,vin,placa,version,color,kilometraje,precio,estado,sucursal_codigo,publicar_en_catalogo,destacado,resumen,descripcion_publica,motor,transmision,seguridad,interior,tecnologia,garantia,consumo,capacidad,etiquetas
```

Reglas:

- `marca`, `modelo`, `año` y `vin` siguen siendo obligatorios.
- Si la fila trae `sucursal_codigo` o `sucursal`, se usa esa sucursal.
- Si la fila no trae sucursal, se usa la sucursal por defecto del formulario cuando exista.
- Si está activo `Exigir sucursal para vehículos`, el lote falla si no hay sucursal por fila ni por defecto.
- `publicar_en_catalogo=si` y `estado=Disponible` dejan el vehículo visible en el catálogo público.
- `destacado=si` marca el vehículo como destacado.
- Campos como `motor`, `transmision`, `seguridad`, `interior` y `tecnologia` crean/actualizan especificaciones comerciales.

### Multimedia

No se importa por ZIP ni por Excel.

Motivo:

- Es más claro para usuarios no técnicos subir imágenes desde la ficha del vehículo.
- Evita errores por nombres de archivo, rutas manuales o archivos mezclados.
- Permite controlar qué imagen es principal, cuál es galería, cuál es 3D, cuál es fallback y cuál es manual.

Flujo recomendado:

1. Importar vehículos y datos comerciales.
2. Confirmar lote.
3. Entrar a `/dashboard/vehicles/<id>/`.
4. Subir fotos, galería, modelo 3D, fallback, videos o manuales desde la ficha.

### Clientes

Los clientes no requieren sucursal obligatoria. Se prioriza ciudad/provincia para análisis comercial.

### Stock

El stock requiere sucursal por fila o sucursal por defecto.

## Seguridad

Los archivos originales pueden contener información sensible, por eso ahora se guardan en `private/` y no se sirven públicamente desde `/media/` ni `/static/`.

## Validación realizada

```bash
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado esperado en esta versión:

```txt
63 passed
```
