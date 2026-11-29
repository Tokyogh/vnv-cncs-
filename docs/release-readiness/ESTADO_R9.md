# VINOVA PRO — Estado activo R9

> **Propósito:** mantener el único checkpoint ejecutable de R9 durante las
> correcciones derivadas de la revisión humana posterior a R8. **Alcance:**
> implementación en `integration/lite-pro`, sin staging ni producción.
> **Audiencia:** propietario, Ingeniería, QA, Seguridad y Operaciones.
> **Actualización:** 28-nov-2026.

## Estado del bloque

- Bloque actual: `R9-18` — cierre automatizado integral del candidato.
- Estado global R9: **QA integral aprobada; cierre técnico local certificado**.
- Candidato evaluado: `a644f03e` (`fix(r9): cerrar regresiones del candidato
  integral`).
- Este resultado no equivale a autorización de staging, aceptación humana ni
  `PRODUCTION READY`.
- Bloque: `R9-01 / R9-13` — visibilidad comercial multisucursal y resumen de
  vehículos.
- Estado: **implementado, validado y registrado**.
- Commit técnico: `5363c68a` (`feat(r9): habilitar consulta vehicular
  multisucursal`).
- Base verificada: `618c95f1`, idéntica a
  `origin/integration/lite-pro` antes de iniciar R9.
- `Correciones.docx` no está disponible en el repositorio. Se aplicó la
  especificación textual de R9 sin afirmar revisión de sus capturas.

## Cambios y defectos corregidos

- La causa del inventario vacío era el uso del alcance operativo de sucursal
  también para toda consulta Staff.
- Un usuario con permiso vehicular ahora consulta unidades `Disponible` o
  `Reservado` de sucursales activas de la misma compañía. Conserva todos los
  estados de sus propias sucursales autorizadas.
- Los filtros distinguen todos los vehículos visibles, mis sucursales y otras
  sucursales. El selector de sede solo admite sucursales activas de la compañía
  correspondiente.
- Las unidades de otra sede muestran modelo, precio, ubicación y estado real,
  pero no VIN, placa, código interno ni enlace a la ficha operativa.
- Detalle, edición, publicación, multimedia, API de mutación y servicios siguen
  bajo el selector estricto por sucursal; la ampliación de lectura no otorga
  autoridad administrativa.
- Las tarjetas de estado filtran el listado, preservan los demás parámetros y
  exponen selección accesible. Se separaron ocultos y archivados.
- No existe traslado vehicular entre sucursales. El flujo de inventario mueve
  artículos y el flujo `CustomerVehicle` transfiere titularidad; no se reutilizó
  ninguno con semántica incorrecta ni se creó automatización nueva.

## Diagnóstico de datos local

- 6 vehículos no eliminados: 3 disponibles y publicados en una única sucursal
  activa; 3 archivados sin sucursal.
- El diagnóstico usó únicamente agregados. No registró VIN, placas, clientes ni
  otros datos personales.
- Todos los servicios Docker locales estaban saludables durante la consulta.

## R9-17 — Política de respaldos

- Estado: **implementado, validado y registrado**.
- Commit técnico: `94f1a9d4` (`fix(r9): alinear politica de respaldos con
  ejecucion real`).
- Existe un planificador real de Celery Beat que evalúa la política cada cinco
  minutos, pero solo crea backups si `VINOVA_AUTOMATED_BACKUPS_ENABLED=True`.
  La opción continúa OFF por defecto y editar la política no la activa.
- Se corrigió una inconsistencia funcional: las tareas programadas guardaban
  `include_media` e `include_private`, pero ejecutaban ambos componentes juntos.
  La creación programada ahora respeta de forma independiente base de datos,
  multimedia y archivos privados; los backups manuales conservan su tipo
  explícito.
- La configuración rechaza retención menor a 7 o mayor a 3650 días, políticas
  sin componentes, una política automática principal sin base de datos y una
  copia externa obligatoria sin descripción de custodia.
- El servicio exige `continuity.manage` global además de la protección de la
  vista. Los cambios siguen auditándose como sensibles.
- La interfaz ofrece «Configurar política de respaldos» y distingue frecuencia
  declarativa, activación de entorno, destino externo informativo y capacidades
  no controladas (WAL/PITR, proveedor externo y restauración).
- No se añadió frecuencia quincenal: el planificador solo soporta manual,
  diaria, semanal y mensual; cambiar RPO/RTO requiere decisión operativa.
- Estado local observado mediante agregados: política diaria, 30 días, base +
  multimedia + privados, automatización OFF, copia externa requerida sin
  destino configurado, un registro con último éxito y cero backups verificados.
- Pruebas de continuidad: **27 passed**. Playwright del flujo de privacidad,
  seguridad y continuidad: **1/1 Chromium, 1/1 Firefox y 1/1 WebKit**, con
  validación responsive a 390 y 1440 px.
- Ruff, Django check, migraciones en seco y `git diff --check`: **PASS**. No hay
  migraciones ni dependencias nuevas.

## R9-07 / R9-08 / R9-09 — Citas Staff

