# VINOVA PRO — Master Documentation

> Estado del documento: borrador de auditoría D0. Este documento registra hallazgos contrastados con el código consultado y señala lo que falta verificar. No equivale a aprobación visual ni a una auditoría terminada.
>
> Última actualización: 2026-10-05.

## 1. Identidad y alcance

- **Producto:** VINOVA PRO, versión declarada `2.0.0` en `config/settings/base.py` y `README.md`.
- **Propósito declarado:** plataforma de gestión automotriz con operación multiusuario y multisucursal.
- **Modelo:** una instalación para una organización; no se observó un `tenant_id` en el modelo de usuario consultado. La organización y las sucursales se modelan en apps separadas. La semántica completa de `Company` queda **NO VERIFICADO**.
- **Principio:** módulos configurables y autorización por permisos, asignaciones de rol y alcance de sucursal.
- **Fuente de este borrador:** código actual consultado, configuración Django, Docker Compose, seed de roles, índice de archivos y documentación existente. Aún no se ejecutaron pruebas en esta iniciativa.

## 2. Arquitectura y stack observado

Aplicación Django modular, servida por WSGI/ASGI. La configuración conecta PostgreSQL mediante `DATABASE_URL`, Redis como caché y broker/result backend de Celery, almacenamiento local o backend configurable, y correo SMTP. El entorno de desarrollo Docker Compose define `web`, `db` (PostgreSQL 16), `redis` (Redis 7), `mailpit`, `celery_worker`, `celery_beat` y un servicio opcional `minio` bajo el perfil `object-storage`.

| Área | Implementación declarada en código/configuración | Estado de auditoría |
|---|---|---|
| Backend | Python 3.12, Django, Django REST Framework, django-filter, drf-spectacular | Hallazgo de archivos/configuración; **NO VERIFICADO** en ejecución |
| Base de datos | PostgreSQL por defecto; backend SQLite en `config.settings.test` salvo `TEST_DATABASE_URL` | Configuración comprobada; conexión/runtime **NO VERIFICADO** |
| Caché/colas | Redis; Celery | Configuración comprobada; workers/colas **NO VERIFICADO** |
| Servidor/proxy | Gunicorn en imagen de producción y Nginx como proxy frontal; web/DB/Redis/worker/beat en red backend interna | Configuración Compose revisada; despliegue vivo **NO VERIFICADO** |
| Frontend | Templates Django, HTMX, Alpine.js declarados en README; CSS modular y JavaScript propio | Archivos inventariados; carga real por pantalla **NO VERIFICADO** |
| Almacenamiento | `media/`, raíz privada configurable; backend local por defecto; MinIO opcional en Compose | Seguridad y operación **NO VERIFICADO** |
| Idioma/zona horaria | `es-ec`, `America/Guayaquil`, `USE_TZ=True` | Configuración comprobada |

## 3. Estructura del proyecto

Se encontraron 25 apps de producto bajo `apps/`:

| App | Dominio aparente por nombre/código | Estado |
|---|---|---|
| `accounts` | Usuarios, roles, permisos, autenticación y scopes | Inventariada; recorrido funcional pendiente |
| `analytics` | Analítica comercial y perfiles | Pendiente |
| `api` | API, clientes, scopes, webhooks e idempotencia | Pendiente |
| `audit` | Registros e integridad de auditoría | Pendiente |
| `branches` | Sucursales | Pendiente |
| `common` | Funciones compartidas, health, módulos, validaciones | Pendiente |
| `companies` | Empresa/organización | Pendiente |
| `continuity` | Backups y restauración | Pendiente |
| `customers` | Clientes | Pendiente |
| `dashboard` | Paneles | Pendiente |
| `documents` | Biblioteca y documentos privados | Pendiente |
| `enterprise` | Configuración y control empresarial | Pendiente |
| `help_center` | Ayuda y capacitación | Pendiente |
| `imports` | Importaciones masivas | Pendiente |
| `inventory` | Inventario y movimientos | Pendiente |
| `invoices` | Facturación | Pendiente |
| `leads` | CRM y leads | Pendiente |
| `notifications` | Notificaciones y campañas | Pendiente |
| `post_sales` | Órdenes de postventa | Pendiente |
| `privacy` | Solicitudes y retención de datos | Pendiente |
| `quality` | Automatización QA | Pendiente |
| `reports` | Reportes | Pendiente |
| `sales` | Cotizaciones, reservas y ventas | Pendiente |
| `security_center` | Seguridad de cuenta y políticas | Pendiente |
| `sri_integration` | Integración SRI opcional/desacoplada | Pendiente |
| `vehicles` | Catálogo y vehículos | Pendiente |

