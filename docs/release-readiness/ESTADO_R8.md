# R8 — Checkpoint activo / Active checkpoint

> **Propósito.** Punto único de reanudación de R8 para desarrollo, QA y
> responsables del producto. Conserva las garantías verificadas de R7 y no
> autoriza pruebas humanas, VINOVA LAB, staging ni producción.

Actualizado: 2026-11-27. Rama: `integration/lite-pro`. HEAD publicado al iniciar el cierre: `ed2754f8`.

## Estado de bloques / Block status

| Bloque | Estado | Resultado o siguiente control |
|---|---|---|
| R8-00 Reconocimiento selectivo | PASS | Repositorio, rama, remoto, árbol local, R7 y superficies afectadas verificados |
| R8-03 Registro público | PASS | Cliente autoservicio activo, Staff denegado, activación y retorno seguro verificados |
| R8-04 Agendamiento flexible | PASS | Solicitud sin sede, residencia separada, asignación global y confirmación con disponibilidad verificadas |
| R8-05 Contacto simplificado | PASS | Seis motivos claros, sin entrevista comercial, prefill y asociación por ownership verificados |
| R8-06 Teléfono internacional | PASS | 245 regiones, Ecuador por defecto, E.164 y contratos API/UI verificados |
| R8-07 Provincia y ciudad | PASS | 24 provincias, 222 ciudades/cantones, dependencia progresiva y validación backend verificadas |
| R8-08/09 Navegación pública y móvil | PASS | Inicio explícito, destinos por sesión, drawer accesible y matriz responsive verificados |
| R8-10 Contenido público | PASS | Superficies públicas sin instrucciones internas, técnicas, QA ni afirmaciones comerciales no verificadas |
| R8-12 Catálogo responsive | PASS | Búsqueda prioritaria, filtros, orden, tarjetas, imágenes y paginación verificadas en 320–1440 px |
| R8-13 Detalle de vehículo | PASS | Galería principal, miniaturas, resumen, acciones y pestañas adaptadas sin deformación |
| R8-14 Servicios y postventa | PASS | Disponibilidad explícita, categorías separadas, fotografía y acciones responsive verificadas |
| R8-15 Nosotros | PASS | Identidad, datos corporativos, cifras y sucursales derivados solo de registros públicos reales |
| R8-01/02 Hero y responsive | PASS | Una imagen protagonista, sin indicadores de carrusel ficticios y sin distorsión en 320–1440 px |
| R8-16 Portal cliente | PASS | Información y acciones reales, multimedia derivada, módulos por flag y controles móviles verificados |
| R8-17 Consolidación visual | PASS | Estilos públicos trasladados a módulos, reglas huérfanas corregidas y duplicación comprobable retirada |
| R8-11 Acceso QA temporal | PASS | Selector cerrado, cuentas sintéticas, permisos reales, auditoría y denegación fuera de QA verificados |
| R8-18 Pruebas automatizadas | PASS | Pytest integral y Playwright 50/50 en Chromium, Firefox y WebKit; defectos corregidos y regresiones repetidas |
| R8-19/20 Documentación y continuidad | PASS | Evidencia, decisiones, riesgos y siguiente acción consolidados en este checkpoint único |
| R8-21 Límites | PASS | Pruebas humanas y VINOVA LAB no iniciados; staging y producción excluidos |
| R8-22 Cierre técnico | PASS CON RIESGO EXTERNO | Candidato R8 cerrado localmente; SHA-1 preexistente de SRI impide afirmar preparación productiva |

## Avance actual / Current progress

- El registro existente ya crea una cuenta inactiva, un expediente nuevo y
  exclusivamente el rol real `cliente`; la activación por correo es de un solo
  uso y la continuidad usa una redirección local validada.
- Se identificó como causa del bloqueo el valor histórico
  `allow_client_registration=False`, no una dependencia técnica de cuentas
  Staff.
- R8 cambia el valor predeterminado a activo y migra instalaciones existentes,
  conservando el interruptor empresarial para respuesta a incidentes.
- El login público deja de promocionar CRM, panel de trabajadores o arquitectura
  interna y conserva el destino de retorno al alternar entre login y registro.
- La regresión inyecta `role=owner`, `is_staff` e `is_superuser` y comprueba que
  la cuenta conserva únicamente el rol `cliente` y ninguna capacidad interna.
- La solicitud del cliente admite sucursal preferida vacía y conserva provincia
  y ciudad como datos de residencia independientes; nunca se infiere una sede.
