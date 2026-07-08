# Vinova Pro v0.5 - Operación interna de vehículos

## Objetivo

Esta versión separa mejor la experiencia pública de la operación interna y agrega el primer módulo funcional fuerte para vehículos.

La página pública sigue siendo la cara de concesionaria para clientes. El área interna deja de mostrar enlaces públicos redundantes y se enfoca en módulos de trabajo del personal autorizado.

## Cambios de direccionamiento

- `/` sigue siendo portada pública.
- `/vehicles/` sigue siendo catálogo público.
- `/vehiculos/` redirige al catálogo público para compatibilidad en español.
- `/dashboard/` es el dashboard interno.
- `/dashboard/vehicles/` es el módulo interno de vehículos.
- `/dashboard/vehicles/new/` crea vehículos.
- `/dashboard/vehicles/catalog-data/` administra marcas y modelos base.
- `/dashboard/vehicles/<id>/` muestra la ficha interna.
- `/dashboard/vehicles/<id>/edit/` edita la ficha base.

## Navegación interna

Se eliminaron del sidebar interno los enlaces:

- Inicio público
- Catálogo público

El sidebar ahora muestra solo módulos internos según permisos del usuario.

## Módulo de vehículos v0.5

Incluye:

- Listado interno con filtros por búsqueda, estado y sucursal.
- Métricas de estados: disponibles, reservados, vendidos, ocultos y archivados.
- Creación de vehículos.
- Edición de vehículos.
- Detalle interno.
- Publicar vehículo.
- Ocultar vehículo.
- Archivar vehículo.
- Gestión básica de marcas y modelos.
- Generación automática de `public_slug`.
- Auditoría en creación, edición y cambios de estado.
- Separación entre catálogo público y gestión interna.

## Permisos usados

- `vehicles.view`: acceder al módulo interno de vehículos.
- `vehicles.manage`: crear y editar vehículos, marcas y modelos.
- `vehicles.publish`: publicar, ocultar o archivar vehículos.

## Comando demo nuevo

```bash
python manage.py seed_demo_vehicles
```

Este comando crea marcas, modelos y vehículos demo para validar el catálogo público e interno.

## Pruebas validadas

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
pytest -q
```

Resultado esperado:

```txt
14 passed
No changes detected
System check identified no issues
```

## Siguiente etapa sugerida

v0.6 debería ampliar vehículos con:

- Galería múltiple.
- Imagen principal administrable.
- Recursos reutilizables.
- Especificaciones por partes.
- Preparación visual para modal comercial avanzado.
- Manuales/documentos asociados.