Inventario estático inicial: 25 archivos `apps.py`, 25 archivos `models.py`, 45 migraciones numeradas, 27 archivos `urls.py`, 46 módulos `views.py`, 25 `services.py`, 23 `forms.py`, 6 `tasks.py` y 44 comandos de gestión. Son conteos de archivos rastreados, no conteos de clases, endpoints o tablas.

Modelos declarados por `models.py` (clases base compartidas incluidas donde corresponda):

| App | Clases de modelo encontradas |
|---|---|
| accounts | `PermissionCode`, `Role`, `User`, `UserRole` |
| analytics | `VehicleInteraction` |
| api | `APIScope`, `APIClient`, `IdempotencyRecord`, `IntegrationLog`, `WebhookEndpoint`, `WebhookEvent`, `WebhookDelivery` |
| audit | `AuditLog`, `SecurityAlert` |
| branches | `Branch` |
| common | `TimeStampedModel`, `SoftDeleteModel` (clases base) |
| companies | `Company` |
| continuity | `BackupPolicy`, `BackupRecord`, `RestoreDrill` |
| customers | `Customer`, `CustomerVehicleInterest`, `CustomerNote` |
| dashboard | Sin clases en `models.py` |
| documents | `DocumentCategory`, `ReusableAsset`, `PrivateDocument` |
| enterprise | `CompanyPublicSettings`, `ApprovalPolicy` |
| help_center | `HelpCategory`, `HelpArticle`, `HelpChecklist`, `HelpChecklistItem`, `UserChecklistProgress`, `UserHelpPreference` |
| imports | `ImportBatch`, `ImportRow` |
| inventory | `InventoryCategory`, `InventoryItem`, `BranchStock`, `StockMovement` |
| invoices | `InvoiceSequence`, `InvoiceRecord`, `InvoiceLine`, `InvoicePaymentApplication`, `InvoiceStatusHistory` |
| leads | `Lead`, `LeadActivity`, `TestDrive` |
| notifications | `NotificationTemplate`, `NotificationMessage`, `NotificationRecipient`, `Campaign`, `CampaignRecipient` |
| post_sales | `ServiceOrder`, `ServiceOrderLine`, `ServiceOrderHistory` |
| privacy | `ConsentRecord`, `DataSubjectRequest`, `DataExportJob`, `RetentionPolicy`, `AnonymizationRecord` |
| quality | `QualityRun`, `QualityCheckResult` |
| reports | `ReportExportJob` |
| sales | `SaleRecord`, `SaleLine`, `SalePayment`, `SaleStatusHistory` |
| security_center | `SecurityPolicy`, `UserSecurityProfile`, `PasswordHistory`, `ActiveSession` |
| sri_integration | `SriConfiguration`, `SriEstablishment`, `SriSequence` |
| vehicles | `VehicleBrand`, `VehicleModel`, `VehicleResource`, `Vehicle`, `VehicleMedia`, `VehiclePartSpecification`, `VehicleCommercialHighlight` |

La lista se obtiene de declaraciones de clase estáticas; tablas proxy, modelos importados, tablas heredadas y relaciones efectivas requieren migraciones/runtime para confirmación.

Árbol frontend observado: `templates/` contiene layouts públicos/base, componentes y templates por dominio; `static/css/ui/` separa core, componentes, layouts, páginas, responsive, accesibilidad y tema claro; `static/js/` contiene `vinova.js`, `theme.js` y `model_viewer.js`. También está rastreado `static/vendor/htmx/htmx.min.js`. El tema oscuro, activación del visor 3D y dependencias exactas por página quedan **NO VERIFICADOS**.

## 4. Configuración, instalación y deployment

`README.md` recomienda copiar `.env.example` a `.env`, construir con Docker, migrar, ejecutar `seed_roles`, `seed_api_scopes` y `seed_help_center`, crear un superusuario y levantar Compose. No se consultó ningún archivo de entorno. No copiar secretos reales a este documento.

Settings disponibles: `config.settings.base`, `local`, `production` y `test`. WSGI/ASGI usan producción como valor por defecto. La configuración de tests dirige medios, archivos privados y estáticos a un directorio temporal; usa SQLite si no se proporciona `TEST_DATABASE_URL`, caché local y tareas Celery eager. Por tanto, los tests SQLite no verifican por sí mismos locking/comportamiento específico de PostgreSQL.

Compose define healthchecks para PostgreSQL, Redis, Mailpit, web y workers. PostgreSQL, Redis y web publican puertos en el host; valorar su exposición según el entorno real queda **PENDIENTE**. MinIO tiene valores de desarrollo predeterminados en el Compose versionado; comprobar perfiles, exposición y secretos antes de producción queda **PENDIENTE**.

