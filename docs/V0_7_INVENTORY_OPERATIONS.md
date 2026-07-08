# Vinova Pro v0.7 - Inventario empresarial

Esta versión agrega el módulo interno de inventario para controlar artículos, servicios, stock por sucursal, movimientos y transferencias. El objetivo es preparar la base real para ventas, facturación, órdenes de taller, reportes y auditoría operativa.

## Rutas internas

```txt
/dashboard/inventory/
/dashboard/inventory/new/
/dashboard/inventory/<id>/
/dashboard/inventory/<id>/edit/
/dashboard/inventory/<id>/stock/new/
/dashboard/inventory/catalog-data/
/dashboard/inventory/low-stock/
/dashboard/inventory/movements/
/dashboard/inventory/movements/new/
/dashboard/inventory/transfers/new/
```

## API REST

```txt
/api/inventory-categories/
/api/inventory-items/
/api/inventory-stock/
/api/inventory-stock/low-stock/
/api/inventory-movements/
```

## Modelos agregados

- `InventoryCategory`: categorías jerárquicas para aceites, filtros, repuestos, accesorios y servicios.
- `InventoryItem`: artículo, SKU único, tipo, precio, costo, unidad, estado, visibilidad y control de stock.
- `BranchStock`: stock físico por sucursal, stock reservado, stock mínimo, ubicación interna y alerta de bajo stock.
- `StockMovement`: entradas, salidas, ajustes, transferencias, ventas, devoluciones, reservas y liberaciones.

## Reglas implementadas

- El SKU es único y se normaliza a mayúsculas desde formularios.
- El stock físico no puede ser negativo.
- Las salidas no pueden superar la cantidad disponible física.
- Los servicios pueden desactivar `track_stock` para no manejar unidades físicas.
- Las transferencias exigen sucursal origen y destino diferentes.
- Cada movimiento guarda cantidad anterior y nueva.
- Las transferencias guardan cantidad anterior/nueva de origen y destino.
- Todo cambio relevante registra auditoría.
- El acceso interno requiere permisos `inventory.view` o `inventory.manage_stock`.
- Las modificaciones requieren `inventory.manage_stock`.

## Comando demo

Después de crear empresa y sucursales demo:

```bash
python manage.py seed_demo_inventory
```

El comando crea categorías, artículos y stock inicial en sucursales activas.

## Pruebas incluidas

- Requiere login para entrar al módulo.
- Un usuario común no puede entrar.
- Un encargado de bodega puede crear artículos.
- Entradas, salidas y ajustes actualizan stock.
- No se permite stock negativo.
- Las transferencias actualizan origen y destino.
- El sidebar apunta al módulo real y ya no marca inventario como pendiente.

## Validación local

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado esperado de esta versión:

```txt
28 passed
System check identified no issues
No changes detected
```