- Estado: **implementado y validado** en `ae01daaa` (`feat(r9): refinar
  gestion de citas staff`).
- «Nueva solicitud» ocupa una acción principal visible en la bandeja cuando el
  usuario posee `appointments.manage`; la configuración continúa separada.
- Los cuatro KPI son enlaces accesibles y conservan búsqueda/sucursal. El KPI
  «Requieren atención» agrupa pendiente, en contacto, esperando cliente y
  reprogramación propuesta mediante un filtro validado por el formulario.
- La alta preselecciona la sucursal activa del usuario sólo si pertenece al
  alcance `appointments.manage`; si existe una única sede autorizada usa esa
  sede. Los roles globales conservan selección multisucursal.
- El `ModelChoiceField` limita y vuelve a validar en backend cualquier sucursal
  enviada; una opción manipulada fuera del alcance sigue siendo rechazada.
- Regresión completa de citas: **16 passed, 1 skipped**. El skip corresponde a
  la carrera PostgreSQL reservada para el perfil transaccional; Ruff del módulo,
  Django check y `git diff --check`: **PASS**.

## R9-10 — Notificaciones recientes

- Estado: **implementado y validado** en `c8c38468` (`feat(r9): agregar panel
  de notificaciones recientes`).
- Staff y portal cliente disponen de un panel nativo desplegable con las seis
  notificaciones recientes, contador, estado nueva/leída y acceso «Ver todas».
- La interacción usa `details/summary`, etiquetas accesibles, foco visible y
  adaptación al ancho móvil; el listado completo permanece como destino
  independiente.
- El panel Staff consulta exclusivamente destinatarios `user=request.user`; el
  portal combina únicamente el cliente autenticado y su propia cuenta. Excluye
  mensajes archivados, eliminados o no enviados.
- Se corrigió además el contador Staff para aplicar los mismos estados reales y
  evitar avisos fantasma de mensajes archivados/eliminados.
- Regresión focal de notificaciones y portal: **17 passed, 1 skipped**. El skip
  es la carrera PostgreSQL de idempotencia; Ruff, Django check y
  `git diff --check`: **PASS**.

## R9-11 / R9-12 / R9-14 — Navegación, perfiles y dashboards

- Estado: **implementado y validado** en `cf9267b0` (`feat(r9): simplificar
  portales y dashboards`).
- La navbar pública eliminó «Nosotros» como destino redundante; la sección
  permanece accesible desde Inicio y ahora también desde el footer.
- El sidebar Staff dejó de duplicar destinos en «Recientes» y ya no muestra la
  versión técnica ni una etiqueta «Stable». Favoritos y paleta autorizada se
  conservan.
- Las vistas locales se presentan como «Filtros guardados en este navegador» y
  «Guardar filtros», aclarando alcance, persistencia y finalidad.
- El perfil Staff ahora se renderiza dentro del área interna. Un usuario con
  roles Staff y cliente mantiene perfiles separados y accesibles mediante sus
  respectivos avatares; la actualización del avatar regresa al portal que
  originó la acción.
- El perfil cliente incorpora accesos directos a contraseña, MFA y sesiones sin
  retirar edición de contacto, verificación ni fotografía.
- Cada bloque KPI del dashboard enlaza a su listado autorizado. Se eliminó la
  acción rápida duplicada del hero y se conservaron estados vacíos y tareas
  accionables.
- VINOVA BI queda documentado como solución principal. Power BI continúa como
  adaptador de solo lectura, opcional, desacoplado y sin runtime nuevo.
- Regresiones focales de dashboard, avatar y portal: **56 passed, 1 skipped**;
  prueba multirrol adicional: **1 passed**. Ruff, Django check, migraciones en
  seco y `git diff --check`: **PASS**. El check de migraciones conserva la
  advertencia conocida del hostname Docker `db` desde el host.

## R9-18 — Correcciones del candidato integral

- Estado: **corregido y aprobado por la certificación automatizada integral**.
- La primera corrida oficial `release` usó PostgreSQL aislado y los tres
  motores. Terminó con 11 controles aprobados y 6 fallidos, por lo que no se
  aceptó como cierre ni se sustituyó por reintentos focales.
- Se limitó `FOR UPDATE` al registro principal de la cita; PostgreSQL ya no
  intenta bloquear el lado nullable del `LEFT JOIN` a sucursal o cliente.
- Los gates reproducibles de Nginx ahora verifican la revisión realmente fijada
  `libxml2=2.13.9-r5`, en coherencia con el Dockerfile y sin rebajar el pin.
- Los contratos E2E se alinearon con decisiones R9 ya autorizadas: «Nosotros»
  permanece fuera de la navbar y el bloque Staff «Recientes» permanece
  retirado. Favoritos y paleta siguen bajo prueba.
- El hero de servicios, imagen principal de esa ruta, se carga con prioridad
  alta y sin `lazy loading`. Esto elimina la carrera de decodificación y evita
  diferir el contenido visual principal.
- La campana del portal cumple un blanco táctil de 44 px. El panel cerrado se
  oculta explícitamente y los textos de accesos rápidos permiten contracción de
  grid en WebKit sin desbordar a 320 px.
