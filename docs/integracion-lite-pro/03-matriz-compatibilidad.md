# Matriz de compatibilidad LITE → PRO

Fecha de corte: 2026-10-09. Estados: **COMPLETO**, **PARCIAL**, **AUSENTE**, **INCOMPATIBLE**, **SUPERADO**. “COMPLETO” significa que existe un flujo equivalente utilizable, no solo un modelo o template. La evidencia PRO incluye el árbol actual sin commit; véase la nota de integración al final.

| Funcionalidad | Archivos LITE | Archivos PRO | Estado | Diferencias verificadas | Acción propuesta | Prioridad |
|---|---|---|---|---|---|---|
| Login usuario/correo | `routes/public_auth.py:98-167`, `core.py:1982-2036` | `accounts/backends.py`, `accounts/views.py:35-54`, `security_center/rate_limit.py` | SUPERADO | PRO usa caché compartida, bloqueo de cuenta, 2FA y política de seguridad. | Conservar; redirigir cliente al portal. | P0 |
| Registro público | `routes/public_auth.py:351-446` | Sin URL/vista; alta solo en `accounts/views.py:140-163` | AUSENTE | PRO obliga a alta administrativa. | Registro configurable o invitación, con conciliación Customer y rol cliente. | P0 |
| Recuperación de contraseña | `routes/public_auth.py:170-349` | Sin `PasswordResetView`; login indica contactar administrador | AUSENTE | PRO solo tiene cambio autenticado y reset administrativo. | Implementar reset Django con token de un uso y correo. | P0 |
| Cambio de contraseña, 2FA y sesiones | No hay cambio autenticado; sesión Flask básica | `security_center/urls.py:9-16`, `views.py:206-244` | SUPERADO | PRO agrega controles no presentes en LITE. | Reutilizar en configuración del portal. | P1 |
| Roles y permisos | `core.py:1836-1909` | `accounts/models.py`, `permissions.py`, `scopes.py` | SUPERADO | PRO usa permisos por código, vigencia y sucursal. | `portal.access` como puerta; ownership adicional en cada selector. | P0 |
| Cuenta ↔ expediente cliente | `usuarios` reúne identidad y cuenta | `Customer.account`, `link_customer_account()` | PARCIAL | Separación correcta, pero vincular no garantiza rol/permiso cliente y acepta cualquier usuario activo. | Servicio único de alta/vinculación con validación de tipo y auditoría. | P0 |
| Validación cédula/RUC | `core.py:1072-1179` | `common/validators.py`, `customers/identification.py` | SUPERADO | PRO aplica modelo/form/servicio y dedupe. | Reutilizar; no editar identificación desde portal. | P1 |
| Dashboard cliente | `routes/perfil.py:9-361`, `templates/profile.html:158-370` | `accounts/profile.html`, sin `apps/portal` | AUSENTE | Perfil PRO solo muestra cuenta/avatar/seguridad. | Crear shell y dashboard de portal. | P0 |
| Resumen y actividad reciente | `profile.html:166-365` | Datos dispersos en vehicles/post_sales/invoices/notifications | AUSENTE | No hay agregador por Customer. | Selector de resumen con límites y consultas optimizadas. | P1 |
| Mis vehículos | `perfil.py:11-75`, `profile.html:374-452` | `CustomerVehicle`, sin vista cliente | PARCIAL | Modelo y vínculo existen; interfaz privada no. | Lista de vínculos activos con ownership por `customer_profile`. | P0 |
| Detalle privado de vehículo | `profile.html:1100-1297` | Ficha pública `vehicles/views.py:155-228`; detalle Staff separado | AUSENTE | Ninguna vista combina datos privados propios. | Vista portal con pestañas resumen, servicios y documentos. | P1 |
| Código VNV y canje | `core.py:1687`, `perfil.py:982-1174` | `VehicleLinkCode`, `redeem_link_code()`, `/vehicles/canjear/` | PARCIAL | Servicio PRO es más seguro; página aislada y GET no valida `portal.access`. | Integrar al garaje, validar permiso en dispatch y añadir restricción DB de dueño activo. | P0 |
| Revocar/desvincular/transferir | `admin.py:1243-1469` | `vehicles/services.py:367-535`, vistas Staff | SUPERADO | PRO conserva historial y snapshots. | Estabilizar cambios locales y cubrir autorización/race en PostgreSQL. | P0 |
| Catálogo público de vehículos | `routes/catalogo.py:20-407` | `vehicles/views.py:37-129`, `selectors.py` | COMPLETO | PRO tiene modelo rico, slug, medios y analítica. | Conservar; añadir enlace al garaje cuando autentique. | P2 |
| Imágenes/3D del vehículo | `core.py:1702-1769`, preview catálogo | `VehicleResource`, `VehicleMedia`, `VehiclePartSpecification` | SUPERADO | PRO separa recursos, medios, visibilidad y especificaciones. | Reutilizar; no duplicar assets en portal. | P2 |
| Historial de mantenimiento | `perfil.py:82-154`, `profile.html:516-604` | `ServiceOrder` y `ServiceOrderHistory`, solo Staff | PARCIAL | Modelo empresarial mejor; no se proyecta al cliente. | Selector por Customer y unidad autorizada; excluir/categorizar canceladas. | P1 |
| Próximos servicios | `core.py:1235-1327`, `perfil.py:156-186` | `ServiceOrder.scheduled_at`; sin recomendación próxima | PARCIAL | LITE calcula automáticamente; requisito actual prohíbe reintroducir recordatorios automáticos. | Mostrar citas y próxima recomendación explícita de personal, sin scheduler ni avisos automáticos. | P1 |
| Registro/recepción por personal | `perfil.py:532-906` | `post_sales/forms.py`, `services.py`, `views.py` | PARCIAL | PRO tiene orden y líneas, pero no km recepción/entrega ni diagnóstico estructurado. | Extender `ServiceOrder`; conservar módulo opcional. | P1 |
| Anulación/cancelación de servicio | `perfil.py:909-969` | transición a `CANCELLED`, `ServiceOrderHistory` | PARCIAL | PRO audita estado, pero no motivo/campos de cancelación explícitos. | Añadir `cancelled_by/at/reason` o snapshot contractual. | P1 |
| Manuales del vehículo/modelo | `manuales_modelo`, `admin.py:2086-2171` | `VehicleResource`, `VehicleMedia`, `ReusableAsset` | PARCIAL | Recursos existen; no hay asignación automática por modelo ni portal. | Reutilizar `VehicleResource`; asociación reutilizable y publicación controlada. | P1 |
| Descarga segura de documentos | Facturas privadas seguras; manuales públicos | `PrivateDocumentDownloadView`, `PrivateMediaStorage` | SUPERADO para Staff / PARCIAL cliente | PRO protege archivos, pero exige permiso Staff y no ownership cliente. | Extraer servicio de streaming y crear endpoint portal con ownership. | P0 |
| Documentos del cliente | Implícitos en manuales/facturas | `PrivateDocument.customer/vehicle/sale` | PARCIAL | Modelo completo; no hay biblioteca cliente. | Listado/detalle por Customer, vehículo activo, estado y confidencialidad. | P1 |
| Facturas, líneas y estados | `facturas_vehiculo`, `factura_articulos` | `InvoiceRecord`, `InvoiceLine`, pagos e historial | SUPERADO | PRO usa Decimal, secuencia única y lifecycle consistente. | Reutilizar sin copiar cálculo LITE. | P1 |
| Facturas en portal | `perfil.py:230-255`, `profile.html:706-747` | Sin vista cliente | AUSENTE | Datos existen pero solo Staff. | Lista/detalle por `invoice.customer=customer`; estados autorizados. | P1 |
| PDF de factura | `services/facturas.py:30-240` | `InvoicePrintView` HTML | AUSENTE | PRO no genera ni guarda PDF. | Generar artefacto privado al emitir; enlazar `PrivateDocument`. | P2 |
| Descarga de factura propia | `routes/facturas.py:439-472` | Descarga de `PrivateDocument` solo Staff | PARCIAL | Falta ownership cliente. | Endpoint portal común con documento enlazado y `no-store`. | P1 |
| Bandeja cliente | `perfil.py:364-459`, `services/notificaciones.py` | `NotificationRecipient`, inbox solo por `user` | PARCIAL | Destinatario `customer` existe, pero no se resuelve a `Customer.account`. | Selectores/vistas portal que unan recipient customer y user propio. | P1 |
| Leer/archivar notificación | Rutas de perfil con `usuario_id` | `mark_recipient_read()`, `archive_recipient()` | PARCIAL | Operaciones existen en interfaz interna. | Reusar servicios con selector de ownership del portal. | P1 |
| Marcar todas leídas | `perfil.py:398-425` | Sin endpoint masivo | AUSENTE | — | Servicio bulk limitado al destinatario actual, POST/CSRF/auditoría. | P2 |
| Preferencias de notificación | `perfil.py:462-517` | Sin modelo | AUSENTE | LITE incluye un flag de recordatorios descartado. | Modelo OneToOne por Customer; omitir recordatorios automáticos. | P2 |
| Eventos de negocio | Correos al registrar/canjear/facturar | Plantillas/campañas sin triggers de portal | PARCIAL | PRO tiene infraestructura pero no eventos transaccionales conectados. | Eventos post-commit para canje, documento, factura y estado de orden; sin recordatorio automático. | P2 |
| Avatar local | LITE depende de Cloudinary | `User.avatar`, vistas y validadores | SUPERADO | PRO soporta local seguro, reemplazo y borrado. | Mantener como fallback obligatorio. | P1 |
| Avatar Cloudinary | `perfil.py:1177-1243`, SDK fijado | `cloudinary_avatar.py`, `storage.py` | PARCIAL | Código soporta CRUD, pero SDK no está en requirements ni variables en ejemplos; solo mocks. | Empaquetar, documentar y validar en staging con cuenta del proyecto. | P2 |
| Edición de datos de perfil | LITE muestra datos; edita foto y preferencias | Sin formulario Customer propio | AUSENTE | El encargo exige edición segura. | Permitir contacto/dirección; bloquear identidad y campos internos. | P2 |
| Configuración de cuenta | Toggles visuales + logout | Seguridad, 2FA, sesiones y avatar | SUPERADO/PARCIAL | PRO tiene seguridad real; falta preferencias cliente y shell coherente. | Unificar en configuración del portal. | P2 |
| Búsqueda local en garaje | `script1.js:120-139` | Sin garaje | AUSENTE | — | Filtro accesible server/client; paginar si crece. | P3 |
| Búsqueda Staff cliente/vehículo | AJAX LITE sin sucursal | `common/search.py`, selectors de customers/vehicles | SUPERADO | PRO añade filtros, límites, paginación y scoping. | Reutilizar para soporte; no exponer al cliente. | P2 |
| Inventario y stock por sucursal | `routes/articulos.py` | `apps/inventory/` | SUPERADO | PRO tiene modelos y permisos empresariales. | No mezclar con portal propietario salvo catálogo público futuro. | P3 |
| Catálogo público de repuestos | `/articulos` | `InventoryItem.is_public`, sin vista pública | PARCIAL | Base de datos existe, experiencia pública no. | Fase separada posterior al portal; no bloquear integración. | P3 |
| Directorio y mapa de sedes | `routes/instituciones.py`, MapTiler | `Branch`, home parcial | PARCIAL | Branch carece de coordenadas/horarios/servicios; sin mapa. | Integración pública posterior y opcional. | P3 |
| Contacto público | `public_auth.py:8-95` | `leads/PublicLeadRequestView` | SUPERADO | PRO integra el contacto al CRM y rate limit. | Conservar. | P3 |
| Correo transaccional | SMTP propio con modo simulado | Backend Django SMTP | COMPLETO | PRO carece aún de reset público y plantillas cliente específicas. | Reutilizar backend; añadir eventos de portal. | P1 |
| Storage privado local | `private/facturas` | `PrivateMediaStorage` | COMPLETO | PRO generaliza a documentos privados. | Mantener y compartir servicio de descarga. | P0 |
| Storage privado externo | No existe | Variables S3 y paquetes prod, sin backend conectado | INCOMPATIBLE | Declaración y ejecución no coinciden. | Implementar adaptador privado explícito; no usar Cloudinary para documentos confidenciales. | P2 |
| Auditoría | `auditoria_acciones` best-effort | `AuditLog` con snapshots/hash | SUPERADO | — | Registrar todas las acciones nuevas del portal. | P0 |
| Módulos deshabilitables | Monolítico | Solo `post_sales` por setting | PARCIAL | No hay catálogo general persistido. | El portal debe degradar por capacidades; no crear multi-tenancy. | P1 |
| UI responsive y CSS | CSS por página, varios monolitos | `static/css/ui/` modular | SUPERADO | PRO ya tiene diseño formal; el perfil actual tiene bug de bloque title. | Crear CSS por shell/componente/sección y reparar plantilla. | P1 |
| SRI | LITE no lo implementa de forma válida | `apps/sri_integration/` | INCOMPATIBLE con alcance | El encargo excluye reintroducirlo. | No tocar ni conectar desde esta integración. | Fuera |
| Recordatorios automáticos de mantenimiento | Flag y cálculo en LITE, sin scheduler real | No existen | INCOMPATIBLE con alcance | Fueron descartados expresamente. | No implementar scheduler, Celery beat ni campañas automáticas de recordatorio. | Fuera |