- Las solicitudes sin sucursal solo son visibles y asignables por personal con
  alcance global. La asignación queda en historial, auditoría y notificación.
- Confirmación y reprogramación rechazan toda solicitud sin sede real; después
  de asignarla se vuelven a validar alcance, vehículo, disponibilidad y cupo.
- El contacto general solicita solo identidad, medios de respuesta, ubicación,
  motivo y mensaje. Presupuestos y fecha estimada permanecen disponibles en el
  CRM interno, pero se ignoran incluso si se inyectan en el POST público.
- Las consultas autenticadas precargan el perfil propio y se asocian únicamente
  mediante `Customer.account`; cambiar el teléfono de la consulta no altera el
  expediente ni apropia clientes existentes.
- El campo telefónico compartido muestra país, bandera ISO y prefijo, conserva
  el nombre histórico del input y funciona sin JavaScript; Ecuador es el valor
  predeterminado y la lista procede de 245 regiones de `phonenumbers`.
- Formularios y serializers normalizan nuevas entradas válidas a E.164. El
  normalizador conserva `+` y no existe migración masiva de números históricos
  ambiguos; estos se presentan sin reescribir su valor persistido.
- Registro, perfil, contacto, clientes y citas reutilizan el catálogo geográfico
  ecuatoriano versionado. Provincia y ciudad/cantón se conservan separadas de
  la sucursal preferida y de la sede confirmada para una cita.
- El navegador filtra las 222 opciones por provincia y permite buscarlas. Sin
  JavaScript se mantienen todas las opciones en un `select` nativo; formularios
  y APIs rechazan pares parciales o incoherentes y conservan sin reescritura una
  pareja histórica preexistente cuando no se modifica.
- La cabecera pública ofrece Inicio explícito y conserva catálogo, repuestos
  cuando están habilitados, servicios, agendamiento, información institucional
  y contacto. El destino activo es único y el logotipo sigue enlazando a Inicio.
- Visitantes ven registro solo cuando el interruptor empresarial está activo e
  inicio de sesión siempre disponible. Clientes obtienen portal, perfil,
  vehículos, citas y configuración; el personal autorizado accede a su espacio
  de trabajo sin anunciar arquitectura administrativa en la superficie pública.
- El drawer móvil incluye marca, cierre visible, controles táctiles, trampa y
  devolución de foco, Escape, overlay y bloqueo del scroll. La transición de
  visibilidad se corrigió para que el foco llegue al cierre al abrirlo.
- Inicio, catálogos, fichas, servicios, instituciones, contacto, citas, acceso,
  registro, recuperación, privacidad y errores ya no explican paneles, módulos,
  permisos, proveedores ni configuración técnica a visitantes. Los estados
  vacíos orientan a contacto o reintento sin describir tareas administrativas.
- El perfil nombra el destino autorizado como espacio de trabajo y conserva la
  seguridad y el detalle real de accesos sin promocionar la operación interna.
  Los errores públicos ofrecen retorno seguro y ayuda de la concesionaria.
- Se retiraron afirmaciones no derivadas de configuración sobre taller propio,
  garantía y repuestos originales; la comunicación ahora invita a consultar
  servicios, compatibilidad, precio y disponibilidad reales.
- El login local QA resuelve un mapa cerrado de códigos de rol a cuentas
  sintéticas, muestra únicamente los nombres de roles reales y no expone
  usuarios, IDs ni contraseñas al navegador. El acceso conserva el backend de
  sesión, RBAC, MFA pendiente y auditoría; nunca altera roles existentes.
- La activación exige un entorno local autorizado, mapa no vacío, cuenta `qa-*`,
  correo `.invalid`, un solo rol real con permisos y, para cliente, expediente
  sintético activo. `DEBUG` ya no es requisito, por lo que Portable conserva
  `DEBUG=False`. Staff, superusuarios, Owner real, staging, producción,
  perfiles arbitrarios y alcances de sucursal incoherentes se rechazan por defecto.
- El aprovisionamiento temporal valida sin escribir salvo `--apply`, crea
  contraseñas inutilizables y rechaza cuentas existentes que exigirían reparar
  identidad, rol o sucursal. La retirada previa a un release comercial quedó
  documentada por configuración, ruta, archivos y datos sintéticos.
- El catálogo prioriza búsqueda en móvil, mantiene filtros y orden accesibles,
  compacta categorías mediante desplazamiento horizontal y conserva acciones,
  precio, disponibilidad y características reales en tarjetas sin desbordes.
  La paginación preserva los filtros validados y ya no propaga IDs, precios o
  años numéricos malformados capaces de provocar errores del servidor.