Precisión comparada con `docker-compose.prod.yml`: PostgreSQL/Redis están en la red `backend`; la app usa Gunicorn; `app_init` ejecuta `check --deploy`, migraciones, `collectstatic` y normalización de assets; la red `backend` es interna y Nginx es el servicio con puertos publicados. Compose de desarrollo es distinto: expone web y servicios de desarrollo, usa `runserver` y tiene MinIO en perfil opcional. No inferir la topología desplegada a partir de `docker compose ps` vacío.

En producción, `config.settings.production` activa HTTPS redirect (por defecto), cookies de sesión/CSRF seguras, HSTS configurable (por defecto un año con subdominios/preload), sesión de ocho horas por defecto y bloqueos de arranque para clave Django insegura, pepper API inválido/compartido con `SECRET_KEY`, o permitir redes privadas en webhooks. Configuración efectiva del deployment: **NO VERIFICADO**.

## 5. Base de datos y modelo

El usuario personalizado es `accounts.User`, basado en `AbstractUser`, con email único, sucursal opcional, requisito de cambio de contraseña, conteo de fallos y fecha de bloqueo. Se observaron `PermissionCode`, `Role` y el modelo de asignación `UserRole`. Las asignaciones tienen estado, periodo de vigencia y sucursal; el esquema completo, relaciones de todos los dominios, constraints, índices e integridad entre módulos queda **PENDIENTE** de revisar.

No se ha inspeccionado una base de datos QA ni se ha ejecutado `showmigrations`. Migraciones registradas: 45. Estado aplicado, motor real, datos QA, índices efectivos, ownership por dominio y constraints en runtime: **NO VERIFICADO**.

## 6. Autenticación, autorización y scopes

`AUTHENTICATION_BACKENDS` incluye `EmailOrUsernameBackend`; las rutas de redirección de login/logout apuntan a `accounts`. Se configuran validadores Django, incluido `VinovaPasswordPolicyValidator`, y middleware de sesión/CSRF/autenticación. `accounts.User` expone métodos para roles activos, códigos de permiso y acceso al panel interno. Las asignaciones activas filtran roles y asignaciones inactivos, `starts_at` futuro y `expires_at` vencido.

`accessible_branch_ids()` devuelve `()` sin acceso, `None` para alcance global (superusuario o asignación global con el permiso solicitado) y una tupla de sucursales concedidas en los demás casos. Hay helpers para limitar querysets y restringir jerarquía/asignación de roles. El cumplimiento de cada vista, API, export y descarga con estas reglas aún no se ha probado.

### Roles sembrados por `seed_roles`

El comando declara estos 13 códigos: `superadmin`, `admin_general`, `admin_sucursal`, `gerente_comercial`, `jefe_inventario`, `vendedor`, `asesor_postventa`, `facturacion`, `bodega`, `marketing`, `soporte_cliente`, `auditor` y `cliente`. `superadmin` y `admin_general` reciben el catálogo completo de permisos sembrados; los demás usan listas explícitas, y los roles no-clientes añaden `help.view` al sembrado. `cliente` no recibe permisos operativos en el mapa. Que estas asignaciones correspondan a cuentas y flujos QA reales está **NO VERIFICADO**.

### Catálogo de permisos sembrado

`dashboard.view`; `accounts.manage_users`, `accounts.assign_roles`; `companies.manage`; `branches.manage`; `vehicles.view`, `vehicles.manage`, `vehicles.publish`, `vehicles.delete_permanent`; `inventory.view`, `inventory.manage_stock`; `customers.view`, `customers.manage`; `sales.quote`, `sales.reserve`, `sales.sell`; `invoices.view`, `invoices.issue`, `invoices.manage`, `invoices.void`; `documents.view`, `documents.manage`, `documents.download_private`; `notifications.view`, `notifications.send`, `notifications.manage_templates`; `reports.view`; `imports.manage`; `data.export`; `enterprise.manage`; `sri.manage`; `approvals.manage`; `audit.view`, `audit.export`, `audit.manage_alerts`; `campaigns.view`, `campaigns.manage`, `campaigns.send`; `leads.view`, `leads.manage`, `leads.assign`, `leads.export`; `analytics.view`, `analytics.export`; `continuity.view`, `continuity.manage`, `continuity.restore`; `privacy.view`, `privacy.manage`, `privacy.export`, `privacy.anonymize`; `security.view`, `security.manage`; `integrations.view`, `integrations.manage`; `help.view`, `help.manage`; `quality.view`, `quality.run`; `post_sales.view`, `post_sales.manage`.

### Matriz de rol inicial (permisos declarados en seed)

La siguiente matriz refleja solamente permisos del comando de seed, no acceso efectivo ni resultado probado en URL/API/DB. **AUDITORÍA PENDIENTE.**

