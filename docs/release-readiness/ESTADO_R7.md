# R7 — Checkpoint activo / Active checkpoint

> **Propósito.** Punto único de reanudación de R7 para desarrollo, QA,
> Seguridad y responsables del producto. Registra solo evidencia ejecutada,
> preserva el cierre histórico de R6 y no autoriza staging ni producción.

Actualizado: 2026-11-26. Rama: `integration/lite-pro`.

## Estado de bloques / Block status

| Bloque | Estado | Resultado o siguiente control |
|---|---|---|
| R7-00 Reconocimiento selectivo | PASS | Ruta, rama, remoto, HEAD, árbol local, BI, dashboards, RBAC y pruebas relacionados revisados |
| R7-06 Permisos efectivos | PASS | Vista explicable por usuario, procedencia por rol, unión territorial y ocultación de asignaciones fuera de autoridad verificadas |
| R7-04 Visibilidad de BI | PASS | Política por dominio aplicada en HTML, API, perfiles y XLSX; migración preserva roles R6 existentes |
| R7-01/03 BI y filtros | PASS | Resumen, periodos, ventas, CRM, inventario y facturación cerrados con definiciones auditables |
| R7-05 Roles avanzados | PASS | Listado, búsqueda, categorías, impacto, edición jerárquica, confirmación y auditoría implementados |
| R7-07/14 UX y documentos | PASS | Autorización SRI verificable, estados documentales, pagos, accesibilidad y responsive corregidos |
| R7-15 Rendimiento | PASS | Panel analítico reducido de 80 a 44 consultas; páginas públicas estables en 11/13/12 |
| R7-16 Infraestructura | PASS | Nginx reproducible, entradas cerradas, keepalive y gate Trivy vigentes; sin aplicar red real |
| R7-17 Cierre automatizado | PASS | 2929 pruebas, checks estáticos, cadena de suministro y Playwright multinavegador aprobados |

## Bloque cerrado: permisos efectivos / Completed block

- La ficha administrativa de usuario muestra cada permiso efectivo vigente,
  su módulo, carácter sensible, roles de procedencia y alcance global o por
  sucursales.
- Varias asignaciones que aportan el mismo permiso se consolidan sin perder la
  procedencia ni mezclar el alcance de otros permisos.
- Asignaciones futuras, vencidas, inactivas y roles desactivados se excluyen del
  resultado efectivo mediante `User.active_role_assignments()`.
- Un administrador limitado a sucursal no recibe información sobre roles
  globales o superiores fuera de su autoridad existente.
- No se añadieron modelos, dependencias ni migraciones.

Archivos relevantes:

- `apps/accounts/selectors.py`
- `apps/accounts/views.py`
- `templates/accounts/user_detail.html`
- `apps/accounts/tests/test_effective_permissions_r7.py`

## Bloque cerrado: visibilidad de BI / Completed block

- Se añadieron permisos por necesidades reales: resumen ejecutivo, ventas,
  ingresos, costes, rentabilidad, inventario, CRM, facturación, comparativo
  global de sucursales, exportación y administración de visibilidad.
- La migración `accounts.0008_analytics_visibility_permissions` concede los
  nuevos dominios a todo rol existente que ya poseía `analytics.view`, de modo
  que la actualización no recorta silenciosamente el acceso R6.
- El resolver central combina múltiples roles activos y exige una asignación
  global vigente para habilitar el comparativo entre sucursales.
- HTML y API eliminan métricas, totales monetarios, CRM, inventario,
  rentabilidad y comparativos que el usuario no puede consultar.
- El XLSX crea únicamente hojas autorizadas. El dataset de leads y los perfiles
  ejecutivos de cliente/asesor requieren visibilidad CRM además del permiso
  general o de exportación correspondiente.
- Los filtros de asesor y origen no se renderizan ni aceptan valores manipulados
  cuando CRM está denegado; así no exponen identidades laterales.
- No se añadieron dependencias y las capacidades opcionales permanecen OFF.

Archivos relevantes:

- `apps/analytics/permissions.py`
- `apps/analytics/views.py`
- `apps/analytics/api/views.py`
- `apps/analytics/forms.py`
- `templates/analytics/internal/commercial_dashboard.html`
- `apps/accounts/migrations/0008_analytics_visibility_permissions.py`
- `apps/accounts/management/commands/seed_roles.py`
- `apps/analytics/tests/test_visibility_r7.py`

## Bloque cerrado: administración por rol / Completed block

- Se añadió un listado paginado de roles dentro de la jerarquía del actor con
  búsqueda por nombre, descripción, permiso o módulo y categorías organizativas
  que no conceden capacidades implícitas.
- Cada fila muestra estado, tipo, visibilidad BI actual, usuarios efectivos,
  asignaciones vigentes y sucursales alcanzadas.
- La edición exige `analytics.manage_visibility` en una asignación global; una
  concesión limitada a sucursal recibe 403 y un rol de autoridad superior no es
  recuperable por URL directa.
- Los cambios preservan permisos ajenos a BI, añaden o retiran el acceso base
  `analytics.view` de forma coherente y rechazan combinaciones sin sustento,
  como rentabilidad sin costes o exportación sin dominio de datos.