- La imagen editorial central del catálogo y la primera fotografía real reciben
  prioridad de carga; el resto conserva carga diferida y derivados responsive.
  En la ficha móvil la fotografía principal precede a las miniaturas, luego se
  presentan nombre, estado, precio, acciones, características y galería; las
  pestañas permanecen navegables y no se duplican fotografías.
- Servicios y Nosotros permanecen disponibles aunque el directorio de sucursales
  esté desactivado. Servicio técnico, repuestos, agendamiento y postventa quedan
  separados y cada tarjeta indica si la disponibilidad se publica, se solicita
  o debe confirmarse; el catálogo de repuestos solo se enlaza si su flag está
  activo. Las acciones móviles cumplen 44 px tras corregir el defecto detectado.
- La portada filtra sucursales por `is_public`, estado y tipo público soportado;
  bodegas y sedes privadas no se cuentan ni se renderizan. Nosotros presenta
  únicamente razón social, RUC, dirección, horario, cifras del catálogo y puntos
  publicados reales. Los textos técnicos heredados se sustituyen solo cuando
  coinciden exactamente, preservando todo texto personalizado del propietario.
- El hero de Inicio conserva una única fotografía protagonista con `object-fit`
  controlado y prioridad LCP. Se retiraron los tres puntos decorativos que
  simulaban un carrusel inexistente, sin alterar las galerías reales del catálogo
  y de las fichas vehiculares.
- El portal cliente reemplaza métricas de postventa no disponibles por recuentos
  reales de documentos, añade seis accesos directos funcionales y oculta paneles
  de servicio cuando el módulo correspondiente está desactivado. Vehículos,
  ficha y dashboard solo entregan derivados públicos procesados; el original
  privado ya no aparece como URL directa.
- Los estilos de Servicios, Nosotros, sucursales y acciones públicas se
  consolidaron en `pages/home.css`. Se corrigieron una cabecera CSS inválida y
  reglas huérfanas heredadas en `pages.css`, preservando los componentes y los
  breakpoints vigentes.
- No se modificaron `web_carros/`, `C:\VINOVA-COMERCIAL`, secretos ni datos demo.
- El cierre integral impide que una sesión autenticada abra el registro público
  y cree una segunda cuenta; la regresión confirma el retorno seguro al perfil.
- Las pruebas E2E ahora declaran sus permisos sintéticos, localizan acciones
  públicas sin ambigüedad y sincronizan los POST de citas con su navegación.
  Firefox conserva evidencia de viewport cuando su captura de página completa
  se bloquea y WebKit puede ejecutarse por nodo con cierre a cargo del proceso.
- El build Nginx recuperó reproducibilidad al actualizar únicamente el pin
  retirado `libxml2 2.13.9-r3` a `2.13.9-r5`; Trivy validó la nueva imagen.
- No se añadieron migraciones ni dependencias Python o JavaScript en el cierre.
- Correcciones del cierre registradas en `d144f718`; el commit documental final
  queda identificado por el historial Git que contiene este checkpoint.

## Cambios locales del propietario preservados

- `.gitignore` modificado.
- `AGENTS.md` modificado.
- `docs/ui/reference-v2.png` eliminado.

## Pruebas / Tests

- `python -m pytest apps/accounts/tests/test_client_access.py -q` → **12 passed**.
- Ruff focalizado → **PASS**.
- `python manage.py check` → **0 issues**.
- `python manage.py makemigrations --check --dry-run` → **sin cambios**; el
  host advirtió que `db` solo resuelve dentro de Docker, sin invalidar el grafo.
- `python -m pytest apps/appointments/tests/test_appointments.py -q` →
  **13 passed, 1 skipped**; el skip es la carrera PostgreSQL reservada al perfil
  transaccional correspondiente.
- Playwright focalizado de solicitud sin sede → asignación → confirmación:
  **PASS Chromium, Firefox y WebKit**, incluyendo anchos 320, 360, 375, 390,
  430, 768, 1024 y 1440 px y controles etiquetados.
- Migración `appointments.0002_optional_branch_and_customer_location` aplicada
  correctamente al entorno Docker local; todos los servicios continúan activos.
- `python -m pytest apps/leads/tests/test_crm_v017.py -q` → **13 passed**.
- Contacto público y envío E2E → **2 passed** en cada uno de Chromium, Firefox
  y WebKit; migración `leads.0002_alter_lead_request_type` aplicada en Docker.
- Teléfonos: suite focalizada ampliada → **101 passed** y repetición de los
  módulos críticos → **54 passed**; flujo internacional E2E → **PASS** en
  Chromium, Firefox y WebKit.