## Reglas de negocio que cambian

- **Identidad:** en PRO `User` autentica y `Customer` es el expediente; nunca fusionarlos ni usar cédula como credencial.
- **Propiedad:** el acceso nace de `Customer.account` + `CustomerVehicle.is_active`; un permiso de portal sin ownership no autoriza datos.
- **Servicios:** `ServiceOrder` sustituye `mantenimientos`; no crear un segundo modelo histórico.
- **Facturas:** `InvoiceRecord` sustituye `facturas_vehiculo`; no portar floats, número editable ni estados inconsistentes.
- **Documentos:** `PrivateDocument` es la fuente para archivos confidenciales; una URL de media no es autorización.
- **Notificaciones:** `NotificationRecipient` es la fuente; se añade resolución Customer→account, no una tabla paralela.
- **Sucursales:** los procesos Staff conservan scoping; el cliente solo ve la sede asociada a sus registros, nunca datos internos de otras sedes.
- **Módulos:** `post_sales` OFF debe ocultar historial/servicios con estado vacío informativo o 404 según ruta; nunca romper el resto del portal.

## Nota sobre el estado Git

Las filas de garaje/canje describen código presente pero aún no confirmado: `apps/vehicles/models.py`, `services.py`, `views.py`, `apps/customers/models.py` y migraciones `accounts.0004`, `customers.0003`, `vehicles.0006`. La primera fase de implementación debe convertir ese trabajo en una base estable antes de depender de él.