- Toda modificación requiere confirmación explícita y genera auditoría sensible
  con permisos añadidos/retirados y usuarios/asignaciones efectivos afectados.
- El cómputo de impacto excluye cuentas inactivas, roles desactivados,
  asignaciones futuras y asignaciones vencidas.

Archivos relevantes:

- `apps/accounts/forms.py`
- `apps/accounts/scopes.py`
- `apps/accounts/selectors.py`
- `apps/accounts/services.py`
- `apps/accounts/views.py`
- `templates/accounts/role_analytics_list.html`
- `templates/accounts/role_analytics_form.html`
- `apps/accounts/tests/test_role_analytics_visibility_r7.py`

## Bloque cerrado: resumen ejecutivo verificable / Completed block

- El panel separa ventas en estado vendido, valor de ventas, ticket promedio,
  cobros confirmados, saldos pendientes, reservas activas, inventario disponible
  y prospectos abiertos; cada tarjeta declara su base operativa o financiera.
- Las ventas no se presentan como efectivo ni utilidad. Los comprobantes
  vinculados no se suman nuevamente y los pagos anulados no forman parte de
  cobros confirmados.
- El ticket usa `Decimal`, se redondea a dos decimales y devuelve cero cuando el
  periodo no contiene ventas, sin divisiones inválidas.
- La comparación usa el periodo anterior inmediato con igual número de días.
  Cuando no existe base previa se muestra esa ausencia en lugar de fabricar un
  porcentaje.
- La política de visibilidad elimina tarjetas completas antes de renderizar el
  HTML y no expone sus requisitos internos. La variación monetaria desaparece
  cuando el rol carece del dominio de ingresos.
- No se atribuye beneficio bruto vehicular porque el modelo actual no contiene
  un coste de adquisición verificable por unidad.

Archivos relevantes:

- `apps/analytics/selectors.py`
- `apps/analytics/permissions.py`
- `templates/analytics/internal/commercial_dashboard.html`
- `apps/analytics/tests/test_executive_summary_r7.py`
- `tests/e2e/test_09_roles.py`

## Bloque cerrado: periodos y tendencias / Completed block

- El filtro incorpora presets de mes, trimestre y año actual/anterior, además
  de rango personalizado. Los periodos en curso terminan en la fecha actual y
  los periodos anteriores abarcan el calendario completo correspondiente.
- Un rango personalizado exige ambas fechas y rechaza límites invertidos en
  backend. La interfaz muestra los errores y el periodo efectivo aplicado.
- Las tendencias admiten granularidad diaria, mensual, trimestral y anual. El
  modo automático evita un detalle diario desproporcionado en rangos extensos.
- Los límites se aplican como inicio inclusivo y día posterior exclusivo sobre
  el campo temporal real; así incluyen correctamente todo el último día y no
  dependen de extraer `DATE` de cada fila.
- La comparación anterior conserva exactamente el mismo número de días que el
  periodo seleccionado.
- Cuando el rol puede comparar sucursales pero no ver ingresos, se eliminan los
  importes y se reordena por cantidad de ventas. Esto cierra la inferencia que
  antes permitía deducir el ranking monetario por la posición de las filas.
- La exportación XLSX conserva el inicio y la etiqueta legible de cada bucket.
  No se añadieron modelos, migraciones ni dependencias.

Archivos relevantes:

- `apps/analytics/forms.py`
- `apps/analytics/selectors.py`
- `apps/analytics/permissions.py`
- `apps/analytics/views.py`
- `templates/analytics/internal/commercial_dashboard.html`
- `apps/analytics/tests/test_temporal_filters_r7.py`
- `tests/e2e/test_17_r7_analytics.py`

## Bloque cerrado: analítica de ventas / Completed block

- Se añadieron filtros backend de estado comercial, tipo de operación y
  segmento vehicular, acumulables con periodo, sucursal y responsable dentro
  del alcance efectivo del usuario.
- El panel distribuye operaciones por todos los estados y tipos reales del
  dominio; las ventas se agregan por marca/modelo y segmento sin contar
  canceladas, anuladas u otros estados como vendidas.
- Las ventas por responsable muestran únicamente nombre operativo y exigen
  visibilidad CRM además de ventas. No se exponen correos ni identificadores
  personales innecesarios.
- La conversión de reservas usa `SaleStatusHistory`: cuenta operaciones que
  entraron realmente en `reserved` durante el periodo y solo considera
  convertidas aquellas con transición posterior a `sold` hasta el límite final.
  Sin historial trazable muestra ausencia de base, no un cero inventado.
- Los comparativos sin permiso de ingresos eliminan importes y se reordenan por
  unidades/ventas para no filtrar clasificaciones monetarias por posición.
- El XLSX incluye hojas autorizadas de estados, tipos, modelos vendidos,
  segmentos, conversión de reservas y responsables. No se añadieron modelos,
  migraciones, dependencias ni cachés compartidas.

Archivos relevantes:

- `apps/analytics/forms.py`
- `apps/analytics/selectors.py`
- `apps/analytics/permissions.py`
- `apps/analytics/views.py`
- `templates/analytics/internal/commercial_dashboard.html`
- `apps/analytics/tests/test_sales_analytics_r7.py`
- `tests/e2e/test_17_r7_analytics.py`

