# Data model map — web_carros/ ↔ VINOVA PRO (Django)

> R01. Equivalencias de entidades entre el proyecto original (SQLite crudo) y el modelo Django actual.
> Referencia: `docs/vinova-redesign/reference-inventory.md` §3.

## Tabla de equivalencias

| Entidad original (tabla) | Equivalente Django | Archivo | Notas de adaptación |
|---|---|---|---|
| `usuarios` | `accounts.User` (AbstractUser) | `apps/accounts/models.py` | Cédula no existe como campo único: pasar a `customers.Customer.identification_*` separado de la cuenta (AGENTS §12) |
| `usuarios.rol` (texto ADMIN/TRABAJADOR/USUARIO) | `Role` + `UserRole` + `PermissionCode` | `apps/accounts/models.py` | Sistema por código de permiso + alcance de sucursal: conservar |
| `usuarios.foto_perfil` (URL Cloudinary) | sin equivalente | — | R04: ImageField/URL + adaptador de storage |
| `usuarios.notificar_*` (5 flags) | sin equivalente | — | R11: modelo de preferencias de notificación |
| `usuarios.reset_token_hash/expira` | mecanismo de reset de Django | `apps/accounts/` | Verificar un solo uso y expiración (F02) |
| `clientes` (= usuarios rol USUARIO) | `customers.Customer` | `apps/customers/models.py` | Separar cuenta de autenticación de expediente (modelo ya separado) |
| `usuarios.cedula` (texto, sin UNIQUE) | `Customer.identification_number` + constraint parcial | `apps/customers/models.py:54-60` | Falta validador EC (F09) y dedupe difusa (F10) |
| `vehiculos` | `vehicles.Vehicle` (+ `VehicleBrand`, `VehicleModel`) | `apps/vehicles/models.py` | Original sin VIN; Django con `vin` único e `internal_code` |
| `vehiculos.imagen` (archivo único) | `VehicleMedia` / `VehicleResource` | `apps/vehicles/models.py:45-203` | Multimodal: conservar |
| `vehiculos.preview_sistemas_json`, `modelo_3d*` | sin equivalente | — | 3D es módulo opcional; evaluar en R02 |
| `vehiculo_modelos` | `VehicleModel` | `apps/vehicles/models.py` | El original deduplica identidad para manuales/3D |
| `usuarios_vehiculos` (garaje) | sin equivalente | — | R06: vínculo cliente↔vehículo con km inicial |
| `codigos_vehiculo` (códigos de canje) | sin equivalente | — | R06: modelo con códigos aleatorios, revocación, 1 por vehículo |
| `canjes_reversados` (snapshot) | sin equivalente | — | R06: tabla de reversa/auditoría |
| `mantenimientos` | `post_sales.ServiceOrder` (+Line, History) | `apps/post_sales/models.py` | Faltan: recepción, kilometraje, diagnóstico, reglas km/meses (R08) |
| `facturas_vehiculo` | `invoices.InvoiceRecord` (+Line, Sequence, StatusHistory) | `apps/invoices/models.py` | Django ya usa Decimal e impuestos por línea; falta generación de PDF (R10) |
| `factura_articulos` | `invoices.InvoiceLine` | `apps/invoices/models.py:123-159` | Vinculación a artículo → `inventory.InventoryItem` |
| `manuales_vehiculo` / `manuales_modelo` | `documents.PrivateDocument` / `ReusableAsset` (tipo manual) | `apps/documents/models.py` | Falta publicación por modelo y descarga al cliente (R09) |
| `articulos` | `inventory.InventoryItem` | `apps/inventory/models.py` | `codigo_articulo` ↔ `sku` único |
| `articulo_movimientos` | `inventory.StockMovement` | `apps/inventory/models.py` | Conserva stock_anterior/nuevo |
| `articulo_stock_establecimiento` | `inventory.BranchStock` | `apps/inventory/models.py` | UNIQUE(artículo, sucursal) equivalente |
| `establecimientos` | `branches.Branch` | `apps/branches/models.py` | Falta `lat`/`lng`, `servicios` JSON e `imagen` (R12/R13) |
| `notificaciones_usuario` | `notifications.NotificationMessage` + `NotificationRecipient` | `apps/notifications/models.py` | Falta "marcar todas" y preferencias (R11) |
| `auditoria_acciones` | `audit.AuditLog` (hash encadenado) | `apps/audit/models.py` | Django es más estricto: conservar |
| `mensajes_contacto` | flujo de contacto público / `leads` | `apps/leads/`, `apps/dashboard/` | Revisar en R13 |
| `schema_migrations` (runner manual) | migraciones Django | `apps/*/migrations/` | 45 archivos; conservar flujo hacia adelante |

## Entidades del original sin equivalente (brechas a construir)

1. Garaje del cliente (`usuarios_vehiculos`) + códigos de vinculación — R06.
2. Preferencias de notificación por categoría — R11.
3. Reglas/estados de programación de mantenimiento — R08.
4. Coordenadas de sucursales (lat/lng/pin) — R12.
5. Fotografía de perfil — R04.
6. Snapshot de reversa de canje — R06.

## Entidades de Django sin equivalente (conservar, no eliminar)

`analytics`, `api`, `continuity`, `help_center`, `imports`, `leads`, `privacy`, `quality`, `reports`, `sales`, `security_center`, `sri_integration`, `enterprise` — capacidades superiores al original; ninguna debe perderse por el rediseño.
