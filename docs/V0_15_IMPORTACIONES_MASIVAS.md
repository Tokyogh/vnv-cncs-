# Vinova Pro v0.15 - Importaciones masivas y base de datos/BI

Esta versión agrega el módulo `apps/imports/` para cargar datos operativos desde CSV o Excel `.xlsx` sin tocar archivos del proyecto, base de datos ni scripts manuales.

## Objetivo empresarial

Una concesionaria puede iniciar con cientos de vehículos, clientes y artículos. El módulo permite:

- Subir archivos desde la web.
- Validar encabezados y filas antes de guardar.
- Mostrar errores claros por fila.
- Confirmar la importación solo cuando no hay errores.
- Registrar archivo original, hash SHA-256, usuario responsable y resultado.
- Mantener trazabilidad para auditoría y futuros procesos BI.

## Rutas internas

- `/dashboard/imports/`
- `/dashboard/imports/new/`
- `/dashboard/imports/templates/vehicles/`
- `/dashboard/imports/templates/customers/`
- `/dashboard/imports/templates/inventory/`
- `/dashboard/imports/templates/stock/`
- `/dashboard/imports/<id>/`
- `/dashboard/imports/<id>/confirm/`

## API

- `/api/imports/`
- `/api/import-rows/`
- `/api/imports/<id>/rows/`

## Permiso nuevo

- `imports.manage`: permite gestionar importaciones masivas.
- `data.export`: base para datasets/exportaciones de analítica y BI.

El módulo solo debe estar disponible para staff autorizado. Un cliente o usuario común no debe ver ni usar importaciones.

## Mejora v0.15.1

La versión `v0.15.1` refuerza seguridad y utilidad de este módulo:

- Archivo original en `private/imports/originals/`, no en `media/`.
- Sucursal por defecto en el formulario.
- Opción de exigir sucursal para vehículos.
- Plantillas Excel `.xlsx` con instrucciones, sucursales y valores válidos.
- Campos comerciales para alimentar mejor catálogo público.
- Multimedia de vehículos desde la ficha del vehículo, no desde Excel/ZIP.

## Tipos de importación

### Vehículos

Columnas recomendadas:

```csv
marca,modelo,año,vin,placa,version,color,kilometraje,precio,estado,sucursal_codigo,publicar_en_catalogo,destacado,resumen,descripcion_publica,motor,transmision,seguridad,interior,tecnologia,garantia,consumo,capacidad,etiquetas
```

Reglas:

- `marca`, `modelo`, `año` y `vin` son obligatorios.
- Si la marca/modelo no existen, se crean.
- Si el VIN ya existe, se actualiza el vehículo.
- La sucursal puede venir por fila o por sucursal por defecto del formulario. Puede exigirse por configuración del lote.
- Los campos comerciales alimentan especificaciones/destacados del catálogo.
- La multimedia se sube desde la ficha del vehículo.

### Clientes

Columnas recomendadas:

```csv
tipo,identificacion_tipo,identificacion,nombres,apellidos,razon_social,email,telefono,whatsapp,ciudad,provincia,direccion,fuente
```

Reglas:

- El cliente no requiere sucursal obligatoria.
- Ciudad/provincia se guardan para análisis comercial.
- Si ya existe identificación o email, se actualiza.

### Inventario

Columnas recomendadas:

```csv
sku,nombre,categoria,tipo_articulo,unidad,precio,costo,estado,publico,controla_stock
```

Reglas:

- `sku` y `nombre` son obligatorios.
- Si el SKU ya existe, se actualiza.
- Si la categoría no existe, se crea.

### Stock por sucursal

Columnas recomendadas:

```csv
sku,sucursal_codigo,cantidad,stock_minimo,ubicacion,referencia
```

Reglas:

- El SKU debe existir previamente.
- La sucursal es obligatoria para stock.
- El movimiento se registra como ajuste con trazabilidad.

## Flujo seguro

1. Usuario autorizado sube archivo.
2. Sistema calcula hash y guarda archivo original.
3. Sistema valida filas.
4. Si hay errores, no permite confirmar.
5. Si no hay errores, el usuario confirma.
6. Sistema crea/actualiza registros y guarda resultado.

## Validaciones recomendadas

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

## Mejora v0.15.2 — Importación de vehículos

La versión `v0.15.2` corrige el control real de publicación, agrega acceso visible desde el módulo de vehículos, refuerza validaciones por fila, evita VIN duplicados y mejora visualmente la plantilla Excel. Consulta `docs/V0_15_2_VEHICLE_IMPORT_FLOW_HOTFIX.md`.