## Bloque cerrado: analítica CRM y clientes / Completed block

- El cohorte de captación cuenta una vez cada lead creado en el periodo y
  alcance elegidos; los prospectos activos se definen por estados no terminales
  y no se presentan como clientes o ventas.
- Las cotizaciones y reservas se derivan de hitos persistidos en
  `SaleStatusHistory`, con respaldo del estado actual para registros vigentes.
  Las ventas derivadas exigen una operación enlazada, no eliminada y actualmente
  vendida; no basta con marcar manualmente el lead como ganado.
- El panel expone diferencias entre leads ganados sin venta enlazada y ventas
  enlazadas cuyo lead todavía no está ganado, sin ocultar inconsistencias de
  trazabilidad.
- La actividad CRM se filtra por la fecha real de la actividad, aunque el lead
  sea anterior al periodo. Los agregados por actividad, estado de cliente y
  origen no incluyen nombres, correos, teléfonos ni otros datos personales.
- Sucursal y responsable preservan el alcance común. El origen se aplica solo a
  contactos y actividad CRM porque el origen libre del cliente no equivale al
  catálogo de leads; la interfaz explica también el alcance de los filtros de
  ventas e inventario.
- HTML, API y XLSX respetan `analytics.view_crm`; la exportación añade hojas de
  etapas, estados de cliente y actividad agregada, y el runner E2E incorpora un
  escenario R7 reproducible.
- No se añadieron modelos, migraciones, dependencias ni datos persistentes de
  demostración.

Archivos relevantes:

- `apps/analytics/selectors.py`
- `apps/analytics/permissions.py`
- `apps/analytics/views.py`
- `templates/analytics/internal/commercial_dashboard.html`
- `apps/analytics/tests/test_crm_customer_analytics_r7.py`
- `apps/analytics/tests/test_visibility_r7.py`
- `tests/e2e/test_17_r7_analytics.py`
- `scripts/run_e2e.py`

## Bloque cerrado: inventario, flujos y rentabilidad / Completed block

- La antigüedad vehicular continúa definida como tiempo desde el alta en VINOVA
  y no como fecha física de ingreso. El promedio hasta venta usa únicamente
  operaciones vendidas con fecha trazable.
- Entradas y salidas usan movimientos confirmados y su fecha efectiva. Las
  transferencias se contabilizan como salida en origen y entrada en destino,
  respetando el alcance de cada sucursal; movimientos anulados no se suman.
- El neto del periodo excluye ajustes porque en ese tipo de movimiento la
  cantidad representa el stock final y no un incremento. El panel informa el
  número de ajustes por separado.
- La razón antes rotulada como rotación se corrigió a «salidas / stock actual».
  Se declara como indicador operativo y no como rotación contable, ya que no
  existe inventario promedio histórico suficiente.
- El margen potencial permanece limitado a artículos con coste registrado y
  stock actual; se mantiene separado de utilidad contable o realizada.
- HTML, API y XLSX aplican la visibilidad de inventario, costes y rentabilidad.
  La exportación incorpora un resumen de flujos sin añadir modelos, migraciones
  ni dependencias.

Archivos relevantes:

- `apps/analytics/selectors.py`
- `apps/analytics/permissions.py`
- `apps/analytics/views.py`
- `templates/analytics/internal/commercial_dashboard.html`
- `apps/analytics/tests/test_inventory_intelligence_f20.py`
- `apps/analytics/tests/test_visibility_r7.py`

## Bloque cerrado: facturación y documentos / Completed block

- El panel separa documentos internos, documentos económicos emitidos,
  acumulado pagado, saldo documental y aplicaciones de pagos. Estos importes no
  se vuelven a sumar a ventas o cobros confirmados y las aplicaciones se
  presentan como asignaciones, no como efectivo adicional.
- Solo documentos comerciales y recibos internos en estado emitido, parcial o
  pagado forman el cohorte económico. Proformas, notas, anulados y cancelados
  permanecen visibles en sus estados, pero no inflan el valor documental.
- La elegibilidad tributaria se limita a documentos comerciales activos. El
  panel cuenta como autorización verificable exclusivamente un expediente SRI
  en estado autorizado que además conserva número y fecha de autorización.
- Los identificadores heredados del documento interno no se aceptan como prueba
  SRI. Se exponen agregados separados para trámites no iniciados y estados
  autorizados con evidencia incompleta, sin publicar claves, números de
  autorización ni datos personales.
- Los filtros de estado y tipo documental, periodo, sucursal y dimensiones
  comerciales se aplican en backend. Las aplicaciones de pago usan su propia
  fecha real y respetan el mismo alcance territorial.
- HTML, API y XLSX eliminan el bloque completo sin
  `analytics.view_billing`. La exportación crea hojas separadas para resumen,
  estados/tipos internos, estados tributarios y trazabilidad.
- El módulo SRI conserva su flag desactivado por defecto. La interfaz informa
  el estado del módulo sin afirmar configuración, envío o autorización real.
- No se añadieron modelos, migraciones, dependencias, llamadas externas ni
  datos persistentes de demostración.

Archivos relevantes:

- `apps/analytics/forms.py`
- `apps/analytics/selectors.py`
- `apps/analytics/permissions.py`
- `apps/analytics/views.py`
- `templates/analytics/internal/commercial_dashboard.html`
- `apps/analytics/tests/test_billing_analytics_r7.py`
- `apps/analytics/tests/test_visibility_r7.py`
- `tests/e2e/test_17_r7_analytics.py`

## Bloque cerrado: UX y presentación documental / Completed block

- Se centralizó la definición de autorización SRI verificable: exige estado
  autorizado, número no vacío y fecha registrada. Una fila heredada o
  inconsistente ya no se presenta como comprobante autorizado por su estado
  aislado.
- El portal comprador, el PDF comercial, la vista imprimible y la generación
  RIDE aplican la misma definición. Los artefactos de un expediente incompleto
  permanecen inaccesibles al comprador aunque la fila figure como autorizada.
- El expediente administrativo muestra explícitamente evidencia completa,
  trámite aún no autorizado o inconsistencia de datos. Clave de acceso,
  autorización y huella XML admiten ajuste responsive sin desbordamiento.
- La interfaz distingue «estado del documento» de estado comercial y estado
  tributario. El total mensual se rotula como valor de documentos económicos,
  sin presentarlo como venta o efectivo.
- Las acciones de emitir y anular incorporan etiquetas accesibles y nombres
  inequívocos. La apertura imprimible usa aislamiento `noopener`.
- El formulario de pago solo se ofrece con saldo y estado compatibles; los
  documentos borrador, pagado, anulado o cancelado muestran una explicación
  específica en lugar de indicar siempre que falta emisión.
- No se activó SRI, no se invocaron proveedores, no se generaron comprobantes
  reales y no se cambió la máquina de estados autorizada.

Archivos relevantes:

- `apps/sri_integration/models.py`
- `apps/sri_integration/workflow.py`
- `apps/portal/selectors.py`
- `apps/invoices/pdf.py`
- `templates/invoices/internal/invoice_detail.html`
- `templates/invoices/internal/invoice_list.html`
- `templates/invoices/internal/invoice_print.html`
- `templates/sri_integration/internal/document_detail.html`
- `templates/sri_integration/internal/document_list.html`
- `apps/portal/tests/test_invoices.py`
- `apps/sri_integration/tests/test_sri_state_ride_f22.py`
- `tests/e2e/test_06_sales.py`

## Bloque cerrado: rendimiento analítico / Completed block

- El panel reutiliza una única agregación condicional para el cohorte CRM,
  hitos, anomalías, vencimientos y pruebas de manejo, sin cambiar sus
  definiciones auditables.
- Facturación consolida totales económicos, distribuciones y evidencia SRI sin
  duplicar ventas, cobros, documentos ni autorizaciones incompletas.
- Ventas, inventario y actividad reutilizan matrices compatibles y resultados
  ya calculados. No se añadió caché compartida ni se relajó el presupuesto.
- El panel bajó de 80 a 44 consultas frente al límite existente de 45. Las
  páginas públicas conservaron 11 consultas en inicio, 13 en catálogo y 12 en
  detalle tanto con 5 como con 30 filas.

Archivos relevantes:

- `apps/analytics/selectors.py`
- `tests/performance/test_staff_page_query_budget.py`
- `tests/performance/test_public_page_query_budget.py`

## Bloque cerrado: infraestructura reproducible / Completed block

- La imagen no privilegiada se actualizó a Nginx `1.30.7-alpine3.24` y quedó
  fijada al digest OCI multiarquitectura
  `sha256:0c53a1f2890c3526bfd201440f0fd3970e5b78f80630f58284aad0d34b5ec7bd`.
  Trivy había detectado vulnerabilidades HIGH corregibles en 1.30.4.
- La reconstrucción volvió a ser determinista con `libexpat=2.11.0-r0` y
  `libxml2=2.13.9-r3`; esta última revisión corrige el único HIGH restante
  observado después de elevar Nginx.
- El entrypoint rechaza valores no literales o fuera de formato en nombre de
  servidor, tamaño, timeout, protocolo, selector TLS y rutas de certificados
  antes de interpolarlos en la configuración.
- Login, API y tráfico general reutilizan conexiones HTTP/1.1 al upstream y
  aplican timeouts simétricos. Se preservan rate limiting, bloqueo de
  almacenamiento privado, compresión, ETag y caché inmutable de nombres con
  hash.
- La preparación no instala ni declara activo un WAF externo. Permanecen los
  controles de aplicación y borde existentes; una política WAF real requiere
  proveedor, reglas, staging y autorización posteriores.
- No se aplicaron cambios de firewall, DNS, certificados reales, despliegue ni
  configuración productiva.

Archivos relevantes:

- `docker/nginx/Dockerfile`
- `docker/nginx/entrypoint.sh`
- `docker/nginx/templates/http.conf.template`
- `docker/nginx/templates/https.conf.template`
- `apps/common/release_checks.py`
- `docs/SECURITY_SCANNING_TRIVY.md`

## Pruebas y resultados / Tests and results

- `python -m pytest apps/accounts/tests/test_effective_permissions_r7.py apps/accounts/tests/test_roles.py apps/accounts/tests/test_role_privilege_boundary.py -q`
  → **15 passed**.