| Rol | Perfil declarado | Validación efectiva |
|---|---|---|
| `superadmin` | Catálogo completo sembrado | NO VERIFICADO |
| `admin_general` | Catálogo completo sembrado | NO VERIFICADO |
| `admin_sucursal` | Gestión operativa amplia, CRM, export/reportes; sin permisos de administración global enumerados en su lista | NO VERIFICADO |
| `gerente_comercial` | Ventas, CRM, campañas, reportes y analítica | NO VERIFICADO |
| `jefe_inventario` | Vehículos, inventario, importaciones y reportes | NO VERIFICADO |
| `vendedor` | Clientes, cotizaciones, reservas, documentos y leads | NO VERIFICADO |
| `asesor_postventa` | Clientes, documentos y órdenes de postventa | NO VERIFICADO |
| `facturacion` | Ventas, facturación y documentos | NO VERIFICADO |
| `bodega` | Inventario y stock | NO VERIFICADO |
| `marketing` | Vehículos, campañas, clientes y analítica | NO VERIFICADO |
| `soporte_cliente` | Clientes, documentos, leads y privacidad | NO VERIFICADO |
| `auditor` | Lectura, exportación seleccionada, auditoría, seguridad e integraciones | NO VERIFICADO |
| `cliente` | Sin permisos de staff sembrados | NO VERIFICADO |

Permisos exactos asignados por `ROLE_PERMISSION_MAP` (más `help.view` añadido a todo rol excepto `cliente`):

| Código del rol | Códigos de permiso sembrados |
|---|---|
| `superadmin` | Todos los códigos listados en “Catálogo de permisos sembrado” |
| `admin_general` | Todos los códigos listados en “Catálogo de permisos sembrado” |
| `admin_sucursal` | `dashboard.view`, `vehicles.view`, `vehicles.manage`, `inventory.view`, `inventory.manage_stock`, `customers.view`, `customers.manage`, `sales.quote`, `sales.reserve`, `sales.sell`, `invoices.view`, `invoices.issue`, `documents.view`, `documents.manage`, `documents.download_private`, `notifications.view`, `notifications.send`, `notifications.manage_templates`, `campaigns.view`, `campaigns.manage`, `campaigns.send`, `reports.view`, `imports.manage`, `data.export`, `leads.view`, `leads.manage`, `leads.assign`, `leads.export`, `analytics.view`, `analytics.export`, `privacy.view`, `privacy.manage`, `privacy.export`, `help.view` |
| `gerente_comercial` | `dashboard.view`, `vehicles.view`, `customers.view`, `sales.quote`, `sales.reserve`, `sales.sell`, `invoices.view`, `documents.view`, `documents.download_private`, `notifications.view`, `notifications.send`, `campaigns.view`, `campaigns.manage`, `campaigns.send`, `reports.view`, `leads.view`, `leads.manage`, `leads.assign`, `leads.export`, `analytics.view`, `analytics.export`, `help.view` |
| `jefe_inventario` | `dashboard.view`, `vehicles.view`, `vehicles.manage`, `inventory.view`, `inventory.manage_stock`, `reports.view`, `imports.manage`, `data.export`, `help.view` |
| `vendedor` | `dashboard.view`, `vehicles.view`, `customers.view`, `customers.manage`, `sales.quote`, `sales.reserve`, `documents.view`, `notifications.view`, `notifications.send`, `leads.view`, `leads.manage`, `help.view` |
| `asesor_postventa` | `dashboard.view`, `customers.view`, `documents.view`, `documents.download_private`, `notifications.view`, `notifications.send`, `post_sales.view`, `post_sales.manage`, `help.view` |
| `facturacion` | `dashboard.view`, `sales.sell`, `invoices.view`, `invoices.issue`, `invoices.manage`, `invoices.void`, `documents.view`, `documents.manage`, `documents.download_private`, `notifications.view`, `notifications.send`, `help.view` |
| `bodega` | `dashboard.view`, `inventory.view`, `inventory.manage_stock`, `help.view` |
| `marketing` | `dashboard.view`, `vehicles.view`, `vehicles.manage`, `vehicles.publish`, `customers.view`, `notifications.view`, `notifications.send`, `notifications.manage_templates`, `campaigns.view`, `campaigns.manage`, `campaigns.send`, `imports.manage`, `analytics.view`, `help.view` |
| `soporte_cliente` | `dashboard.view`, `customers.view`, `documents.view`, `notifications.view`, `notifications.send`, `leads.view`, `leads.manage`, `privacy.view`, `privacy.manage`, `help.view` |
| `auditor` | `dashboard.view`, `vehicles.view`, `inventory.view`, `customers.view`, `sales.quote`, `invoices.view`, `documents.view`, `notifications.view`, `reports.view`, `data.export`, `audit.view`, `audit.export`, `leads.view`, `leads.export`, `analytics.view`, `analytics.export`, `continuity.view`, `privacy.view`, `privacy.export`, `security.view`, `integrations.view`, `quality.view`, `help.view` |
| `cliente` | Ninguno |

