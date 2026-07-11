# Vinova Pro v0.13 — Reportes empresariales

Esta versión agrega el primer módulo grande de reportes internos para dirección, auditoría y equipos operativos.

## Objetivo

Convertir los datos ya existentes de vehículos, clientes, inventario, ventas, facturación, documentos y auditoría en paneles consultables desde la web, sin obligar a usuarios no técnicos a revisar base de datos, archivos o comandos.

## Rutas internas nuevas

- `/dashboard/reports/` — centro de reportes empresariales.
- `/dashboard/reports/sales/` — ventas por fecha, estado, sucursal y operación.
- `/dashboard/reports/branches/` — rendimiento por sucursal.
- `/dashboard/reports/vehicles/` — vehículos por estado, marca y sucursal.
- `/dashboard/reports/inventory/` — stock bajo y movimientos recientes.
- `/dashboard/reports/stock_movements/` — trazabilidad de movimientos de stock.
- `/dashboard/reports/invoices/` — facturas, proformas y comprobantes emitidos.
- `/dashboard/reports/customers/` — clientes nuevos por fecha, ciudad, asesor y estado.
- `/dashboard/reports/products/` — productos, accesorios y servicios vendidos.
- `/dashboard/reports/activity/` — actividad auditada de usuarios.

## Exportación

Cada reporte soporta:

- CSV real.
- Excel `.xlsx` con `openpyxl`.
- Vista imprimible para guardar como PDF desde el navegador.

Ejemplos:

- `/dashboard/reports/sales/export/csv/`
- `/dashboard/reports/sales/export/xlsx/`
- `/dashboard/reports/sales/print/`

## API REST

Endpoints nuevos:

- `/api/reports/summary/`
- `/api/reports/<report_type>/`

Requieren usuario autenticado con permiso `reports.view` o superusuario.

## Arquitectura

Archivos principales:

- `apps/reports/models.py`
- `apps/reports/forms.py`
- `apps/reports/selectors.py`
- `apps/reports/services.py`
- `apps/reports/views.py`
- `apps/reports/permissions.py`
- `apps/reports/tasks.py`
- `apps/reports/api/views.py`
- `apps/reports/api/serializers.py`
- `apps/reports/tests/test_reports_enterprise.py`
- `templates/reports/internal/`

La lógica de consultas queda en `selectors.py`, la exportación en `services.py`, permisos en `permissions.py` y vistas web/API separadas.

## Modelo agregado

`ReportExportJob` registra exportaciones para trazabilidad:

- tipo de reporte;
- formato;
- filtros usados;
- usuario solicitante;
- cantidad de filas;
- estado;
- fecha de finalización.

## Notas

- Los reportes visuales limitan filas en pantalla para no renderizar tablas gigantes.
- Las exportaciones limitan inicialmente hasta 5000 filas por archivo para proteger rendimiento.
- `generate_report_export_task` deja preparado el punto de integración con Celery para reportes pesados en una fase posterior.
- La vista imprimible permite guardar PDF desde el navegador. Generación PDF binaria con Celery puede integrarse después cuando se elija dependencia de producción.