- `python -m ruff check apps/accounts/selectors.py apps/accounts/views.py apps/accounts/tests/test_effective_permissions_r7.py`
  → **PASS**.
- `git diff --check` → **PASS**; solo advertencias informativas de conversión
  LF/CRLF del entorno Windows.
- Regresión BI/CRM focalizada → **21 passed**; después de proteger filtros,
  repetición afectada → **18 passed**.
- Regresión ampliada de analítica, CRM, contratos de roles, exportaciones,
  dashboard y límites RBAC → **79 passed, 1 skipped**. El `skip` es preexistente
  y explícito en `test_d5_export_authorization.py`: el endpoint parametrizado
  exige un único permiso y no admite la prueba de permiso parcial.
- `python manage.py check` → **PASS**, sin incidencias.
- `python scripts/audit_bilingual_documentation.py --strict` → **PASS**.
- `python manage.py makemigrations --check --dry-run` → sin cambios de modelos;
  registró una advertencia local porque el host Docker `db` no resuelve fuera
  de Compose, sin invalidar la comprobación de archivos de migración.
- R7-05 focalizada: primera ejecución **1 failed, 5 passed** por referencia a
  un parcial de paginación inexistente; se sustituyó por el patrón nativo y la
  repetición aprobó **6 passed**. Tras añadir validación semántica: **7 passed**.
- Regresión ampliada inicial: **2 failed, 101 passed, 1 skipped, 8 errors**;
  causa identificada: tres fixtures intentaban recrear los permisos base que la
  migración ahora garantiza. Se corrigieron para reutilizar esos registros; la
  repetición focalizada aprobó **17 passed** y la ampliada final **111 passed,
  1 skipped**.
- Resumen ejecutivo y visibilidad BI focalizados → **9 passed**; incluye una
  venta válida, venta cancelada, pago confirmado, pago anulado, factura
  vinculada, aislamiento por sucursal y periodo sin ventas.
- Regresión ampliada del bloque BI/RBAC → **101 passed, 1 skipped**; el `skip`
  conserva la causa preexistente ya documentada.
- E2E de administración de visibilidad, búsqueda, edición, auditoría y
  responsive a 320/1440 px → Chromium **1 passed (24,73 s)**, Firefox **1 passed
  (30,74 s)** y WebKit **1 passed (27,41 s)**. Firefox requirió instalar el
  runtime Playwright esperado. WebKit detectó una carrera de la prueba después
  del POST; se sustituyó por espera explícita del mismo resultado observable y
  la matriz definitiva aprobó sin skips.
- Ruff, `manage.py check`, auditor bilingüe estricto y `git diff --check` →
  **PASS**. `makemigrations --check --dry-run` no detectó cambios y conservó la
  advertencia conocida del host Docker `db` fuera de Compose.
- Periodos, granularidad, límites inclusivos y canal lateral del comparativo →
  **5 passed** focalizados; regresión ampliada de analítica, exportación y RBAC
  → **74 passed, 1 skipped**, con la causa preexistente ya documentada.
- E2E de presets, granularidad, errores backend y responsive a 320 px →
  Chromium **1 passed (24,04 s)**, Firefox **1 passed (27,64 s)** y WebKit
  **1 passed (25,94 s)**.
- Ruff, `manage.py check`, auditor bilingüe estricto y `git diff --check` →
  **PASS**. El auditor detectó inicialmente dos docstrings bilingües pendientes
  al superar el nuevo formulario su umbral de complejidad; se añadieron y la
  repetición aprobó. Migraciones: sin cambios, con la advertencia conocida de
  resolución del host `db` fuera de Compose.
- Analítica de ventas focalizada y regresiones BI relacionadas → **16 passed**;
  ampliación de analítica, exportación, RBAC y dashboard → **92 passed,
  1 skipped**, con el mismo skip preexistente documentado.
- E2E final de periodos y dimensiones de ventas a 320 px → Chromium **1 passed
  (27,30 s)**, Firefox **1 passed (29,77 s)** y WebKit **1 passed (25,78 s)**.
- Ruff, `manage.py check`, auditor bilingüe estricto y `git diff --check` →
  **PASS**; `makemigrations --check --dry-run` sin cambios y con la advertencia
  conocida del host Docker `db` fuera de Compose.
- Facturación y visibilidad focalizadas → **8 passed**. Suite completa de
  analítica → **26 passed**. Regresión de facturación, estados SRI y portal →
  **66 passed, 3 skipped**; los skips son condiciones preexistentes declaradas.
- Matriz de autorización, exportación, exposición, escalada y RBAC → **942
  passed, 1 skipped**, sin fallos. El skip conserva su condición preexistente.
- E2E de facturación integrado al centro BI, controles etiquetados y responsive
  en ocho anchos → Chromium **1 passed (27,78 s)**, Firefox **1 passed (32,81
  s)** y WebKit **1 passed (27,81 s)**. Una primera salida WebKit quedó colgada
  al cerrar su proceso de red después de completar el caso; la repetición sin
  persistir trace terminó correctamente, sin cambiar código ni expectativas.
- Ruff, `manage.py check`, auditor bilingüe estricto y `git diff --check` →
  **PASS**. Migraciones: sin cambios, con la advertencia conocida del host
  Docker `db` fuera de Compose.