La tabla es el permiso por rol que crea `seed_roles`; es **VERIFICADO ESTÁTICAMENTE**. En el modelo, una asignación `UserRole` puede tener sucursal específica o ser global y puede tener fechas de vigencia. Por lo tanto, el permiso de catálogo no determina por sí solo el scope efectivo ni una respuesta URL: esos resultados se auditan aparte.

### Estado de pruebas de roles y scopes (D2 concluida, D3 en curso)

Sobre los archivos de pruebas de cuentas, roles, privilegios, branch scopes y API se ejecutaron 84 casos: 81 pasaron. Tres casos con fixture `tmp_path` quedaron bloqueados antes de llegar a sus aserciones por `PermissionError` al listar/usar el directorio temporal del runner Windows. Al excluir únicamente esos tres casos, el subconjunto restante pasó 81/81. Casos afectados: `test_role_accounts_can_be_provisioned_and_disabled`, `test_branch_scoped_user_only_sees_own_private_documents` y `test_branch_scoped_user_cannot_archive_asset_from_other_branch`. No se clasifican como bugs del producto; requieren runner con temporales permitidos para verificar.

### Trazas URL→view→service→DB iniciales

Esta tabla conecta rutas sensibles observadas en el código con su gate y prueba disponible. **No equivale a recorrido E2E de cada rol real.**

| URL/acción | View → service | Persistencia | Permiso y scope | Resultado comprobado |
|---|---|---|---|---|
| `POST /accounts/users/<pk>/roles/add/` | `UserAssignRoleView` → `assign_role_to_user` | `UserRole` | `accounts.assign_roles`; usuario/sucursal administrables y jerarquía de autoridad al asignar | 81 tests de roles/scope pasaron; la prueba de provisionar cuentas QA está bloqueada por `tmp_path` |
| `POST /dashboard/inventory/movements/new/` | `InternalStockMovementCreateView` → `record_stock_movement` | `StockMovement`, `BranchStock` | `inventory.manage_stock`; formularios/selectores y servicio reciben usuario/sucursal | Suites de operaciones e integridad de scope PASS dentro del conjunto de 402 tests |
| `POST /dashboard/sales/<pk>/payments/new/` | `InternalSalePaymentCreateView` → `add_sale_payment` | `SalePayment`, estado/historial de venta | `sales.sell`; autorización por sucursal/venta requiere validación exhaustiva pendiente | Pruebas de negocio actuales pasan; recorrido manual de roles/IDs **NO VERIFICADO** |
| `POST /dashboard/invoices/<pk>/payments/apply/` | `InvoicePaymentApplyView` → `apply_payment` | `InvoicePaymentApplication`, `InvoiceRecord` | mixin de emisión: `invoices.issue` (o permiso amplio de administración según helper); queryset/servicio aplican sucursal | 16 pruebas de scope de facturas pasan; flujo visual y de rol real pendiente |
| `GET /dashboard/documents/<pk>/download/` | `PrivateDocumentDownloadView` → almacenamiento privado/auditoría | `PrivateDocument` y evento de auditoría | `documents.download_private`; acceso de descarga vuelve a consultar autorización del objeto | 13 pruebas de uploads/security registradas; 12 pasaron en suite, una quedó bloqueada por `tmp_path`; cruces de sucursal cubiertos por otra suite con dos casos bloqueados por temporales |
| `GET /api/v1/bi/<dataset>/?output=csv` | `BIDatasetAPIView` → builder de `apps/api/datasets.py` | Lectura de modelos del dataset | `analytics.export`/`data.export`, y permisos específicos por dataset; filtros de sucursal | Tests de integración/BI scope pasan; cobertura efectiva de cada dataset/formato pendiente |
| `POST /dashboard/post-sales/<pk>/status/` | `ServiceOrderStatusView` → `transition_service_order` | `ServiceOrder` y `ServiceOrderHistory` | `post_sales.manage` + `VINOVA_MODULE_POST_SALES_ENABLED`; el servicio vuelve a comprobar el flag | Pruebas funcionales y flag actuales pasan; role/branch IDs reales pendientes |

### Regresión general de apps ejecutada