- `pip-audit -r requirements/production.lock --disable-pip` → **0
  vulnerabilidades conocidas**. La imagen reconstruida con hashes y
  `phonenumbers==9.0.44` dejó web, worker y beat saludables; LAN respondió 200.
- Ubicación Ecuador: regresión focal integral → **121 passed, 1 skipped**; el
  skip corresponde a la carrera PostgreSQL ya documentada. Playwright del flujo
  provincia → ciudad → persistencia → **PASS Chromium, Firefox y WebKit**, con
  anchos 320, 360, 375, 390, 430, 768, 1024 y 1440 px.
- `python manage.py check`, migraciones en seco, Ruff, sintaxis JavaScript y
  `git diff --check` → **PASS**. El auditor bilingüe conserva dos faltantes
  preexistentes fuera del bloque, sin cabeceras web faltantes ni CSS inválido.
- Imagen LAN reconstruida sin modificar volúmenes: web, worker y beat
  **healthy**; `/leads/request/` respondió **200** con los selectores R8-07.
- Navegación móvil R8-09 → **PASS Chromium, Firefox y WebKit** en 320, 360,
  375, 390, 430, 768 y 1024 px; verifica marca, cierre, Inicio, accesos públicos,
  objetivos táctiles, foco, Escape, scroll lock y ausencia de desborde.
- Navegación autenticada y acceso autorizado → **2 passed** en Chromium; el
  menú de cuenta también cierra con Escape y devuelve el foco a su resumen.
- Matriz pública completa de rutas, temas y anchos 390–1440 px → **1 passed**
  en Chromium. Regresión de registro → **12 passed**; Ruff focalizado, Django
  check, migraciones en seco, JavaScript y `git diff --check` → **PASS**.
- Contenido público R8-10: regresiones de dashboard, catálogo, errores,
  instituciones, cuentas, contacto y citas → **74 passed, 1 skipped**; el skip
  es la carrera PostgreSQL ya registrada. Playwright recorrió 13 superficies
  públicas y error 404 → **1 passed** sin lenguaje interno o técnico prohibido.
- Auditor bilingüe estricto → **PASS**, incluidos los dos docstrings Python que
  permanecían pendientes; Ruff focalizado y `git diff --check` → **PASS**.
- Acceso QA temporal → **13 passed** en backend: cierre de entorno, mapa cerrado,
  CSRF, sesión, RBAC, auditoría, contraseña inutilizable, idempotencia y alcance
  de sucursal. Playwright → **PASS Chromium, Firefox y WebKit** en flujo móvil
  real de selector, login y dashboard; las credenciales no aparecen en el DOM.
- R8-11: Ruff focalizado, Django check, migraciones en seco, auditor bilingüe
  estricto y `git diff --check` → **PASS**. La advertencia del host sobre `db`
  corresponde a que ese nombre solo resuelve dentro de la red Docker.
- Catálogo, imágenes y Open Graph → **10 passed**; incluye parámetros hostiles,
  publicación segura y persistencia de filtros en paginación. Ruff focalizado,
  Django check y `git diff --check` → **PASS**.
- Catálogo y detalle responsive → **PASS Chromium, Firefox y WebKit** en 320,
  360, 375, 390, 430, 768, 1024 y 1440 px, sin overflow y con controles
  etiquetados. Galería multimedia y presupuestos RCT focales → **1 passed** en
  Chromium, incluida prioridad LCP, derivados públicos y orden móvil.
- Servicios, empresa, privacidad de sucursales y presupuesto de consultas →
  **27 passed**. Hero, cuatro categorías y contenido → **PASS Chromium, Firefox
  y WebKit**; matriz responsive adicional → **PASS** en los tres motores para
  320, 360, 375, 390, 430, 768, 1024 y 1440 px, sin overflow ni controles sin
  etiqueta. Se reprodujo y corrigió una altura táctil de 42 px a 44 px.
- Migración `enterprise.0006_public_copy_defaults_r8` aplicada correctamente al
  entorno LAN; todos los contenedores permanecen healthy y `/servicios/`
  responde 200 con Servicios y Nosotros presentes.
- Portal, cuentas, citas y dashboard ampliados → **203 passed, 3 skipped**; los
  skips corresponden exclusivamente a las carreras PostgreSQL ya registradas.