- `pip-audit` sobre `requirements/production.lock` → **0 vulnerabilidades
  conocidas**. El entorno global no bloqueado produjo 117 coincidencias y no
  representa el artefacto reproducible del candidato.
- Gitleaks sobre los archivos del bloque → **0 hallazgos**. El escaneo del árbol
  local completo conserva 32 coincidencias fuera del cambio: 30 pertenecen a
  metadatos `GPG_KEY` de informes Trivy privados y 2 a un entorno QA privado;
  no se modificaron, publicaron ni incorporaron al índice.
- Presentación documental, portal, PDF y estados SRI focalizados → **38 passed,
  3 skipped**. Regresión ampliada de facturación, SRI y portal → **68 passed, 3
  skipped**; las omisiones conservan sus precondiciones externas declaradas.
- E2E venta → borrador → detalle → vista imprimible, etiquetas y responsive a
  320, 390, 768 y 1440 px → Chromium **1 passed (35,82 s)**, Firefox **1 passed
  (37,22 s)** y WebKit **1 passed (29,52 s)**.
- Ruff, `manage.py check`, auditor bilingüe estricto y `git diff --check` →
  **PASS**. Migraciones: sin cambios, con la advertencia conocida del host
  Docker `db` fuera de Compose. Gitleaks por cada dominio modificado → **0
  hallazgos**.
- CRM/clientes focalizado: la primera ejecución terminó con **3 errors, 7
  passed** porque la fixture de reserva no incluía el vencimiento exigido por la
  restricción existente; se corrigió la evidencia sin debilitar el modelo. La
  repetición aprobó **10 passed** y la suite propia final **4 passed**.
- Regresión ampliada de analítica, ciclo lead/venta y administración de
  visibilidad → **34 passed**. Regresión de exposición, límites de rol y
  permisos efectivos → **48 passed**.
- E2E de definiciones CRM, filtros, errores backend, controles etiquetados y
  responsive a 320, 360, 375, 390, 430, 768, 1024 y 1440 px → Chromium **1
  passed (26,98 s)**, Firefox **1 passed (26,40 s)** y WebKit **1 passed (26,35
  s)**, sin skips.
- Ruff, `manage.py check`, auditor bilingüe estricto y `git diff --check` →
  **PASS**. Migraciones: sin cambios; se conserva la advertencia conocida de
  resolución del host `db` fuera de Compose.
- Inventario y visibilidad focalizados → **8 passed**. Regresión ampliada de
  analítica, operaciones e integridad de alcance de inventario → **39 passed**.
- E2E de inventario integrado al centro BI, filtros, controles etiquetados y
  responsive en ocho anchos → Chromium **1 passed (29,17 s)**, Firefox **1
  passed (25,49 s)** y WebKit **1 passed (25,00 s)**, sin skips.
- Ruff, `manage.py check`, auditor bilingüe estricto y `git diff --check` →
  **PASS**; `makemigrations --check --dry-run` sin cambios y con la advertencia
  conocida del host Docker `db` fuera de Compose.

- Suite completa de analítica tras consolidar consultas → **26 passed**. El
  presupuesto de páginas Staff aprobó con analítica en **44/45 consultas**;
  inicio, catálogo y detalle públicos permanecieron en **11/13/12** con 5 y 30
  filas. Ruff y `git diff --check` → **PASS**.
- Imagen Nginx reconstruida desde el digest fijado → **PASS**; identidad de
  runtime `uid=101(nginx)`. `nginx -t` aprobó las plantillas HTTP y HTTPS y el
  caso de inyección por `NGINX_SERVER_NAME` fue rechazado antes del render.
- Trivy 0.76.2 vigente: configuración **0 HIGH/CRITICAL** e imagen final **0
  HIGH/CRITICAL corregibles**. La primera imagen 1.30.4 y la primera
  reconstrucción 1.30.7 fueron rechazadas por hallazgos corregibles; no se
  añadieron excepciones ni filtros nuevos.
- Regresión Docker/Nginx, staging, settings y entrega estática → **47 passed, 1
  skipped**. La omisión corresponde exclusivamente a permisos POSIX no
  ejecutables en el host Windows; la identidad no privilegiada sí se verificó
  dentro del contenedor Linux.

- Primera suite Pytest integral → **12 failed, 2908 passed, 57 skipped, 9
  errors**. Se conservaron y clasificaron todos los resultados: una agregación
  de conversión de reservas, una fixture que recreaba permisos migrados, el
  inventario E2E fijado todavía en 17 escenarios y el host local atrasado
  respecto de los pisos de DRF, Pillow y certifi.
- Correcciones focalizadas → **24 passed** para ventas, clientes y contrato E2E;
  tras sincronizar `requirements/local.txt`, seguridad de dependencias,
  negociación DRF, ventas y presupuesto Staff → **20 passed**, analítica en
  **44/45 consultas**. `pip check` → **sin requisitos rotos**.
- Repetición Pytest integral definitiva → **2929 passed, 57 skipped**, cero
  fallos y cero errores en 154,16 s. Las omisiones son condiciones declaradas
  por las suites y no se añadieron skips para cerrar R7.