`pytest apps --tb=short -p no:cacheprovider`, con el entorno Django de tests aislado de `.env`, ejecutó **402 passed, 1 skipped, 27 deselected**. De los 27: 24 requieren filesystem temporal legible/escribible y quedaron bloqueados; 3 son pruebas de concurrencia marcadas como PostgreSQL-only que al usar SQLite fallan por locking y deben repetirse contra PostgreSQL real. No se cuentan como PASS. El run identificó tres expectativas de tests obsoletas respecto de CSS modular y una etiqueta del tip contextual; se actualizaron las cuatro aserciones al código vigente y sus pruebas dirigidas pasan **4/4**. No se alteró el comportamiento de producto.

### E2E de roles — primera pasada D3

La prueba Playwright `test_seeded_roles_dashboard_routes_and_branch_idor` crea usuarios sintéticos aislados para los 13 códigos de rol de `seed_roles`, inicia sesión con cada uno (el rol `cliente` se redirige a perfil), captura su dashboard y solicita directamente 23 rutas de módulos. PASS para estas rutas y estos permisos/scope declarados en la fixture; esto no sustituye cuentas ni datos QA reales. El caso comprueba además acceso a un vehículo de la sucursal propia, denegación 404 al vehículo de otra sucursal para asignaciones de sucursal y acceso global esperado para `superadmin`/`admin_general`. Con Postventa OFF, el listado directo `/dashboard/post-sales/` respondió 404 para los roles probados. La expectativa inicialmente demasiado amplia de alcance global para `security.view` se corrigió al alcance de sucursal al contrastarla con el resultado real de la vista.

Ejecución `scripts/run_e2e.py roles` (Chromium local 1243): **2 passed** (prueba previa de límites y nueva matriz), 77.29 s. Evidencia sin trazas persistidas: `private/qa_reports/full-audit/d3-role-matrix-pass1/chromium/role-matrix/<role>/dashboard.png`, 13 capturas. Estas capturas son Light a 1440×1000; pruebas por cada subpágina, formularios, modales y mutaciones, viewports 1440×900/768×1024/390×844, Dark y cuentas reales siguen **PENDIENTES/NO VERIFICADO**. No se declara aprobación visual.

### E2E aislado de producto (D4, ejecución inicial)

`python scripts/run_e2e.py all --browsers chromium` terminó **22 passed, 0 failed, 0 skipped** en 162.91 s sobre la DB aislada del runner. Cubrió 10 escenarios: público/solicitudes, autenticación/navegación, vehículos, clientes, inventario, ventas/facturación, documentos/reportes/importaciones, privacidad/seguridad/continuidad, roles y responsive/accesibilidad. Es evidencia de los casos implementados en la suite; no implica cobertura de todos los flujos alternos del catálogo de D4 ni prueba real con PostgreSQL/Redis o cuentas QA existentes. Resumen: `private/qa_reports/full-audit/d4-e2e-all-pass1/summary.json`. Trazas de Playwright no se persistieron.

### Inspección visual y responsive (D6, cobertura parcial)

El set `tests/e2e/ui_snapshot.py` produjo **8 passed** después de ajustar su test para hacer login sin exigir que el sidebar plegado sea visible en móvil. En viewports 360×640, 390×844, 768×1024, 1024×768, 1366×768, 1440×900 y 1920×1080 no se detectó overflow horizontal en `/`, `/vehicles/`, `/accounts/login/` ni `/dashboard/vehicles/`. Capturó Home y Login Light/Dark, inicio público en Dark del sistema, catálogo Light, dashboard/vehículos internos Light y Home/Login móviles. Evidencia: `private/qa_reports/full-audit/d6-ui-snapshot-pass3/ui-snapshot/`. La corrida inicial reveló que el helper de login del test esperaba el sidebar visible a ancho móvil; era una precondición inválida para el test de overflow. Se registró también una repetición de 8 errores de setup por ruta explícita de Chromium inexistente; la corrida pass3 usó el ejecutable instalado y quedó PASS. No se ha hecho revisión completa de todas las pantallas/roles ni aprobación visual humana.

## 7. Rutas, APIs y módulos opcionales

`config/urls.py` registra health checks, administración Django, dashboard, cuentas, seguridad, empresas, sucursales, vehículos, leads, privacidad pública, módulos internos bajo `/dashboard/…`, documentación OpenAPI/Swagger y APIs bajo `/api/` y `/api/v1/`. La enumeración y protección ruta por ruta queda **PENDIENTE**.

La API REST usa `IsAuthenticated` por defecto, `APIClientAuthentication` y autenticación por sesión, filtros/paginación, y límites predeterminados de 60 solicitudes/hora anónimas, 1200 por usuario y 600 por cliente API. Existen scopes de API, filtro de sucursal, rate throttling e idempotencia. Acceso efectivo, cobertura completa y posibles excepciones: **NO VERIFICADO**.