- Hero, Servicios, Nosotros y arquitectura móvil del portal → **2 passed** en
  cada uno de Chromium, Firefox y WebKit sobre 320, 360, 375, 390, 430, 768,
  1024 y 1440 px. Se verifica una sola fotografía hero, ausencia de indicadores
  ficticios, multimedia pública derivada, seis acciones reales, controles de
  44 px, ausencia de overflow y módulos condicionados por flags.
- Ruff focalizado, Django check, migraciones en seco, `git diff --check` y
  auditor bilingüe estricto → **PASS**. La advertencia del host al comprobar el
  historial de migraciones se limita al nombre Docker `db` fuera de esa red.
- Validación release integral → **2968 passed, 64 skipped**; los skips son los
  perfiles opcionales o PostgreSQL ya documentados. Los nueve gates estáticos,
  OpenAPI, Ruff, Django check y migraciones en seco aprobaron.
- Playwright integral consolidado desde JUnit → **Chromium 50/50, Firefox
  50/50 y WebKit 50/50**, sin failures, errors ni skips. WebKit se aisló por
  nodo debido a un bloqueo reproducible del controlador durante el cierre del
  navegador, sin cambiar las aserciones funcionales.
- Regresiones posteriores a los arreglos → registro **13 passed** y flujo F19
  completo **PASS** en Chromium y WebKit. La repetición focal adicional de
  Firefox se bloqueó en el controlador después de capturar el panel Staff y se
  interrumpió; la suite Firefox integral anterior permanece aprobada 50/50.
- `pip-audit` sobre `requirements/production.lock` → **0 vulnerabilidades
  conocidas**. Gitleaks → **416 commits, 0 fugas**.
- Trivy reproducible sobre Nginx → usuario `uid=101(nginx)`, **0
  misconfiguraciones** y **0 vulnerabilidades HIGH/CRITICAL corregibles**.
- Bandit integral finalizó sin errores de análisis, pero no queda limpio: **2
  HIGH, 23 MEDIUM y 3244 LOW**. Los dos HIGH son B324 por SHA-1 en la firma XML
  opcional SRI, introducidos antes de R8 en `91e1ac2f`; no se ocultan ni se
  aceptan como riesgo productivo.
- Ruff integral, Django check, migraciones en seco, auditor bilingüe estricto y
  `git diff --check` finales → **PASS**.
- Plataforma LAN → web, PostgreSQL, Redis, Mailpit, worker y beat **healthy**;
  `http://192.168.1.20:8000/` y localhost responden **200**.

## Riesgos y decisiones / Risks and decisions

- La activación pública solo concede `cliente`; campos HTTP inyectados de rol,
  Staff o superusuario no forman parte del formulario ni del servicio.
- No se enlazan expedientes por coincidencia de correo para evitar apropiación
  de cuentas de terceros.
- Las referencias visuales disponibles en el repositorio se usarán como base;
  el adjunto R8 no incluyó archivos de imagen adicionales.
- La ausencia de sucursal no amplía el alcance de roles por sede: deniega por
  defecto y exige permiso global hasta que exista una asignación explícita.
- La fuente geográfica es INEC `CGE 2025`, actualizada al 31-12-2024, y se
  contrastó con `MDG_OTC_2025_v1` de Datos Abiertos. Se excluyen «Isla» y la
  zona de estudio Juval porque no son provincias; Quito conserva el nombre
  ciudadano en vez de la denominación administrativa completa del distrito.
- El selector QA es deliberadamente temporal y está OFF por defecto. El entorno
  LAN local lo tiene habilitado mediante el `.env` ignorado por Git para la
  revisión del propietario; esa configuración y sus cuentas sintéticas no se
  publican ni equivalen a una capacidad apta para staging o producción.
- Bandit identifica SHA-1 en `apps/sri_integration/xml_signing.py` como riesgo
  alto. El código es anterior a R8, SRI sigue OFF y R8 no autoriza redefinir el
  perfil criptográfico tributario. El hallazgo queda **no aceptado** y bloquea
  promoción productiva hasta una revisión SRI específica con requisitos
  oficiales vigentes y regresión de firmas.
- Las pruebas automatizadas no sustituyen la revisión visual/funcional del
  propietario. R8 es un cierre técnico local, no `PRODUCTION READY`, y no
  constituye aceptación humana, empresarial, jurídica ni tributaria.

## Próxima acción exacta / Exact next action

Realizar la revisión visual y funcional humana del propietario sobre
`http://192.168.1.20:8000/`. Registrar los defectos observados y corregirlos con
regresiones. Sólo después de completar satisfactoriamente esa revisión y recibir
autorización expresa podrá planificarse VINOVA LAB; staging y producción siguen
fuera de este cierre.