- El helper responsive ahora registra texto y clase padre del elemento que
  desborda, mejorando el diagnóstico sin relajar el criterio.
- Backend PostgreSQL y release estático: **27 passed**. Chromium focal público
  + portal: **17 passed**. WebKit portal: **2 passed**. WebKit F20 + F21:
  **2 passed** en 10:31. Auditor bilingüe estricto y Ruff: **PASS**.
- La repetición oficial de `scripts/qa-release.cmd` concluyó en **PASS** sobre
  PostgreSQL aislado: **17 controles aprobados, 0 advertencias, 0 fallos y 0
  omitidos**, en 5.452,214 s. El informe es
  `private/qa_reports/qa-a5d0c09077c84e99b87b8e3f9f2f300c.json` y su HTML y
  ZIP conservan el mismo identificador.
- Smoke: **58 passed**. Suite completa: **2989 passed, 55 skipped, 2 warnings**
  en 379,87 s. Los skips pertenecen al diseño conocido de la suite; las dos
  advertencias proceden del caso negativo que usa el hostname intencionalmente
  inválido `database.example.invalid` al comprobar el rechazo de una
  contraseña Redis incoherente.
- Playwright: **153 passed, 0 failed, 0 skipped**: 51 Chromium, 51 Firefox y 51
  WebKit. Se validaron también Ruff, Django check, drift de migraciones,
  OpenAPI, dependencias, Nginx, JavaScript, empaquetado y readiness de base.
- El campo `source_commit` del informe quedó vacío porque el contenedor aislado
  no recibió metadatos Git; el HEAD verificado antes y después de la corrida fue
  `a644f03e`. Esta limitación de trazabilidad queda explícita y no se inventó un
  valor dentro de la evidencia inmutable.
- `pip-audit 2.10.1` sobre `requirements/production.lock`: **0
  vulnerabilidades conocidas**. Gitleaks 8.30.1 sobre un archivo de `HEAD` que
  excluyó expresamente `nd.txt` y `web_carros/`: **0 filtraciones** en 12,97 MB.
  Semgrep y Trivy no formaron parte de este cierre porque sus CLI no estaban
  disponibles en el host; no se atribuyen resultados no ejecutados.

## Pruebas y controles

- Regresión vehicular focal y de integridad de alcance: **24 passed**.
- Repetición del módulo de búsqueda tras hacer accionables los KPI: **10
  passed**.
- Suite completa de `apps/vehicles/tests`: **67 passed, 1 skipped**. El skip es
  el escenario E2E reservado al runner dedicado.
- Playwright del módulo Vehículos: **2/2 Chromium, 2/2 Firefox y 2/2 WebKit**;
  cubre 320, 390, 768 y 1440 px, filtro por alcance, KPI seleccionado,
  aislamiento de acciones, ausencia de VIN externo y ausencia de overflow.
- El primer arranque E2E detectó que el sondeo de imagen inexistente del wrapper
  PowerShell se convertía en excepción antes del build. Se sustituyó por un
  listado filtrado silencioso; la imagen QA se reconstruyó y los tres motores
  aprobaron. Dos fallos posteriores fueron ambigüedades de selectores de la
  prueba nueva; se corrigieron sin relajar expectativas funcionales.
- Cobertura añadida: consulta A→B, estados disponible/reservado, exclusión de
  vendidos/ocultos externos, filtros por alcance, ocultación de identificadores,
  rechazo de detalle/edición/API externos y aislamiento entre compañías.
- Primera invocación Pytest: no ejecutó pruebas porque el `.env` local habilita
  el selector QA fuera del perfil de tests. Se repitió con
  `VINOVA_QA_PROFILE_LOGIN_ENABLED=0` solo en el proceso, sin modificar el
  entorno del propietario.
- Migraciones: ninguna. Dependencias: ninguna.

## Riesgos, límites y preservación

- Ruff focalizado, Django check, migraciones en seco, auditor bilingüe estricta
  y `git diff --check`: **PASS**. El host conserva la advertencia conocida de
  que `db` solo resuelve dentro de Docker al consultar el historial migratorio.
- El riesgo SHA-1 preexistente de SRI continúa no aceptado; SRI sigue OFF.
- La revisión humana final, beta real, aceptación empresarial/jurídica,
  staging y producción siguen pendientes y fuera de este cierre local.
- El JSON usa el campo de máquina `release_ready=true` para indicar aprobación
  del perfil automatizado. No constituye autorización productiva ni sustituye
  las validaciones externas reservadas.
- Cambios locales del propietario preservados: `.gitignore`, `AGENTS.md` y la
  eliminación de `docs/ui/reference-v2.png`.
- `web_carros/`, `C:\VINOVA-COMERCIAL`, `nd.txt`, secretos y datos persistentes
  no fueron modificados.

## Próxima acción exacta

Crear y ejecutar `LAB-00` en un proyecto Docker independiente, con red,
almacenamiento efímero, recursos limitados y datos exclusivamente sintéticos;
registrar su línea base sin tocar los servicios locales del propietario.
