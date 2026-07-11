# Vinova Pro v0.15.2 — Hotfix del flujo de importación de vehículos

Esta versión toma como base `v0.15.1_imports_catalog_templates_hotfix` y completa el flujo real de importación de vehículos antes de continuar con v0.16.

## Objetivo

Permitir que un usuario autorizado pueda descargar una plantilla clara, cargar vehículos, revisar errores por fila, confirmar cambios y comprobar que los vehículos aparecen —o no aparecen— en el catálogo según la opción elegida.

## Cambios funcionales

### Acceso visible

- Botón **Importar vehículos** en `/dashboard/vehicles/`.
- Acceso directo a `/dashboard/imports/new/?type=vehicles`.
- Botones visibles para descargar CSV o Excel.
- Guía de tres pasos en la pantalla de importación.
- En el detalle del lote se puede abrir el módulo de vehículos y cada vehículo creado/actualizado.

### Publicación correcta

La regla pública ahora es:

```text
estado = Disponible
AND
published_at tiene valor
```

Por tanto:

- `publicar_en_catalogo=si` + `estado=Disponible` publica el vehículo.
- `publicar_en_catalogo=no` mantiene el vehículo interno, pero no lo muestra en `/vehicles/`.
- Una actualización por VIN puede retirar un vehículo del catálogo usando `publicar_en_catalogo=no`.
- Los vehículos reservados, vendidos, ocultos o archivados no pueden marcarse como publicados durante la importación.

### Validaciones nuevas

- VIN obligatorio y máximo de 40 caracteres.
- VIN duplicado dentro del mismo archivo: todas las filas duplicadas quedan inválidas.
- VIN perteneciente a un vehículo eliminado: requiere revisión manual.
- Marca y modelo obligatorios y con longitud válida.
- Año entre 1886 y el año actual más dos.
- Precio no negativo.
- Kilometraje no negativo.
- Estado reconocido.
- `publicar_en_catalogo` y `destacado` aceptan únicamente valores equivalentes a sí/no.
- Archivo sin filas de datos no puede confirmarse.

### Creación y actualización

- Si el VIN no existe, se crea el vehículo.
- Si el VIN ya existe, se actualiza.
- Las marcas y modelos se buscan sin distinguir mayúsculas/minúsculas para evitar duplicados como `Chevrolet` y `chevrolet`.
- Cada creación o actualización genera un registro de auditoría con `batch_id` y `row_number`.

## Plantilla Excel mejorada

La plantilla `.xlsx` contiene:

- `datos`: hoja limpia para completar.
- `instrucciones`: flujo y leyenda visual.
- `ejemplo`: fila de ejemplo separada para no importarla accidentalmente.
- `sucursales`: códigos de sucursales activas.
- `valores_validos`: catálogos auxiliares.

Mejoras visuales:

- encabezados corporativos;
- campos obligatorios y opcionales diferenciados;
- encabezado congelado;
- autofiltro;
- anchos de columna controlados;
- formato de moneda, año y cantidades;
- listas desplegables para estado, sí/no y sucursal;
- validaciones de año, precio y kilometraje;
- resaltado de campos obligatorios faltantes únicamente cuando la fila contiene datos.

## Flujo de prueba manual

1. Abrir `/dashboard/vehicles/`.
2. Presionar **Importar vehículos**.
3. Descargar la plantilla Excel.
4. Completar la hoja `datos`.
5. Subir el archivo.
6. Revisar filas y errores.
7. Confirmar la importación.
8. Abrir el vehículo desde el detalle del lote.
9. Verificar `/vehicles/` según `publicar_en_catalogo`.
10. Cargar fotos, galería, video, modelo 3D o manual desde la ficha del vehículo.

## Validaciones técnicas ejecutadas

```bash
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado en este entorno:

```text
69 passed
```

No se agregaron cambios de modelos, por lo que no se requieren migraciones nuevas en v0.15.2.
