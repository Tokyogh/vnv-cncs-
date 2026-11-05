# Módulos y feature flags

La instalación es single-tenant: una organización por despliegue. Los feature flags son globales para esa instalación.

## Postventa

`VINOVA_MODULE_POST_SALES_ENABLED=False` por defecto.

Al activarlo se habilitan navegación, vistas, servicios y notificaciones de órdenes de postventa. Desactivado no bloquea ventas, inventario ni el resto del núcleo.

## Backups automáticos

`VINOVA_AUTOMATED_BACKUPS_ENABLED=False` por defecto. Active solo después de validar almacenamiento, cola Celery, política de retención y restauración.

## QA empresarial

- `VINOVA_QA_EXECUTION_ENABLED=False`: bloquea ejecuciones desde panel y API.
- `VINOVA_QA_AUTOMATED_ENABLED=False`: bloquea programación automática.

QA usa infraestructura y base aisladas; nunca debe apuntar a la base empresarial.

## SRI

`VINOVA_MODULE_SRI_ENABLED=False` por defecto. OFF cierra navegación, vistas y
API. ON requiere además activación explícita por empresa y `sri.manage` global.
F20 reserva secuencias y genera XML local; F21 permite validarlo sin red contra
el XSD oficial configurado. No firma XAdES, transmite, autoriza ni produce RIDE.
Producción permanece bloqueada. Consulte
[Configurar SRI](CONFIGURAR-SRI-VINOVA.md).

## Catálogo público de repuestos

`VINOVA_PUBLIC_PARTS_CATALOG_ENABLED=True` controla navegación y URL pública.
La proyección no expone costes, cantidades exactas ni movimientos internos.

## Proveedores de notificaciones

Correo y WhatsApp se entregan con sus proveedores en `disabled` por defecto.
El proveedor `memory` solo se admite bajo configuración de QA explícita. Una
aceptación del proveedor no equivale a entrega confirmada. SMTP fue verificado
solo contra Mailpit local; Meta WhatsApp conserva pruebas contractuales sin
credenciales, tráfico ni costes reales.

Todo cambio de flags debe probarse primero en staging y acompañarse de `docker compose exec web python manage.py check`.
