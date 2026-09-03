# Vinova Pro v1.1.0 — Bloque 1: integridad del flujo comercial

## Estado de la base inspeccionada

- Versión real declarada: `1.0.1`.
- Rama Git encontrada: `feature/v0-2-auth-roles`.
- La rama no representa el alcance actual del producto; el árbol contiene muchos módulos posteriores.
- No se incrementó la versión del producto porque v1.1.0 todavía no está cerrada.
- `nd.txt`, archivos `.env`, datos privados, certificados, volúmenes y credenciales no fueron modificados ni incluidos en la entrega.

## Inventario comercial real

| Área | Implementación encontrada | Estado actual |
|---|---|---|
| CRM | `apps.leads` | Leads, actividades, asignación, test drive, conversión y creación de cotización. |
| Clientes | `apps.customers` | Cliente, intereses y notas; deduplicación parcial. |
| Cotización / reserva / venta | `apps.sales` | Un único `SaleRecord` cambia de tipo y estado. Incluye líneas, pagos e historial. |
| Vehículos | `apps.vehicles` | Unidad concreta por sucursal, VIN/código interno, estados de disponibilidad. |
| Inventario | `apps.inventory` | Stock por sucursal, movimientos y cantidades reservadas. |
| Facturación | `apps.invoices` | Factura desde venta, líneas históricas, emisión y aplicación de pagos. |
| SRI | `apps.sri_integration` | Configuración, establecimientos y secuencias. No existe todavía envío/autorización de facturas. |
| Documentos | `apps.documents` | Módulo independiente; no constituye aún un expediente comercial completo. |

## Flujo encontrado antes de este bloque

```text
Lead
  ├─ seguimiento / actividades / test drive
  ├─ conversión a Customer
  └─ creación de SaleRecord(kind=quote, status=quoted)
       ├─ líneas de artículos y servicios
       ├─ reserva manual
       ├─ pago
       ├─ confirmación como venta
       └─ creación de InvoiceRecord
            └─ emisión y aplicación de pagos

SRI: configuración separada, sin conexión de transmisión/autorización.
Entrega y postventa: todavía sin conexión transaccional al cierre de la venta.
```

## Problemas críticos confirmados

1. Una segunda operación podía intentar reservar una unidad ya marcada como reservada, porque no se verificaba quién era propietario del compromiso.
2. La confirmación de venta y la liberación de una reserva podían afectar una unidad comprometida por otra operación.
3. No existía una restricción de base de datos que impidiera dos compromisos activos sobre el mismo vehículo.
4. Una reserva podía quedar sin fecha de vencimiento y no existía liberación automática.
5. Los selectores y endpoints de ventas no aplicaban de manera uniforme el alcance por sucursal.
6. La API permitía que el contrato de actualización directa quedara expuesto a caminos que no pasaban por los servicios auditados.
7. Los roles con `starts_at` futuro o `expires_at` vencido seguían otorgando permisos.
8. Dos pagos concurrentes podían superar el saldo si no se serializaba la operación sobre la venta.
9. La venta de inventario no descontaba correctamente el stock reservado por otras operaciones.
10. La generación de número comercial basada en conteo podía colisionar bajo concurrencia.

## Cambios aplicados

### Integridad de vehículo y reserva

- Restricción condicional `unique_active_vehicle_commitment` para impedir dos operaciones `reserved`/`sold` activas sobre la misma unidad.
- Restricción `reserved_sale_requires_expiry` para impedir reservas sin vencimiento.
- Migración con prevalidación: si la base existente contiene inconsistencias, se detiene sin ocultarlas ni corregirlas silenciosamente.
- Bloqueos `select_for_update()` sobre operación, vehículo y stock.
- Verificación explícita de conflicto antes de reservar, vender o liberar.
- Savepoint para traducir una colisión concurrente sin dejar la transacción inutilizable.

### Vencimientos

- Tarea Celery idempotente `apps.sales.tasks.expire_overdue_sales`.
- Ejecución programada por Celery Beat; intervalo configurable mediante `VINOVA_SALES_EXPIRY_INTERVAL` (300 segundos por defecto).
- Liberación auditada de vehículo y stock al vencer una reserva.
- Expiración de cotizaciones cuya vigencia terminó.

### Multiempresa, sucursal y permisos

