# F20 — Estado activo

## Estado inicial

- **Fase:** F20.0–F20.13 cerradas localmente; perfil QA `full` aprobado.
- **Rama:** `integration/lite-pro`.
- **HEAD inicial:** `7e8c779f491f4dd917d371a1dda66a0091b57dea`.
- **Upstream inicial:** siete commits por detrás del HEAD local y cero commits exclusivos remotos.
- **Cambios locales preexistentes:** `.gitignore`, `AGENTS.md` y eliminación de `docs/ui/reference-v2.png`.
- **Exclusiones:** `web_carros/`, comercial, instalador F18, main, merge y despliegue.

## Avances

- Leído el encargo F20 completo y verificados rama, remotos, upstream y estado.
- Auditado el rango pendiente: siete commits, sin cambios nuevos en
  `web_carros/` ni `nd.txt`, sin secretos detectados por Gitleaks y sin blobs
  ejecutables gigantes.
- Detectado que `nd.txt` ya estaba rastreado tanto en el HEAD local como en el
  remoto histórico. Se retiró solo del índice actual, conservando el archivo
  local ignorado y sin reescribir historial.
- Creado respaldo local ignorado del `AGENTS.md` previo a F20.
- Consolidada la versión compacta del propietario con SRI opcional, formato VNV
  real, línea base F16–F19 y rotación de credenciales históricas.
- Publicación fast-forward completada en `origin/integration/lite-pro`; local y
  remoto quedaron sincronizados en `a4e179f1743dc9be726828a8d5e1fd3362f0a9c0`.
- Clasificadas comunicaciones, citas, WhatsApp, archivos, onboarding, finanzas,
  inventario, SRI, responsive y Strix en `01-inventario-capacidades.md`.
- Revisada Strix 1.7.0 (Apache-2.0): no se ejecuta sin credencial LLM QA,
  proveedor aprobado y política explícita de transferencia de datos.
- Extendidas las notificaciones con vista previa, entregas externas idempotentes,
  preferencias de correo/WhatsApp, consentimiento promocional, reintentos
  acotados, recuperación por Celery y callbacks HMAC anti-replay.
- Correo y WhatsApp permanecen desactivados por defecto. QA utiliza únicamente
  el adaptador en memoria; no se contactaron destinatarios ni proveedores reales.
- Verificación focalizada: 27 pruebas aprobadas y una omitida por condición de
  entorno; `manage.py check`, migraciones y Ruff sin errores.
- Añadida cuarentena opt-in para documentos y recursos, verificación de
  integridad, adaptador ClamAV limitado a loopback, reintentos y bloqueo de
  liberación mientras no exista evidencia limpia.
- CDR no se simula: si la política lo exige sin proveedor homologado, la
  inspección termina en error y el archivo permanece bloqueado.
- Verificación de archivos: 45 pruebas aprobadas y una omitida; no se ejecutó
  un daemon ClamAV real ni un proveedor CDR externo.
- Incorporado onboarding calculado por sucursal: ocho requisitos operativos,
  SRI opcional fuera del porcentaje y selector limitado por RBAC.
- Incorporado simulador financiero público con precio real del vehículo,
  amortización francesa en `Decimal`, redondeo al centavo y derivación al CRM
  existente; la simulación no se persiste ni afirma aprobación.
- Verificación focalizada de onboarding, catálogo, finanzas, CRM y centro
  empresarial: 33 pruebas aprobadas y 3 omitidas.
- Añadida inteligencia de inventario con antigüedad desde alta, umbral opcional
  de baja rotación, salidas confirmadas y margen potencial de repuestos basado
  exclusivamente en precio/coste/stock registrados y alcance por sucursal.
- El coste vehicular no existe en el modelo y no se inventa; tampoco se consulta
  mercado externo. El adaptador de precios permanece desactivado.
- Verificación del bloque analítico: 5 pruebas aprobadas; Ruff y Django check
  sin errores.
- Cerrado SRI por defecto a nivel de instalación y empresa; oculto en la
  navegación y denegado por URL/API mientras está OFF.
- Eliminada la edición del estado SRI desde el formulario. El backend calcula
  borrador/listo para pruebas y producción permanece bloqueada por defecto.
- Añadidos borrador tributario separado de `InvoiceRecord`, reserva
  transaccional e idempotente del secuencial, clave de acceso de 49 dígitos y
  XML sin firma con huella SHA-256.
- Verificación focalizada SRI/alcance global: 12 pruebas aprobadas; check,
  migraciones y Ruff sin errores.
- Añadida matriz Chromium F20 sobre 16 rutas públicas, cliente, Staff y
  administración en 320, 360, 375, 390, 430, 768, 1024 y 1440 px.
- Corregido el desbordamiento real de la bandeja de notificaciones del portal a
  320 px; cabecera, filtros, acciones y metadatos ahora se apilan sin ampliar el
  lienzo.
- La ejecución final recorrió 128 combinaciones y generó 72 capturas limpias:
  una prueba E2E aprobada en 140,09 s, sin overflow, controles sin etiqueta,
  targets táctiles menores a 24 px, pérdida de foco ni errores JS.
- Enlazados los eventos transaccionales de citas al canal correo respetando la
  preferencia del cliente, la cola idempotente y el proveedor cerrado por
  defecto.
- Verificado el ciclo solicitud, confirmación, reprogramación y aceptación con
  cuatro correos en `locmem`; el proveedor queda en aceptado, nunca entregado.
- Suite focal citas/notificaciones/portal: 24 aprobadas y 2 omitidas localmente
  por requerir PostgreSQL concurrente. E2E Chromium F19: 2 aprobadas en 74,90 s.
- Creada la guía operativa `CONFIGURAR-SRI-VINOVA.md`, actualizadas arquitectura,
  módulos, configuración, permisos e índices, y añadido un mapa F20 con captura
  real del onboarding por sucursal.
- El primer perfil `full` reprodujo locks PostgreSQL inválidos sobre relaciones
  anulables, 30 consultas N+1 en analítica y expectativas obsoletas del arnés.
  Se corrigieron locks, etiqueta precargada, conteo de escenarios, diagnóstico
  responsive y expectativa SRI OFF.
- Regresión focal PostgreSQL: 37 aprobadas. E2E focal roles/F19: 4 aprobadas.
- Perfil `full` final: 9/9 pasos; 2.791 pruebas PostgreSQL aprobadas, 38
  omitidas y 2 advertencias de un test negativo; 37 E2E Chromium aprobadas.
  Duración total: 1.181,658 s.

## Bloqueos y límites

- Las credenciales anotadas históricamente deben rotarse; un commit de borrado
  no elimina blobs de commits anteriores.
- La referencia visual móvil no está disponible como imagen independiente en
  el contexto actual; la comparación exacta queda pendiente si no aparece un
  recurso accesible durante el inventario.

## Próxima acción

Conservar este candidato en `integration/lite-pro` y cerrar los gates externos
antes de cualquier promoción: proveedores, SRI oficial, CDR/ClamAV, perfil
`release`, staging, revisión jurídica, aprobación visual y beta humana.