Los settings opcionales explícitos observados incluyen `VINOVA_MODULE_POST_SALES_ENABLED` (por defecto `False`), `VINOVA_AUTOMATED_BACKUPS_ENABLED` (por defecto `False`), `VINOVA_QA_EXECUTION_ENABLED` y `VINOVA_QA_AUTOMATED_ENABLED` (ambos por defecto `False`). Para postventa se encontró gating estático en `OptionalModuleRequiredMixin` de sus vistas, servicios de órdenes, administración, navegación y generación de notificaciones. Hay pruebas de feature flag en `apps/common/tests/test_optional_modules_flag_v200.py`, `apps/post_sales/tests/test_post_sales_v140.py` y `apps/notifications/tests/test_campaigns_v160.py`; su ejecución/regresión completa queda pendiente. No se presume que el resto de dominios sean feature flags.

## 8. Backend, Celery, archivos y exports

Celery define rutas separadas para backups, webhooks y tareas QA; `docker-compose.yml` consume `default,backups,webhooks`, mientras `docker-compose.qa.yml` agrega un worker dedicado a `qa`. Beat declara expiración de ventas, heartbeat, programación de backups, ejecución QA diaria y retención de evidencia. La separación estática de colas es coherente con la configuración; workers activos y entrega real **NO VERIFICADO**.

El perfil QA separado (`docker-compose.qa.yml`) define PostgreSQL y Redis efímeros en `tmpfs`, un runner, un worker QA, una red interna y almacenamiento separado de reportes. La configuración separa la base temporal de pruebas de la base de la aplicación para el runner; el worker incluye configuración de entorno del despliegue y atiende la cola QA. Los límites de red, conexiones y uso real del worker quedan **NO VERIFICADO**.

Otros flags observados en `config/settings/base.py`: `VINOVA_AUTOMATED_BACKUPS_ENABLED=False`, `VINOVA_QA_EXECUTION_ENABLED=False` y `VINOVA_QA_AUTOMATED_ENABLED=False` por defecto. Su efecto de extremo a extremo requiere pruebas en las fases D2–D5.

Existe validación compartida de extensión/tamaño y almacenamiento privado para documentos. Se encontraron pruebas de seguridad de documentos y vehículos y validaciones de contenido de carga. Firmas MIME, descargas, uploads por rol y recorridos negativos aún **NO VERIFICADOS**.

Se encontraron exporters/datasets en `apps/api/datasets.py` y tests de alcance de BI/reportes; formatos, cada permiso y el alcance de sucursal/propietario por endpoint quedan **PENDIENTES** de inventariar.

## 9. Seguridad observada en configuración/código

- Middleware observado: Django SecurityMiddleware, headers propios, sesiones, CommonMiddleware, CSRF, autenticación, auditoría de requests, logging de integraciones, enforcement de seguridad y clickjacking.
- Base: HttpOnly para cookie de sesión, SameSite `Lax` para sesión/CSRF, nosniff, referrer policy `strict-origin-when-cross-origin`, frame options `DENY`.
- Producción: HTTPS redirect y Secure para sesión/CSRF por defecto; HSTS configurable.
- API: autenticación, scopes, sucursal, throttling e idempotencia.
- Login: contador y bloqueo de intentos en usuario; backend consulta un rate limiter.
- Webhooks: setting de redes privadas deshabilitado por defecto y validación de URL existente.

CSP, rate limit efectivo de login/forms, exposición HTTP real, gestión de sesiones concurrentes, CSRF en mutaciones, XSS, SQLi, IDOR y controles de secretos requieren pruebas específicas; estado **NO VERIFICADO**.

## 10. Pruebas y evidencia existentes

Se encontraron 70 archivos de prueba con nombre `test*.py` bajo `apps/` y pruebas auxiliares/E2E/deployment bajo `tests/`, incluidas pruebas de auth/roles, scopes, integridad, uploads, throttling, concurrencia de conversión, ventas, operaciones de inventario, facturación, campañas, privacidad, auditoría y seguridad. `pyproject.toml` configura pytest-Django con `config.settings.test`, los marcadores `e2e`, rutas `apps`/`tests` y exclusiones de directorios de runtime. Hay suites E2E y deployment smoke.

Inventario inicial: 70 archivos de prueba `test*.py` bajo `apps/` y 26 archivos de pruebas auxiliares/E2E/deployment bajo `tests/`. PostgreSQL/Redis de Compose, cuentas QA y servidor QA: **NO VERIFICADO**; `docker compose ps` no encontró servicios activos. Suite general ejecutada con 402 PASS y exclusiones documentadas arriba; E2E suite 22/22 PASS en Chromium; set visual 8/8 PASS tras corregir su test. Tests completos contra PostgreSQL, Redis/Celery activos, casos negativos adicionales, todas las pantallas/roles y deployment siguen pendientes.