- `manage.py check`, Ruff integral, auditor bilingüe estricto, `pip check` y
  `git diff --check` → **PASS**. `makemigrations --check --dry-run` → sin
  cambios; conserva la advertencia conocida porque el host `db` solo resuelve
  dentro de Compose.
- `check_release_readiness --strict --settings=config.settings.test` → **9/9
  verificaciones PASS**. El `check --deploy` con settings de prueba informó las
  cuatro advertencias esperadas de HSTS, redirección SSL y cookies seguras; no
  representa settings productivos ni autoriza aplicar TLS/HSTS reales.
- `pip-audit` sobre `requirements/production.lock` → **0 vulnerabilidades
  conocidas**. Gitleaks sobre los 25 commits anteriores al cierre documental →
  **0 hallazgos**.
- Playwright R7 analítica empresarial → Chromium **1 passed (38,52 s)**,
  Firefox **1 passed (34,71 s)** y WebKit **1 passed (31,94 s)**; matriz final
  **3 passed, 0 failed, 0 skipped**.

## Git, riesgos y bloqueos / Git, risks and blockers

- HEAD de partida: `d7b5392d75b14b8ea39f605863b54e4a39799094`.
- Commit funcional del bloque: `ab263ac5` (`feat(accounts): explicar permisos efectivos`).
- Commit de visibilidad BI: `96a789b3` (`feat(analytics): controlar visibilidad por dominio`).
- Commit de administración por rol: `d05c0180` (`feat(accounts): administrar visibilidad BI por rol`).
- Commit de resumen ejecutivo: `728e7f8c` (`feat(analytics): añadir resumen ejecutivo verificable`).
- Commit de filtros temporales: `d25382a1` (`feat(analytics): normalizar periodos y tendencias`).
- Commit de analítica de ventas: `cac9d076` (`feat(analytics): ampliar inteligencia de ventas`).
- Commit de analítica CRM/clientes: `2c5f58ad` (`feat(analytics): definir embudo CRM auditable`).
- Commit de flujos de inventario: `a18efa88` (`feat(analytics): auditar flujos de inventario`).
- Commit de analítica de facturación: `cb3e3dba` (`feat(analytics): separar inteligencia de facturacion`).
- Commit de UX e integridad documental: `7a94e6d2` (`fix(invoices): exigir autorizacion SRI verificable`).
- Commit de rendimiento analítico: `94cfb498` (`perf(analytics): consolidar consultas del panel`).
- Commit de infraestructura reproducible: `4200ad36` (`fix(nginx): cerrar borde reproducible`).
- Commit de regresiones integrales: `26d78fde` (`fix(qa): cerrar regresiones integrales R7`).
- Cambios del propietario preservados y excluidos: `.gitignore`, `AGENTS.md` y
  eliminación de `docs/ui/reference-v2.png`.
- Riesgos externos heredados sin cambio: D-025, D-010, staging real, DNS/TLS,
  proveedores, capacidad formal, pentesting autorizado, beta humana, revisión
  jurídica y aceptación empresarial.
- No se iniciaron pruebas humanas, VINOVA LAB, despliegues ni cambios reales de
  firewall/DNS.
- Remoto verificado sin publicar: `origin/integration/lite-pro` permanece en
  `d7b5392d`; la rama local está **0 detrás / 26 delante**. No se hizo push
  porque esta misión no concedió autorización expresa de publicación.
- Estado del candidato: **R7 técnicamente cerrado en QA local**, no
  `PRODUCTION READY`. Permanecen los gates externos y humanos indicados abajo.

## Próxima acción exacta / Exact next action

Ejecutar, con autorización final separada, la revisión visual manual del
propietario y las pruebas humanas por roles; después beta real, staging con
DNS/TLS/proveedores, aceptación empresarial y jurídica y autorización
productiva. VINOVA LAB continúa reservado para su campaña específica. Publicar
los 26 commits solo tras autorización explícita y una comprobación fast-forward
inmediatamente anterior al push.

## Actualización R12.1 — identidad oficial VINOVA

### Bloque y estado

- Bloque: implementación definitiva del logotipo, limpieza de identidad visible,
  navegación principal y evidencia académica.
- Estado: **cerrado en QA local**; no implica `PRODUCTION READY`, revisión visual
  humana, beta, aceptación empresarial ni autorización productiva.
- HEAD de partida: `b374480000c97a50e7672570efdcc21f3e166cdb` en
  `integration/lite-pro`. Commit funcional: `7c9b8228d530c2d6d6d9145080faaf96f02cc28b`
  (`feat(ui): adoptar identidad oficial VINOVA`). Publicado por fast-forward en
  `origin/integration/lite-pro`; divergencia posterior: **0 delante / 0 detrás**.

### Cambios y mediciones

- `static/img/branding/VINOVA.svg` quedó como fuente oficial compartida en
  portal público, login, Staff, portal privado, errores y metadatos visibles.
  SVG validado: `viewBox="0 0 2048 682"`, SHA-256
  `53E68B2D8150F3995AE06B25C2E4D54E5EC412C548DC863F7942A7DC4A849A7E`.
- La identidad visible se normalizó a `VINOVA`; se preservaron los literales
  internos de compatibilidad de manifiestos de backup y los textos SRI fuera de
  alcance. No se activaron integraciones ni se generaron datos persistentes.
