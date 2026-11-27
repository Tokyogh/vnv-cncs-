# R8 — Checkpoint activo / Active checkpoint

> **Propósito.** Punto único de reanudación de R8 para desarrollo, QA y
> responsables del producto. Conserva las garantías verificadas de R7 y no
> autoriza pruebas humanas, VINOVA LAB, staging ni producción.

Actualizado: 2026-11-26. Rama: `integration/lite-pro`. Base: `3d148c5d`.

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
| R8-01/02/12–17 UX pública | PENDIENTE | Catálogo, detalle, servicios, portal y componentes reutilizables |
| R8-11 Acceso QA temporal | PENDIENTE | Diseñar mecanismo local, explícito y denegado fuera de QA |
| R8-18/19 Cierre | PENDIENTE | Suites integrales, seguridad, documentación y evidencia |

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
- No se modificaron `web_carros/`, `C:\VINOVA-COMERCIAL`, secretos ni datos demo.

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

## Próxima acción exacta / Exact next action

Continuar R8-11 con el acceso temporal a cuentas de prueba: reutilizar roles
reales, limitarlo al entorno local QA mediante configuración explícita, evitar
credenciales en el HTML y denegar siempre su activación fuera de ese entorno.