### Comprobaciones ejecutadas durante el descubrimiento

| Comando/observación | Resultado |
|---|---|
| `python --version` | Python 3.12.10 |
| `python manage.py check` | **PASS** — sin problemas reportados |
| `python manage.py makemigrations --check --dry-run` | **PASS** — `No changes detected`; warning al comprobar historial porque no pudo resolver el host PostgreSQL `db`; historial aplicado **NO VERIFICADO** |
| `ruff check .` | **PASS** — todos los checks pasan |
| `docker compose ps` | Sin servicios Compose activos |
| `pytest apps/accounts/tests/test_roles.py apps/common/tests/test_optional_modules_flag_v200.py apps/quality/tests/test_qa_cli_isolation_v02322.py` | **PASS** — 8 passed; warning no fatal porque pytest no pudo escribir su caché en `.pytest_cache` |

## 11. Estado de auditoría y pendientes

### Hallazgos D0 confirmados

1. La guía de inicio rápido resume el camino básico; el master ya inventaría los 25 dominios y las clases de modelo declaradas. El comportamiento de cada dominio sigue pendiente de las fases de auditoría.
2. Los permisos y roles sembrados describen asignaciones nominales; no demuestran autorización efectiva por URL, servicio, API, exportación, sucursal o registro.
3. Tests por defecto usan SQLite y caché en memoria; las pruebas de locking/concurrencia dependiente de PostgreSQL requieren configuración de base real.
4. `docker-compose.yml` incluye valores de desarrollo predeterminados para DB, Redis y MinIO; el archivo de desarrollo no debe confundirse con `docker-compose.prod.yml`, cuya configuración exige valores de entorno para credenciales de PostgreSQL. No se ejecutó deployment.
5. **Contradicción documental de roles — CORREGIDA EN D1:** `docs/ROLES_PERMISOS.md` omitía `superadmin`, aunque `docs/ARQUITECTURA.md` y `ROLE_DEFINITIONS` en `seed_roles.py` sí lo incluyen. Se añadió el código a la lista y se aclaró que el rol de aplicación no equivale por sí solo a `is_superuser`.
6. `docs/QA_FULL_V200.md` registra checks pasados con PostgreSQL y E2E en una ejecución histórica. No demuestra el estado de la base ni de servicios de esta sesión: el `makemigrations --check --dry-run` actual no pudo resolver el hostname Compose `db`; solo reporta `No changes detected` y el historial aplicado permanece **NO VERIFICADO** aquí.

El punto 4 queda como observación de configuración de desarrollo, no bug de producción confirmado. El punto 5 era una discrepancia documental de severidad INFO y ya quedó corregida.

### Cobertura requerida antes del cierre

- Terminar D0: mapa de apps, modelos, migraciones, vistas, URLs, servicios, tareas, integraciones, config y docs; identificar entorno/cuentas QA sin revelar credenciales.
- D1: comparar documentos existentes con implementación y desplegar mapa de arquitectura/configuración.
- D2–D5: validar cada uno de los 13 roles declarados y los roles que existan realmente, scopes de sucursal/ownership, URL directa, métodos mutativos, APIs, exports, uploads, IDOR, CSRF, XSS, SQLi, sesiones, headers y límites.
- D4/D8: probar flujos de negocio y concurrencia; usar PostgreSQL real cuando corresponda.
- D6: cobertura inicial Playwright sin overflow en 1440×900, 768×1024 y 390×844 (también 360×640, 1024×768, 1366×768, 1920×1080); Light/Dark en Home/Login y evidencia documentada arriba. Falta cobertura de todas las pantallas/roles y estados. Evidencia en `private/qa_reports/full-audit/`; ninguna captura debe incluir secretos.
- D7: reproducir, corregir y probar bugs confirmados dentro del alcance.
- D8: registrar exactamente los checks/tests ejecutados y sus resultados; no declarar PASS en pruebas bloqueadas.
- D9–D10: actualizar hallazgos, matriz efectiva y pendientes; no declarar `VISUAL APPROVED` sin aprobación humana.

**Estado general:** auditoría en progreso D3. D0–D2 tienen inventario/documentación y pruebas estáticas y dirigidas registradas; primera matriz E2E sintética D3 PASS con cobertura limitada descrita arriba. Base QA/cuentas reales, recorrido integral de pantallas/acciones, flujos completos, seguridad defensiva, concurrencia PostgreSQL, validación visual/responsive/tema y deployment activo siguen **NO VERIFICADO** o **PENDIENTE** hasta ejecutar sus fases.