- Nuevo alcance centralizado en `apps.accounts.scopes`.
- Listados, detalle, métricas y API de ventas limitados a las sucursales autorizadas.
- Validaciones centrales para cliente, asesor y vehículo, independientemente de si la operación nace en formulario, API o CRM.
- Roles programados o vencidos ya no conceden permisos ni acceso al panel interno.
- La API de ventas queda de solo lectura/creación y usa acciones explícitas para reservar, confirmar y cancelar; no admite `PATCH`, `PUT` ni `DELETE` directos.

### Pagos, stock y trazabilidad

- La venta se bloquea antes de registrar un pago.
- Un pago confirmado no puede superar el saldo pendiente.
- La confirmación de venta respeta stock reservado por otras operaciones.
- Las transiciones generan historial y auditoría.
- La creación de cotización desde CRM reutiliza el servicio comercial central, evitando reglas duplicadas.
- La asignación de números comerciales reintenta colisiones bajo restricción única.

### Operación previa a migración

Se agregó:

```bash
python manage.py check_commercial_integrity
```

El comando falla de forma explícita si encuentra:

- reservas activas sin vencimiento;
- varias reservas/ventas activas para el mismo vehículo.

## Pruebas incorporadas

Se añadieron 11 regresiones para:

- doble reserva por servicio;
- doble compromiso rechazado por base de datos;
- vencimiento obligatorio;
- tarea automática de expiración y liberación;
- alcance de sucursal en HTML y API;
- bloqueo de actualización/eliminación directa por API;
- rechazo de sobrepago;
- stock reservado por otra operación;
- vigencia temporal de roles;
- cliente de otra sucursal rechazado por el servicio central;
- comando de prevalidación comercial.

## Verificaciones ejecutadas en el entorno de análisis

- Compilación Python/AST: aprobada.
- `manage.py check`: 0 problemas.
- `makemigrations --check --dry-run`: sin cambios faltantes.
- Regresiones focalizadas (ventas, CRM y roles): 30 aprobadas.
- Suite principal de aplicaciones, excluyendo pruebas Playwright dependientes de binarios de Windows: 216 aprobadas.
- La suite Playwright/TLS/Docker no pudo ejecutarse en este entorno Linux aislado porque el ZIP conservaba binarios Windows y Docker Desktop no está disponible aquí.

## Alcance propuesto para completar v1.1.0

### Obligatorio para cerrar la versión

1. Normalización y deduplicación de clientes por cédula/RUC, correo y teléfonos, con mecanismo de fusión auditada.
2. Aprobación de descuentos altos, bloqueo de modificación después de aprobar y snapshot completo de precios/condiciones.
3. Flujo explícito de liberación manual, extensión de reserva y reasignación, con permisos separados.
4. Pagos: reversión, conciliación, evidencia, referencias únicas e idempotencia de integraciones.
5. Facturación: una factura activa por venta/tipo, alcance por sucursal en HTML/API y bloqueo transaccional de emisión.
6. Conexión factura → SRI: XML, firma, envío, autorización, rechazo, reintentos Celery e idempotencia.
7. Expediente de documentos y checklist de entrega conectado a la venta.
8. Evento de entrega que active postventa sin duplicar datos.
9. Pruebas de concurrencia reales sobre PostgreSQL y smoke Docker completo.

### Riesgos pendientes de prioridad alta

- Los selectores y endpoints de `customers` e `invoices` todavía no aplican alcance por sucursal de forma uniforme.
- `leads` usa reglas basadas en códigos de rol y `user.branch`, no el nuevo alcance central por permiso; debe consolidarse.
- La conversión de lead deduplica solo por correo/teléfono y no dispone de documento tributario en el modelo actual.
- Facturación permite originarse desde operaciones reservadas o aprobadas; debe definirse el contrato empresarial y fiscal exacto.
- No existe aún integración de facturas con SRI, XML, firma ni autorización.
- No existe reversión auditada de pagos comerciales.
- No existe aprobación formal de descuentos.
- Entrega y postventa siguen desconectadas.

## Comprobación Docker recomendada

Después de instalar el bloque y antes de operar con datos reales, ejecutar una sola vez desde la raíz:

```powershell
$env:VINOVA_QA_IGNORE_PROJECT_ENV='0'; docker compose -f docker-compose.yml -f docker-compose.staging.yml run --rm web sh -lc "python manage.py check_commercial_integrity && python manage.py migrate --plan && python manage.py check && pytest apps/sales/tests/test_commercial_integrity_v110.py apps/sales/tests/test_sales_operations.py apps/leads/tests/test_crm_v017.py -q"
```

Si `check_commercial_integrity` informa registros, no forzar la migración: deben revisarse y corregirse con trazabilidad.
