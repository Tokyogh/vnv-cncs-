# Índice general de VINOVA PRO

> **Qué contiene:** mapa jerárquico del repositorio y de su documentación.
> **Para qué sirve:** localizar responsabilidades, código, pruebas, operación y
> evidencia sin recorrer directorios generados o privados. **Audiencia:**
> desarrollo, QA, Seguridad, Operaciones y responsables del producto.
> **Alcance:** rama `integration/lite-pro`; no describe el contenido interno de
> dependencias ni datos locales. **Estado:** vigente durante R13; la validación
> técnica integral se registra en
> [`docs/qa/VALIDACION_INTEGRAL_VINOVA.md`](docs/qa/VALIDACION_INTEGRAL_VINOVA.md)
> y no equivale a autorización productiva.

Este es el único índice general descriptivo. Los `README.md` especializados de
manuales, mapas o evidencia visual son guías de sus colecciones, no índices
alternativos del repositorio.

## Navegación

- [Raíz y contratos del proyecto](#-raíz-y-contratos-del-proyecto)
- [Aplicaciones Django](#-aplicaciones-django)
- [Configuración e infraestructura](#-configuración-e-infraestructura)
- [Interfaz y recursos](#-interfaz-y-recursos)
- [Pruebas y automatización](#-pruebas-y-automatización)
- [Documentación](#-documentación)
- [Rutas protegidas o excluidas](#-rutas-protegidas-o-excluidas)

## 📦 Raíz y contratos del proyecto

- 📘 [`README.md`](README.md) — Presenta el producto, su estado, arquitectura,
  capacidades, inicio rápido y límites verificables.
- 🧭 [`INDICE.md`](INDICE.md) — Este mapa central; enlaza código y documentos
  vigentes sin duplicar su contenido.
- 🤖 [`AGENTS.md`](AGENTS.md) — Reglas obligatorias de alcance, seguridad,
  documentación, Git y cierre para agentes y colaboradores.
- 🐍 [`manage.py`](manage.py) — Entrada administrativa de Django.
- ⚙️ [`pyproject.toml`](pyproject.toml) — Contrato de Pytest y Ruff.
- 🐳 [`Dockerfile`](Dockerfile) — Imagen de aplicación reproducible y no root.
- 🔐 [`.env.example`](.env.example),
  [`.env.staging.example`](.env.staging.example) y
  [`.env.production.example`](.env.production.example) — Contratos de variables
  sin credenciales reales.
- 🧩 [`docker-compose.yml`](docker-compose.yml) — Desarrollo local con Django,
  PostgreSQL, Redis, Celery y Mailpit.
- 🚦 [`docker-compose.qa.yml`](docker-compose.qa.yml) y
  [`docker-compose.qa-cli.yml`](docker-compose.qa-cli.yml) — QA aislada y runner
  de consola.
- 🏗️ [`docker-compose.staging.yml`](docker-compose.staging.yml) y
  [`docker-compose.prod.yml`](docker-compose.prod.yml) — Topologías de staging y
  producción; no autorizan por sí solas un despliegue.
- 🛡️ [`docker-compose.f21-security.yml`](docker-compose.f21-security.yml) —
  laboratorio aislado de controles de archivos de F21.
- 🔎 [`.gitleaks.toml`](.gitleaks.toml) y [`.dockerignore`](.dockerignore) —
  reglas de secretos y contexto de build.
- 🪟 `CREAR-ADMIN-STAGING.*` y `PROBAR-STAGING.*` — Lanzadores Windows para
  preparación y smoke controlados de staging.

## 🧱 Aplicaciones Django

Todas las aplicaciones propias viven en [`apps/`](apps/). En cada dominio,
`models.py` conserva estado y restricciones; `selectors.py` limita lecturas por
permiso, sucursal u ownership; `services.py` ejecuta mutaciones transaccionales;
`forms.py` y `api/serializers.py` validan entradas; `views.py` y `api/views.py`
son fronteras HTTP; `permissions.py` concentra reglas reutilizables cuando el
dominio lo requiere. `migrations/` es historial de esquema y `tests/` protege
regresiones. Las interfaces compartidas se encuentran en [`templates/`](templates/).

### Identidad, empresa y acceso

- 📁 [`apps/accounts/`](apps/accounts/) — Cuentas, autenticación, sesiones,
  invitaciones, perfiles, correo/teléfono verificables, roles y alcance.
  - 🐍 [`models.py`](apps/accounts/models.py) — Usuario, asignaciones RBAC,
    retos de contacto e invitaciones.
  - 🧠 [`services.py`](apps/accounts/services.py),
    [`selectors.py`](apps/accounts/selectors.py) y
    [`scopes.py`](apps/accounts/scopes.py) — Operaciones, consultas y scope.
  - 🔐 [`contact_verification.py`](apps/accounts/contact_verification.py) y
    [`phone_verification.py`](apps/accounts/phone_verification.py) — Retos y
    proveedor telefónico con fallo cerrado.
  - 🌐 [`api/`](apps/accounts/api/), 🛠️ [`management/`](apps/accounts/management/),
    🧪 [`tests/`](apps/accounts/tests/) y 🎨 [`templates/accounts/`](templates/accounts/).
- 📁 [`apps/security_center/`](apps/security_center/) — 2FA/TOTP, contraseñas,
  sesiones, rate limiting y Staff Access adaptativo.
  - 🛡️ [`staff_access.py`](apps/security_center/staff_access.py),
    [`totp.py`](apps/security_center/totp.py) y
    [`middleware.py`](apps/security_center/middleware.py) — Decisión de acceso,
    segundo factor y aplicación por solicitud.
  - 🧪 [`tests/`](apps/security_center/tests/) y
    🎨 [`templates/security_center/`](templates/security_center/).
- 📁 [`apps/companies/`](apps/companies/) — Perfil de la compañía única,
  branding y configuración empresarial base.
  - 🐍 [`models.py`](apps/companies/models.py),
    [`services.py`](apps/companies/services.py) y
    [`forms.py`](apps/companies/forms.py) — Persistencia, cambios auditables y
    edición autorizada.
  - 🎨 [`templates/companies/`](templates/companies/).
- 📁 [`apps/branches/`](apps/branches/) — Sucursales, horarios, servicios,
  ubicación y directorio público.
  - 🔎 [`selectors.py`](apps/branches/selectors.py) — Proyección pública y scope
    operativo.
  - 🌐 [`public_urls.py`](apps/branches/public_urls.py),
    [`api/`](apps/branches/api/) y 🧪 [`tests/`](apps/branches/tests/).
- 📁 [`apps/enterprise/`](apps/enterprise/) — Configuración empresarial,
  políticas de aprobación, GA4 y Open Graph públicos.
  - 📊 [`ga4.py`](apps/enterprise/ga4.py) — Elegibilidad pública sujeta a
    configuración y consentimiento.
  - 🖼️ [`open_graph.py`](apps/enterprise/open_graph.py) — Metadatos sociales
    limitados a contenido publicable.
  - 🧪 [`tests/`](apps/enterprise/tests/) y
    🎨 [`templates/enterprise/`](templates/enterprise/).
- 📁 [`apps/approvals/`](apps/approvals/) — Doble aprobación, quorum,
  reautenticación y ejecución idempotente de operaciones críticas.
  - 🧩 [`registry.py`](apps/approvals/registry.py) y
    [`executors.py`](apps/approvals/executors.py) — Registro cerrado de acciones
    y ejecutores autorizados.
  - 🧪 [`tests/`](apps/approvals/tests/) y
    🎨 [`templates/approvals/`](templates/approvals/).

### Relación comercial y atención

- 📁 [`apps/customers/`](apps/customers/) — Expedientes de cliente, notas,
  intereses, identificación y perfil verificado derivado.
  - ✅ [`verification.py`](apps/customers/verification.py) — Política central,
    revocable y sin elevación de permisos para la insignia.
  - 🪪 [`identification.py`](apps/customers/identification.py) — Validación de
    formato separada de la comprobación oficial.
  - 🧪 [`tests/`](apps/customers/tests/) y
    🎨 [`templates/customers/`](templates/customers/).
- 📁 [`apps/leads/`](apps/leads/) — Captación, pipeline, asignación,
  actividades, test drive y conversión.
  - 🔄 [`sale_lifecycle.py`](apps/leads/sale_lifecycle.py) — Enlace controlado
    entre oportunidad y operación comercial.
  - 🌐 [`api/`](apps/leads/api/), 🧪 [`tests/`](apps/leads/tests/) y
    🎨 [`templates/leads/`](templates/leads/).
- 📁 [`apps/appointments/`](apps/appointments/) — Disponibilidad, solicitudes,
  confirmación Staff, reprogramación y prevención de conflictos.
  - 🔎 [`selectors.py`](apps/appointments/selectors.py) — Horarios y citas por
    ownership/sucursal.
  - 🌐 [`public_urls.py`](apps/appointments/public_urls.py) y
    [`portal_urls.py`](apps/appointments/portal_urls.py) — Superficies pública y
    privada separadas.
  - 🧪 [`tests/`](apps/appointments/tests/) y
    🎨 [`templates/appointments/`](templates/appointments/).
- 📁 [`apps/sales/`](apps/sales/) — Cotizaciones, reservas, ventas, líneas,
  pagos y estados comerciales.
  - 🧠 [`services.py`](apps/sales/services.py) — Reserva/liberación de stock,
    confirmación, pagos y anulaciones con locks.
  - 🔐 [`permissions.py`](apps/sales/permissions.py),
    🌐 [`api/`](apps/sales/api/) y 🧪 [`tests/`](apps/sales/tests/).
- 📁 [`apps/post_sales/`](apps/post_sales/) — Órdenes y seguimiento postventa;
  módulo opcional desactivado por defecto.
  - 🐍 [`models.py`](apps/post_sales/models.py),
    [`services.py`](apps/post_sales/services.py) y
    🧪 [`tests/`](apps/post_sales/tests/).
- 📁 [`apps/portal/`](apps/portal/) — Orquestación del portal privado del
  cliente sobre expedientes, garaje, documentos, citas y notificaciones.
  - 🔎 [`selectors.py`](apps/portal/selectors.py) — Ownership y proyecciones
    seguras para cliente.
  - 🧪 [`tests/`](apps/portal/tests/) y
    🎨 [`templates/portal/`](templates/portal/).

### Vehículos, inventario y documentos

- 📁 [`apps/vehicles/`](apps/vehicles/) — Marcas/modelos, unidades, galería,
  publicación, favoritos y vinculación con clientes.
  - 🖼️ [`images.py`](apps/vehicles/images.py) — Original privado, variantes
    WebP/AVIF acotadas y retirada al despublicar.
  - 🧮 [`financing.py`](apps/vehicles/financing.py) — Simulación no contractual
    con `Decimal`.
  - 🌐 [`api/`](apps/vehicles/api/), 🧪 [`tests/`](apps/vehicles/tests/) y
    🎨 [`templates/vehicles/`](templates/vehicles/).
- 📁 [`apps/inventory/`](apps/inventory/) — Catálogo de artículos, stock por
  sucursal, movimientos, mínimos y transferencias.
  - 🧠 [`services.py`](apps/inventory/services.py) — Mutaciones trazables sin
    edición directa de existencias.
  - 🌐 [`public_urls.py`](apps/inventory/public_urls.py),
    [`api/`](apps/inventory/api/) y 🧪 [`tests/`](apps/inventory/tests/).
- 📁 [`apps/documents/`](apps/documents/) — Biblioteca, archivos privados,
  recursos reutilizables, cuarentena e integridad.
  - 🛡️ [`security.py`](apps/documents/security.py),
    [`storage.py`](apps/documents/storage.py) y
    [`downloads.py`](apps/documents/downloads.py) — Inspección, almacenamiento y
    descarga autorizada.
  - ⚙️ [`tasks.py`](apps/documents/tasks.py), 🌐 [`api/`](apps/documents/api/) y
    🧪 [`tests/`](apps/documents/tests/).
- 📁 [`apps/imports/`](apps/imports/) — Plantillas, lectura CSV/XLSX,
  prevalidación, revalidación y confirmación.
  - 📥 [`parsing.py`](apps/imports/parsing.py) y
    [`application.py`](apps/imports/application.py) — Parser limitado y
    aplicación controlada por dominio.
  - 🌐 [`api/`](apps/imports/api/) y 🧪 [`tests/`](apps/imports/tests/).

### Facturación, SRI y comunicaciones

- 📁 [`apps/invoices/`](apps/invoices/) — Documentos comerciales internos,
  secuencias, líneas, pagos aplicados, PDF y estados.
  - 🧠 [`services.py`](apps/invoices/services.py) — Unicidad económica,
    emisión, aplicación de pagos y anulación transaccional.
  - 📄 [`pdf.py`](apps/invoices/pdf.py) — Representación comercial que no se
    atribuye autorización tributaria.
  - 🌐 [`api/`](apps/invoices/api/), 🧪 [`tests/`](apps/invoices/tests/) y
    🎨 [`templates/invoices/`](templates/invoices/).
- 📁 [`apps/sri_integration/`](apps/sri_integration/) — Expediente tributario
  opcional separado del documento comercial.
  - 🧾 [`services.py`](apps/sri_integration/services.py) — XML tributario y
    snapshots financieros.
  - ✍️ [`xml_signing.py`](apps/sri_integration/xml_signing.py),
    [`transport.py`](apps/sri_integration/transport.py) y
    [`workflow.py`](apps/sri_integration/workflow.py) — Firma local, SOAP
    restringido y máquina de estados; proveedores permanecen OFF por defecto.
  - 📦 [`artifacts.py`](apps/sri_integration/artifacts.py) y
    [`ride.py`](apps/sri_integration/ride.py) — Artefactos privados y RIDE solo
    desde autorización.
  - 🌐 [`api/`](apps/sri_integration/api/), 🧪 [`tests/`](apps/sri_integration/tests/)
    y 🎨 [`templates/sri_integration/`](templates/sri_integration/).
- 📁 [`apps/notifications/`](apps/notifications/) — Bandeja, plantillas,
  preferencias, campañas y entregas externas.
  - 🔌 [`providers.py`](apps/notifications/providers.py) — Adaptadores permitidos
    que separan aceptación del proveedor y entrega final.
  - 🪝 [`webhooks.py`](apps/notifications/webhooks.py) — Callbacks autenticados.
  - ⚙️ [`tasks.py`](apps/notifications/tasks.py),
    🌐 [`api/`](apps/notifications/api/) y 🧪 [`tests/`](apps/notifications/tests/).

### Datos, control y experiencia interna

- 📁 [`apps/analytics/`](apps/analytics/) — Métricas internas e interacciones
  de catálogo, separadas de GA4 público.
  - 📈 [`market_prices.py`](apps/analytics/market_prices.py) — Contrato acotado
    de referencias de mercado sin inventar datos.
  - 🌐 [`api/`](apps/analytics/api/) y 🧪 [`tests/`](apps/analytics/tests/).
- 📁 [`apps/reports/`](apps/reports/) — Reportes operativos y exportaciones de
  ventas, inventario, documentos comerciales y actividad.
  - 🔎 [`selectors.py`](apps/reports/selectors.py) — Agregados con alcance.
  - 📤 [`services.py`](apps/reports/services.py) — CSV/XLSX e impresión con
    neutralización de fórmulas.
  - 🌐 [`api/`](apps/reports/api/) y 🧪 [`tests/`](apps/reports/tests/).
- 📁 [`apps/api/`](apps/api/) — API v1, clientes técnicos, scopes,
  idempotencia, datasets BI y webhooks salientes.
  - 🔑 [`authentication.py`](apps/api/authentication.py),
    [`permissions.py`](apps/api/permissions.py) y
    [`throttling.py`](apps/api/throttling.py) — Autenticación y límites.
  - 🪝 [`webhook_transport.py`](apps/api/webhook_transport.py) — Entrega HMAC
    con defensa SSRF y reintentos.
  - 📚 [`schema.py`](apps/api/schema.py), [`datasets.py`](apps/api/datasets.py) y
    🧪 [`tests/`](apps/api/tests/).
- 📁 [`apps/audit/`](apps/audit/) — Eventos, redacción, hash encadenado,
  alertas y exportación.
  - 🧠 [`services.py`](apps/audit/services.py) — Escritura y encadenamiento.
  - 🌐 [`api/`](apps/audit/api/) y 🧪 [`tests/`](apps/audit/tests/).
- 📁 [`apps/privacy/`](apps/privacy/) — Consentimiento granular, cookies,
  solicitudes de titulares, exportación, retención y anonimización.
  - 🍪 [`cookies.py`](apps/privacy/cookies.py) — Preferencia firmada y versionada.
  - 🌐 [`public_urls.py`](apps/privacy/public_urls.py),
    [`api/`](apps/privacy/api/) y 🧪 [`tests/`](apps/privacy/tests/).
- 📁 [`apps/continuity/`](apps/continuity/) — Backups, verificación,
  transferencia y centro de actualizaciones.
  - 🗜️ [`archive.py`](apps/continuity/archive.py),
    [`transfer.py`](apps/continuity/transfer.py) y
    [`update_center.py`](apps/continuity/update_center.py) — Paquetes limitados,
    compatibilidad y manifiestos.
  - ⚙️ [`tasks.py`](apps/continuity/tasks.py), 🌐 [`api/`](apps/continuity/api/) y
    🧪 [`tests/`](apps/continuity/tests/).
- 📁 [`apps/quality/`](apps/quality/) — Perfiles QA, ejecución aislada,
  resultados y evidencia privada.
  - 🤖 [`runner.py`](apps/quality/runner.py) y
    [`dispatch.py`](apps/quality/dispatch.py) — Gates y despacho local/Celery.
  - 🌐 [`api/`](apps/quality/api/) y 🧪 [`tests/`](apps/quality/tests/).
- 📁 [`apps/help_center/`](apps/help_center/) — Artículos, checklists, versiones
  y ayuda contextual por rol/ruta.
  - 📚 [`content.py`](apps/help_center/content.py) — Contenido base sembrable.
  - 🔐 [`permissions.py`](apps/help_center/permissions.py) y
    🧪 [`tests/`](apps/help_center/tests/).
- 📁 [`apps/dashboard/`](apps/dashboard/) — Perfiles, widgets, métricas y
  acciones adaptadas a permisos reales.
  - 🧩 [`services.py`](apps/dashboard/services.py) — Manifiesto declarativo.
  - 🔎 [`selectors.py`](apps/dashboard/selectors.py) — Consultas y presupuestos
    de panel.
- 📁 [`apps/common/`](apps/common/) — Infraestructura compartida sin crear un
  dominio paralelo.
  - 🩺 [`health.py`](apps/common/health.py) y
    [`checks.py`](apps/common/checks.py) — Salud y checks de despliegue.
  - 🚦 [`release_checks.py`](apps/common/release_checks.py) — Archivos, rutas,
    tareas y contratos mínimos del candidato.
  - 🧭 [`navigation.py`](apps/common/navigation.py),
    [`universal_search.py`](apps/common/universal_search.py) y
    [`assist.py`](apps/common/assist.py) — Navegación y búsqueda autorizadas.
  - 🧰 [`management/`](apps/common/management/) y 🧪 [`tests/`](apps/common/tests/).

## ⚙️ Configuración e infraestructura

- 📁 [`config/`](config/) — Ensamble del proyecto Django.
  - ⚙️ [`settings/base.py`](config/settings/base.py) — Apps, middleware,
    seguridad, storage, integraciones y flags compartidos.
  - 💻 [`settings/local.py`](config/settings/local.py),
    🧪 [`settings/test.py`](config/settings/test.py) y
    🏭 [`settings/production.py`](config/settings/production.py) — Diferencias
    explícitas por entorno.
  - 🌐 [`urls.py`](config/urls.py), [`asgi.py`](config/asgi.py),
    [`wsgi.py`](config/wsgi.py) y [`celery.py`](config/celery.py) — Routing y
    procesos de aplicación.
- 📁 [`requirements/`](requirements/) — Dependencias.
  - 📌 [`base.txt`](requirements/base.txt) y
    [`local.txt`](requirements/local.txt) — Entradas de desarrollo.
  - 🔒 [`production.lock`](requirements/production.lock) — Lock productivo con
    hashes; no se edita manualmente.
- 📁 [`docker/`](docker/) — Runtime de contenedores.
  - 🚪 [`entrypoint.sh`](docker/entrypoint.sh) — Arranque con privilegios
    mínimos y tareas controladas por rol de proceso.
  - 🩺 [`healthcheck.py`](docker/healthcheck.py) — Probe interno.
  - 🌐 [`nginx/`](docker/nginx/) — Imagen y plantillas HTTP/HTTPS con estáticos,
    caché, compresión y proxy.
  - 🧪 [`qa/`](docker/qa/) — Imagen del runner de pruebas.
- 📁 [`portable/`](portable/) y [`scripts/portable/`](scripts/portable/) —
  distribución offline, instalador Python, Compose sin builds/descargas y
  generador verificable del paquete privado.
- 📁 [`deployment/`](deployment/) — Contratos auxiliares de despliegue; el
  archivo `role-credentials.example.json` contiene solo estructura de ejemplo.
- 📁 [`installer/windows_demo/`](installer/windows_demo/) — Instalador
  demostrativo Windows separado; no se reconstruye ni promueve automáticamente.

## 🎨 Interfaz y recursos

- 📁 [`templates/`](templates/) — Django Templates por dominio.
  - 🧱 [`base/`](templates/base/) — Bases pública, Staff y errores.
  - 🧩 [`components/`](templates/components/) — Componentes reutilizables,
    incluida la insignia accesible de usuario verificado.
  - 👤 [`portal/`](templates/portal/) — Experiencia privada del cliente.
  - Las demás carpetas corresponden uno a uno con los dominios de `apps/`.
- 📁 [`static/css/ui/`](static/css/ui/) — Sistema visual modular.
  - 🎛️ [`core/`](static/css/ui/core/) — Tokens, reset, tipografía y base.
  - 🧩 [`components/`](static/css/ui/components/) — Botones, formularios,
    navegación, tablas, modales, alertas y tarjetas.
  - 📐 [`layouts/`](static/css/ui/layouts/) — Contenedores y superficies pública,
    Staff y autenticación.
  - 📄 [`pages/`](static/css/ui/pages/) — Estilos por página; el portal tiene su
    propio subárbol.
  - 📱 [`responsive/`](static/css/ui/responsive/) — Breakpoints mobile-first.
  - ♿ [`accessibility.css`](static/css/ui/accessibility.css) — Foco, movimiento y
    utilidades accesibles.
- 📁 [`static/js/`](static/js/) — JavaScript propio sin framework paralelo.
  - 🍪 [`consent.js`](static/js/consent.js) y
    [`ga4.js`](static/js/ga4.js) — Consentimiento y carga analítica pública.
  - 🗺️ [`institutions.js`](static/js/institutions.js) — Mapa público condicionado.
  - 🚗 [`model_viewer.js`](static/js/model_viewer.js) y
    [`parts_catalog.js`](static/js/parts_catalog.js) — Galería y catálogo.
  - 🧭 [`portal.js`](static/js/portal.js), [`theme.js`](static/js/theme.js) y
    [`vinova.js`](static/js/vinova.js) — Interacción compartida y por portal.
- 📁 [`static/img/`](static/img/) — Recursos visuales propios para instituciones,
  UI y marca. No contiene uploads empresariales.
- 📁 [`static/vendor/`](static/vendor/) — Dependencias frontend vendorizadas;
  su contenido interno no forma parte de la documentación propia.

## 🧪 Pruebas y automatización

- 📁 [`tests/security/`](tests/security/) — Regresiones transversales de
  autenticación, autorización, archivos, red y privacidad.
- 📁 [`tests/performance/`](tests/performance/) — Presupuestos de consultas y
  entrega estática medible.
- 📁 [`tests/e2e/`](tests/e2e/) — Playwright para flujos, accesibilidad,
  responsive y navegadores Chromium/Firefox/WebKit.
- 📁 [`tests/deployment_smoke/`](tests/deployment_smoke/) — Smoke remoto de
  lectura/escritura con evidencia privada.
- 🧾 [`tests/test_product_terminology_rct07.py`](tests/test_product_terminology_rct07.py)
  — Contrato de claridad entre estados comerciales, tributarios e identidad.
- 📁 [`scripts/`](scripts/) — Automatización operativa.
  - ✅ `vinova_qa.py`, `vinova-qa.*`, `qa-full.*`, `qa-release.*` y `qa-e2e.*`
    — Perfiles QA reproducibles.
  - 🔍 [`audit_bilingual_documentation.py`](scripts/audit_bilingual_documentation.py),
    [`audit_beta_guides.py`](scripts/audit_beta_guides.py),
    [`check_javascript.py`](scripts/check_javascript.py) y
    [`check_frontend_dependencies.py`](scripts/check_frontend_dependencies.py)
    — Gates de documentación y frontend.
  - 🛡️ `security-scan-trivy.*`, `validate-nginx-security.*` y
    `generate_asvs_matrix.py` — Seguridad y trazabilidad.
  - 💾 `backup_all.ps1`, `backup_db.sh`, `restore_db.sh` y `verify_backup.ps1`
    — Continuidad; requieren destino y entorno explícitos.
  - 🚀 `deploy-staging.*`, `validate-staging.*`, `staging-preflight.*`,
    `smoke-staging-*` y `rollback-staging.*` — Flujo de staging.
  - 📦 [`build_release_zip.py`](scripts/build_release_zip.py),
    [`check_release_package.py`](scripts/check_release_package.py) y
    `validate_release.*` — Construcción y validación de candidato.

## 📚 Documentación

### Vigente y operativa

- 🏗️ [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) — Capas, dominios y flujo
  seguro extremo a extremo.
- 🧭 [`docs/FUNCIONALIDADES.md`](docs/FUNCIONALIDADES.md) y
  [`docs/MODULOS.md`](docs/MODULOS.md) — Alcance real y flags opcionales.
- 🔐 [`docs/ROLES_PERMISOS.md`](docs/ROLES_PERMISOS.md) — RBAC, sucursal y
  ownership.
- 🗄️ [`docs/BASE_DATOS.md`](docs/BASE_DATOS.md) — Persistencia, migraciones e
  integridad.
- 🔌 [`docs/API.md`](docs/API.md) y [`docs/POWER_BI.md`](docs/POWER_BI.md) — API,
  clientes técnicos, webhooks y BI sin PII directa.
- 🛡️ [`docs/SECURITY.md`](docs/SECURITY.md),
  [`docs/SECURITY_SCANNING_TRIVY.md`](docs/SECURITY_SCANNING_TRIVY.md) y
  [`docs/DEPENDENCIAS_FRONTEND.md`](docs/DEPENDENCIAS_FRONTEND.md) — Controles y
  cadena de suministro.
- 🧰 [`docs/INSTALACION.md`](docs/INSTALACION.md),
  [`docs/CONFIGURACION.md`](docs/CONFIGURACION.md),
  [`docs/OPERACION.md`](docs/OPERACION.md) y
  [`docs/PRODUCCION.md`](docs/PRODUCCION.md) — Instalación, variables, runbook y
  gates productivos.
- ♻️ [`docs/ACTUALIZACION.md`](docs/ACTUALIZACION.md),
  [`docs/LIFECYCLE.md`](docs/LIFECYCLE.md) y
  [`docs/UPDATE_ARCHITECTURE.md`](docs/UPDATE_ARCHITECTURE.md) — Compatibilidad,
  actualización y rollback.
- 💾 [`docs/BACKUPS.md`](docs/BACKUPS.md),
  [`docs/EMERGENCY_RECOVERY.md`](docs/EMERGENCY_RECOVERY.md) y
  [`docs/TRANSFER.md`](docs/TRANSFER.md) — Backup, recuperación y traslado.
- 🧪 [`docs/TESTING.md`](docs/TESTING.md),
  [`docs/DEPLOYMENT_SMOKE_BOT.md`](docs/DEPLOYMENT_SMOKE_BOT.md) y
  [`docs/DEPLOYMENT_SMOKE_ROLE_MATRIX.md`](docs/DEPLOYMENT_SMOKE_ROLE_MATRIX.md)
  — QA y smoke por rol.
- 🧾 [`docs/CONFIGURAR-SRI-VINOVA.md`](docs/CONFIGURAR-SRI-VINOVA.md) — Base SRI
  opcional; no declara emisión productiva.
- 📌 [`docs/ESTADO_ACTUAL.md`](docs/ESTADO_ACTUAL.md) y
  [`docs/CHANGELOG.md`](docs/CHANGELOG.md) — Resumen funcional y evolución.
- 📦 [`docs/portable/CONTINUIDAD_PORTABLE.md`](docs/portable/CONTINUIDAD_PORTABLE.md)
  — checkpoint de estabilización, artefacto offline, certificación local y
  riesgos residuales de la versión de sustentación.

### Manuales y beta

- 📁 [`docs/manuals/`](docs/manuals/) — Manuales por rol y proceso; su
  [`README.md`](docs/manuals/README.md) orienta exclusivamente esa colección.
- 📁 [`docs/testeo-beta/`](docs/testeo-beta/) — Casos manuales por rol/módulo,
  plantillas de ejecución e incidencia y consolidación; no contiene resultados
  humanos inventados.
- 📁 [`docs/mapas-funcionales/`](docs/mapas-funcionales/) — Trazabilidad visual
  de rutas, permisos y estados.
- 📁 [`docs/capturas-responsive/`](docs/capturas-responsive/) — Inventario y
  procedimiento de evidencia visual, no afirmación de dispositivos físicos.

### Release Readiness activo

- ✅ [`docs/qa/VALIDACION_INTEGRAL_VINOVA.md`](docs/qa/VALIDACION_INTEGRAL_VINOVA.md)
  — Certificación técnica local R13, tablas académicas, riesgos y matriz de
  cobertura del commit evaluado.
- 🛡️ [`docs/release-readiness/ESTADO_R11.md`](docs/release-readiness/ESTADO_R11.md)
  — Cierre R11: remediación de imágenes, restore, staging y promoción preparada.
- 🧭 [`docs/release-readiness/ESTADO_R10.md`](docs/release-readiness/ESTADO_R10.md)
  — Cierre histórico R10: artefactos, SBOM y riesgos previos a la remediación.
- 🎯 [`docs/release-readiness/ESTADO_R9.md`](docs/release-readiness/ESTADO_R9.md)
  — Cierre técnico histórico de R9 y evidencia integral publicada.
- 🧪 [`docs/release-readiness/ESTADO_POST_R9_LAB.md`](docs/release-readiness/ESTADO_POST_R9_LAB.md)
  — Checkpoint compacto de la validación post-R9 y VINOVA LAB.
- 🎓 [`docs/release-readiness/INFORME_SUSTENTACION_2026-11-29.md`](docs/release-readiness/INFORME_SUSTENTACION_2026-11-29.md)
  — Informe consolidado, mediciones, riesgos y decisión de promoción.
- 📊 [`docs/release-readiness/evidencias-lab/`](docs/release-readiness/evidencias-lab/)
  — Gráficos pequeños y reproducibles derivados de métricas LAB reales.
- 🎯 [`docs/release-readiness/ESTADO_RCT.md`](docs/release-readiness/ESTADO_RCT.md)
  — Cierre histórico de RCT y candidato R6.
- 🚦 [`docs/release-readiness/MATRIZ_GATES.md`](docs/release-readiness/MATRIZ_GATES.md)
  — Gates, evidencia y bloqueo.
- ⚠️ [`docs/release-readiness/D-025_DEBIAN_R6.md`](docs/release-readiness/D-025_DEBIAN_R6.md)
  — Riesgo Debian vigente del candidato R6; requiere actualización oficial o
  decisión del Owner/Seguridad.
- 🐳 [`docs/release-readiness/CANDIDATO_R6.md`](docs/release-readiness/CANDIDATO_R6.md)
  — Identidad reproducible, evidencia y veredicto condicionado de R6.
- 🗃️ [`D-025_DEBIAN_R5_2.md`](docs/release-readiness/D-025_DEBIAN_R5_2.md)
  y [`CANDIDATO_R5_2.md`](docs/release-readiness/CANDIDATO_R5_2.md) — Riesgo y
  manifiesto históricos de R5.2, preservados sin representar el HEAD actual.
- 🐞 [`docs/release-readiness/REGISTRO_DEFECTOS.md`](docs/release-readiness/REGISTRO_DEFECTOS.md)
  y 🔌 [`REGISTRO_INTEGRACIONES.md`](docs/release-readiness/REGISTRO_INTEGRACIONES.md)
  — Trazabilidad de defectos e integraciones.

### Evidencia histórica preservada

Estas rutas conservan decisiones y resultados fechados. No representan por sí
solas el estado del HEAD ni se reescriben por estética:

- 🗃️ [`docs/auditoria-integral/`](docs/auditoria-integral/) — B0–B12.
- 🗃️ [`docs/seguridad-avanzada/`](docs/seguridad-avanzada/) — F1–F16.
- 🗃️ [`docs/correcciones-f17/`](docs/correcciones-f17/) — Correcciones F17.
- 🗃️ [`docs/f19-agendamiento-seguridad/`](docs/f19-agendamiento-seguridad/) — F19.
- 🗃️ [`docs/f20/`](docs/f20/) — Consolidación F20.
- 🗃️ [`docs/f21-integraciones-responsive/`](docs/f21-integraciones-responsive/) — F21.
- 🗃️ [`docs/f22-cierre-definitivo/`](docs/f22-cierre-definitivo/) — Cierre F22.
- 🗃️ [`docs/integracion-lite-pro/`](docs/integracion-lite-pro/) y
  [`docs/vinova-redesign/`](docs/vinova-redesign/) — Integración, paridad y
  decisiones de rediseño previas.
- 🗃️ `docs/VINOVA_PRO_MASTER_DOCUMENTATION.md`,
  `docs/VINOVA_PRO_FINAL_REPORT.md`, `docs/VINOVA_NEXT_CLOSURE_REPORT.md`,
  `docs/QA_FULL_V200.md` y `docs/UI_UX_V200.md` — Informes/versiones históricas.

## 🚫 Rutas protegidas o excluidas

- 🔒 `web_carros/` — VINOVA LITE como referencia visual y funcional de solo
  lectura. No se documenta su árbol interno, no se modifica y nunca se publica.
- 🔐 `.env`, `.env.staging`, certificados y credenciales — Estado local privado;
  solo se versionan archivos `.example` sin secretos.
- 🗄️ `media/`, `private/`, `logs/`, `backups/`, `run/`, `tmp/` y
  `security-reports/` — Datos, evidencia o artefactos locales; no son fuente.
- 🧹 `.git/`, `.pytest_cache/`, `.ruff_cache/`, `__pycache__/`, entornos
  virtuales y `staticfiles/` — Metadatos, cachés o salidas generadas.
- 📦 Contenido interno de dependencias vendorizadas — Se audita por versión,
  licencia y hash; no se presenta como código propio.
- 🏢 `C:\VINOVA-COMERCIAL` — Repositorio independiente fuera de este workspace;
  no se sincroniza ni modifica desde esta misión.