- Navegación pública principal final: Inicio, Vehículos, Repuestos cuando está
  habilitado, Agendar, Instituciones y Contacto. Servicios permanece en el
  contenido de inicio y `/servicios/`; Nosotros permanece en el pie y
  `/nosotros/`.
- Geometría conservada: header público 85 px en escritorio y 64 px hasta 1180
  px; sidebar Staff 240 px; sidebar portal 260 px. El logo completo mide 209,11
  × 40 px en público, 199 × 40 px en Staff, 125,72 × 40 px en Staff móvil,
  133,03 × 39 px en portal y hasta 371,95 × 48 px en login.
- La verificación automatizada cubrió 320, 390, 768, 1024, 1366, 1440 y 1920
  px sin desbordamiento horizontal ni solapamiento del logotipo.

### Pruebas y evidencia

- Regresión focalizada Django: **32 passed**. `manage.py check`: sin issues;
  `makemigrations --check --dry-run`: sin cambios; `collectstatic --dry-run`:
  251 archivos, incluido el SVG oficial.
- Playwright R12.1: Chromium, Firefox y WebKit **1 passed** cada uno; el último
  Chromium para evidencia académica aprobó en **56,32 s**. Las tres familias
  verificaron carga, proporción, contención, enlaces, navegación y geometría.
- Ruff, auditor bilingüe estricto y `git diff --check`: **PASS**. El auditor
  registró 686 módulos Python, 240 HTML, 54 CSS, 8 JavaScript y 74 archivos
  operativos sin faltantes.
- `VINOVA_IMAGENES_TESIS/` conserva exactamente **20 PNG**. Solo se regeneraron
  `03`, `04`, `05`, `06`, `07` y `17`; las otras 14 evidencias históricas no se
  modificaron. Las versiones previas quedan recuperables en
  `run/r12-1/thesis-backup/` y el ZIP preexistente no se sobrescribió.

### Riesgos, bloqueos y próxima acción

- No se detectaron vulnerabilidades nuevas ni cambios de permisos, datos,
  modelos, migraciones, SRI o integridad financiera en este bloque visual.
- Se preservaron y excluyeron los cambios del propietario en `.gitignore`,
  `AGENTS.md`, la eliminación de `docs/ui/reference-v2.png`, el ZIP académico y
  la carpeta de imágenes académicas.
- Próxima acción exacta: revisión visual manual del propietario y pruebas
  humanas por roles bajo autorización separada; después continúan los gates
  externos ya documentados. No desplegar a producción desde este cierre local.

## Actualización R13 — validación integral definitiva

### Bloque y estado

- Bloque: certificación funcional, seguridad, rendimiento, continuidad y tablas
  académicas sobre `integration/lite-pro`.
- Estado: **validación técnica local completada para el alcance documentado**;
  no implica `PRODUCTION READY`, beta humana, autorización SRI, aceptación
  jurídica/empresarial ni despliegue.
- Commits funcionales: `6d5df449` (`fix(qa): estabilizar certificacion integral
  R13`) y `38a3395c` (`fix(security): endurecer superficie publica R13`).

### Resultados

- Backend final: **2.997 passed, 66 skipped, 0 failed** en 156,65 s. E2E:
  **156/156** entre Chromium, Firefox y WebKit, sin fallos ni skips.
- Django checks, migraciones, Ruff, auditor bilingüe y templates Nginx: PASS.
- ZAP pasivo: 132 URL, 0 FAIL; se corrigieron CSRF HttpOnly de producción,
  versión Nginx, CORP y SRI de MapLibre. pip-audit: 55 dependencias y 0 CVE;
  Gitleaks: 0 en 440 commits.
- Trivy final: aplicación con 13 CVE High únicas sin versión fija informada;
  Nginx/PostgreSQL/Redis y secretos de imagen: 0. Bandit conserva 2 High por
  RSA-SHA1 en el módulo tributario OFF. Ocho posibles secretos locales fueron
  clasificados sin exponer valores; no existe exposición demostrada.
- k6/Gunicorn reutilizado: 25 VU, 745 solicitudes, 20,943 req/s, p95 1.595,90
  ms, p99 4.243,04 ms y 0 errores. Restore aislado reutilizado: 19,549 s con
  integridad verificada.
- El 85 % de satisfacción no tiene muestra ni respuestas: **NO MEDIDO**. Hay
  252 casos humanos pendientes y se definió un instrumento de encuesta.

### Riesgos, evidencia y próxima acción

- Informe único: `docs/qa/VALIDACION_INTEGRAL_VINOVA.md`. Evidencia pesada
  permanece privada/ignorada en `run/r13/`, `private/qa_reports/` y el LAB.
- Cambios del propietario preservados y excluidos: `.gitignore`, `AGENTS.md`,
  eliminación de `docs/ui/reference-v2.png`, ZIP y carpeta académica.
- Próxima acción exacta: obtener parche Debian o decisión formal sobre las 13
  CVE High; validar staging real/DNS/TLS/proveedores y restore; después ejecutar
  revisión visual, beta, encuesta, aceptación empresarial/jurídica y sólo con
  autorización separada considerar producción.
