# Vinova Pro v0.8 Sales Operations

La versión `v0.8` agrega el módulo grande de operación comercial: cotizaciones, reservas, ventas, líneas de artículos/servicios, pagos, historial de estados y conexión real con vehículos e inventario.

## Objetivo

Preparar el flujo central de una concesionaria real:

1. Un asesor crea una cotización para un cliente.
2. La cotización puede asociarse a un vehículo.
3. Se agregan accesorios, repuestos, servicios o mantenimientos desde inventario.
4. La operación puede pasar a reserva.
5. Al reservar, el vehículo cambia a `Reservado` y el stock físico queda reservado.
6. Al confirmar venta, el vehículo cambia a `Vendido` y el inventario se descuenta.
7. Los pagos quedan registrados y el saldo se recalcula.
8. Todo cambio crítico genera historial y auditoría.

## Rutas internas

```txt
/dashboard/sales/
/dashboard/sales/new/
/dashboard/sales/attention/
/dashboard/sales/<id>/
/dashboard/sales/<id>/edit/
/dashboard/sales/<id>/lines/new/
/dashboard/sales/<id>/payments/new/
/dashboard/sales/<id>/action/reserve/
/dashboard/sales/<id>/action/confirm/
/dashboard/sales/<id>/action/cancel/
/dashboard/sales/<id>/action/expire/
```

## API REST

```txt
/api/sales/
/api/sale-lines/
/api/sale-payments/
/api/sale-status-history/
```

Acciones API incluidas:

```txt
POST /api/sales/<id>/reserve/
POST /api/sales/<id>/confirm/
POST /api/sales/<id>/cancel/
```

## Modelos agregados

- `SaleRecord`: documento comercial principal.
- `SaleLine`: líneas de artículos, servicios o accesorios.
- `SalePayment`: pagos, anticipos o abonos.
- `SaleStatusHistory`: historial de cambios de estado.

## Estados comerciales

```txt
Borrador
Cotizado
Reservado
Aprobado
Vendido
Cancelado
Anulado
Expirado
```

## Tipos de operación

```txt
Cotización
Reserva
Venta
```

## Reglas implementadas

- No se puede vender un vehículo ya vendido o archivado.
- No se puede reservar un vehículo que no esté disponible.
- El vehículo asociado debe pertenecer a la misma sucursal de la operación.
- Al reservar, el vehículo queda en estado `Reservado`.
- Al confirmar venta, el vehículo queda en estado `Vendido`.
- Los artículos con stock físico validan disponibilidad por sucursal.
- Al reservar, se incrementa `reserved_quantity` del stock.
- Al confirmar venta, se descuenta el stock físico y se libera la cantidad reservada.
- Los servicios sin stock físico pueden venderse sin afectar inventario.
- Las operaciones cerradas no admiten edición normal de líneas.
- Pagos confirmados actualizan `amount_paid` y `balance_due`.

## Permisos usados

```txt
sales.quote
sales.reserve
sales.sell
```

## Comando demo

```bash
python manage.py seed_demo_sales
```

Ejecutar después de:

```bash
python manage.py seed_demo_organization
python manage.py seed_demo_vehicles
python manage.py seed_demo_customers
python manage.py seed_demo_inventory
```

## Pruebas agregadas

Se agregan pruebas para:

- acceso protegido al módulo de ventas;
- bloqueo a usuarios comunes;
- creación de cotización desde vista interna;
- reserva con cambio de estado de vehículo;
- reserva de stock por sucursal;
- confirmación de venta con descuento de stock;
- actualización del sidebar interno.

Validación esperada:

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test pytest -q
```

Resultado validado:

```txt
34 passed
System check identified no issues
No changes detected
```

## Nota de alcance

Este módulo prepara el camino para `v0.9`, donde se recomienda avanzar con facturación y documentos privados. La venta ya queda registrada, pero la generación fiscal/PDF, rutas protegidas de factura y almacenamiento privado deben quedar en el módulo de facturación/documentos.
