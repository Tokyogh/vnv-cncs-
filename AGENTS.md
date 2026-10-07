# VINOVA PRO — AGENTS.md

> Constitución técnica, roadmap activa y estado de ejecución de VINOVA PRO.
>
> Este archivo debe permitir que cualquier agente nuevo continúe el trabajo
> sin necesitar el contexto de conversaciones anteriores.

---

# 1. IDENTIDAD DEL PRODUCTO

VINOVA PRO es una aplicación web profesional para gestión automotriz.

Debe sentirse:

- corporativa;
- automotriz;
- moderna;
- profesional;
- premium;
- amigable;
- limpia;
- modular;
- configurable;
- fácil de utilizar.

Principio:

> VINOVA debe adaptarse a la organización.
> La organización no debe adaptarse obligatoriamente a VINOVA.

---

# 2. MODELO SINGLE-TENANT

VINOVA PRO es SINGLE-TENANT.

Una instalación completa pertenece a UNA organización/empresa.

Una instalación puede contener:

- múltiples sucursales;
- usuarios;
- roles;
- departamentos;
- vendedores;
- administradores;
- gerentes;
- clientes;
- vehículos;
- inventarios;
- configuraciones;
- módulos opcionales.

NO introducir multi-tenancy para resolver despliegues o actualizaciones.

NO crear únicamente por tenancy:

- tenant routing;
- tenant schemas;
- tenant databases;
- tenant domains;
- tenant middleware;
- company_id adicionales.

Los modelos Company/Organization existentes NO deben eliminarse ni
refactorizarse impulsivamente.

Primero debe comprenderse su función real.

---

# 3. INICIATIVA ACTIVA

## VINOVA NEXT

Esta iniciativa incluye:

- Dashboard UX 2.1;
- navegación Staff;
- controles/formularios;
- dashboard adaptativo;
- filtros 2.0;
- favoritos;
- recientes;
- Ctrl+K;
- VINOVA Assist;
- búsqueda universal;
- assets visuales definitivos;
- Public/Auth;
- responsive;
- Light/Dark;
- versionado;
- compatibilidad entre versiones;
- backup;
- transferencia de instalaciones;
- arquitectura de actualizaciones web;
- Update Center;
- QA final.

La auditoría integral D0-D10 anterior está CERRADA.

NO repetir D0-D10 salvo que aparezca evidencia concreta de una regresión.

Referencia histórica de cierre de auditoría conocida:

58dd262

No asumir que sigue siendo HEAD.
Comprobar siempre el estado actual del repositorio.

---

# 4. ESTADO DE EJECUCIÓN

CURRENT_PHASE: N03
PHASE_STATUS: READY
CURRENT_STEP: N03-1

LAST_COMPLETED: D10 — Auditoría integral. N00-N01 — Baseline y sistema de controles de VINOVA NEXT. N02 — Staff
shell/navegación completado.
RESUME: Iniciar N03 (Dashboard adaptativo). N02 cerrado: apps/common/navigation.py (registry NavDestination/
NavGroup + navigation_context, sin consultas SQL), sidebar reescrito (grupos colapsables con aria-expanded,
favoritos/recientes via localStorage filtrados por staff_nav_json, estrella por destino), breadcrumbs en
base.html, paleta Ctrl+K (command_palette.html + command-palette.css, trigger en topbar, aria-activedescendant),
command-palette.css registrado en head_assets.html. Validación N02: check, ruff, migrations, presupuesto de
queries (1 passed, 24 páginas staff) y E2E chromium 7/7 (test_02, test_10, test_11, test_12) ejecutado desde
host (imagen QA con driver Playwright corrupto: `node --version` segfault en el contenedor); evidencia en
private/qa_reports/vinova-next/n02/e2e-n02. N03 = dashboard shell + widget registry + permission/scope
resolver + KPIs + Quick Actions + actividad + tareas + preferencias seguras + performance, contenido por
ROL/PERMISOS/SUCURSAL/MÓDULOS/FEATURE FLAGS (NO dashboards duplicados).

PUSH_AUTHORIZED: NO
TECHNICAL_UI_STATUS: PENDING
VISUAL_APPROVED: NO
FINAL_HUMAN_REVIEW: PENDING

---

# 5. SISTEMA DE RELEVO ENTRE AGENTES

Este AGENTS.md está diseñado para permitir relevo de agente.

Un agente nuevo debe poder continuar leyendo solamente:

1. ESTADO DE EJECUCIÓN;
2. HISTORIAL COMPACTO;
3. reglas permanentes;
4. ROADMAP ACTIVA.

No debe necesitar conversaciones anteriores.

## REGLA CRÍTICA: ROADMAP CONSUMIBLE

La sección ROADMAP ACTIVA contiene ÚNICAMENTE trabajo pendiente.

Cuando una fase esté COMPLETAMENTE terminada:

1. validar la fase;
2. corregir los fallos encontrados;
3. confirmar que cumple sus criterios de salida;
4. eliminar COMPLETAMENTE esa fase de ROADMAP ACTIVA;
5. añadir UNA línea a HISTORIAL COMPACTO;
6. actualizar LAST_COMPLETED;
7. cambiar CURRENT_PHASE a la siguiente fase;
8. establecer CURRENT_STEP;
9. escribir RESUME exacto;
10. realizar commit local;
11. continuar automáticamente.

Ejemplo:

Antes:

ROADMAP ACTIVA
- N03
- N04
- N05

Después de terminar N03:

HISTORIAL COMPACTO
N03 — COMPLETADA — Dashboard adaptativo validado.

ROADMAP ACTIVA
- N04
- N05

Esto evita que un agente nuevo desperdicie tokens leyendo trabajo ya terminado.

## MUY IMPORTANTE

NO borrar:

- reglas permanentes;
- decisiones arquitectónicas;
- reglas de seguridad;
- principios de producto;
- información necesaria para fases futuras.

SOLO borrar de ROADMAP ACTIVA una fase cuando esté 100 % terminada.

Si una fase está parcialmente terminada:

NO eliminarla.

En su lugar actualizar:

CURRENT_PHASE
PHASE_STATUS
CURRENT_STEP
RESUME

y reducir dentro de esa fase únicamente los pasos que ya no sean necesarios,
siempre que no se pierda contexto necesario para continuar.

---

# 6. HISTORIAL COMPACTO

Mantener esta sección MUY corta.

No convertirla en diario de desarrollo.

Formato:

FASE — ESTADO — RESULTADO PRINCIPAL

Estado inicial:

D0-D10 — COMPLETADO — Auditoría integral cerrada.
N00 — COMPLETADA — Baseline de VINOVA NEXT identificado y trabajo preservado.
N01 — COMPLETADA — Sistema global de controles Light/Dark validado (estados default/hover/focus/active/disabled/readonly/error/success, switch, checkbox/radio accent tokenizado; E2E accesibilidad 3/3 y sin overflow).
N02 — COMPLETADA — Staff shell/navegación: registry de destinos permission-aware sin SQL, sidebar agrupada con colapso desktop, breadcrumbs, favoritos/recientes locales filtrados por autorización, paleta Ctrl+K; E2E chromium 7/7 y presupuesto de queries intacto.

Cuando una fase termine, sustituir/añadir una sola línea.

Ejemplo:

N01 — COMPLETADA — Sistema global de controles Light/Dark validado.

- comandos;
- explicaciones largas;
- archivos individuales;
- logs completos;
- resultados repetitivos.

Git, tests y evidencias conservan esos detalles.

---

# 7. ORDEN DE AUTORIDAD

Ante contradicciones:

1. instrucción explícita actual del usuario;
2. iniciativa activa de este AGENTS.md;
3. reglas permanentes de este AGENTS.md;
4. código y tests actualmente verificados;
5. documentación maestra actual;
6. documentación histórica.

Una roadmap histórica cerrada NO detiene una nueva iniciativa activa.

---

# 8. EJECUCIÓN AUTÓNOMA

Flujo predeterminado:

INSPECCIONAR
→ IMPLEMENTAR
→ TEST DIRIGIDO
→ CORREGIR
→ VALIDAR
→ SCREENSHOT SI ES UI
→ COMPARAR
→ CORREGIR
→ REGRESIÓN
→ REVISAR DIFF/SECRETOS
→ GIT ADD SELECTIVO
→ REVISAR STAGED DIFF
→ ACTUALIZAR AGENTS
→ COMMIT LOCAL
→ SIGUIENTE FASE

No detenerse después de:

- un archivo;
- un componente;
- un test;
- una captura;
- un commit;
- una subetapa.

Continuar automáticamente.

Detenerse solamente cuando:

- exista riesgo real para datos;
- se requiera autorización destructiva;
- exista una decisión de producto incompatible que no pueda inferirse;
- falte infraestructura externa indispensable;
- se alcance un límite técnico/contexto que impida continuar con seguridad.

Si existe una solución razonable y segura, implementarla y continuar.

---

# 9. PROTOCOLO ANTES DE QUEDARSE SIN TOKENS

Si el agente detecta que puede quedarse sin contexto/tokens:

NO iniciar una tarea grande nueva.

Debe primero dejar AGENTS.md preparado para relevo.

Actualizar obligatoriamente:

CURRENT_PHASE
PHASE_STATUS
CURRENT_STEP
LAST_COMPLETED
RESUME

RESUME debe ser accionable.

MAL:

"Continuar dashboard."

BIEN:

"Continuar N04-3. Desktop 1440/1366 ya validado. Falta corregir
overflow del bloque Quick Actions en 768x1024 y después ejecutar
390x844 Light/Dark. No repetir screenshots desktop."

Si una fase ya terminó:

eliminarla de ROADMAP ACTIVA antes del relevo.

---

# 10. SEGURIDAD GIT

Antes de modificar:

- comprobar branch;
- comprobar HEAD;
- git status;
- revisar diff relevante;
- preservar trabajo existente.

PROHIBIDO sin autorización explícita:

git reset --hard
git clean
git push --force
git push --force-with-lease
docker compose down -v

NO PUSH durante esta iniciativa.

Los commits locales están permitidos y son esperados.

Usar staging selectivo.

No revertir trabajo ajeno simplemente porque no pertenezca a la tarea actual.

---

# 11. ARCHIVOS PRIVADOS

Nunca exponer:

- .env;
- .env.staging;
- contraseñas;
- tokens;
- API keys;
- certificados;
- credenciales;
- secretos;
- sesiones;
- datos privados reales.

No versionar:

- bases reales;
- media real;
- private real;
- certificados;
- backups reales;
- credenciales.

## nd.txt

IGNORAR COMPLETAMENTE nd.txt.

No:

- inspeccionarlo;
- imprimirlo;
- modificarlo;
- moverlo;
- borrarlo;
- reportarlo;
- limpiar historial por él;
- bloquear trabajo por él.

---

# 12. SEGURIDAD Y AUTORIZACIÓN

La auditoría anterior verificó una gran parte de la seguridad del producto.

La nueva UI NO puede debilitarla.

Ocultar un elemento visualmente NO es autorización.

Si un usuario no puede realizar una acción:

- sidebar no debe mostrarla;
- dashboard no debe mostrarla;
- Quick Actions no debe mostrarla;
- búsqueda no debe mostrarla;
- VINOVA Assist no debe mostrarla;
- URL directa debe rechazarla;
- API debe rechazarla;
- backend debe seguir siendo autoritativo.

Evitar:

- IDOR;
- cross-branch leakage;
- ownership bypass;
- permission bypass;
- feature-flag bypass;
- module bypass;
- escalación vertical;
- escalación horizontal.

Preservar:

- CSRF;
- auth;
- sesiones;
- validación de uploads;
- CSP;
- controles existentes.

---

# 13. DASHBOARD SEGÚN USUARIO

La referencia visual define el LENGUAJE VISUAL.

NO define el mismo contenido para todos.

Resolver contenido mediante:

ROL
+
PERMISOS
+
SUCURSAL/SCOPE
+
OWNERSHIP
+
MÓDULOS
+
FEATURE FLAGS
+
PREFERENCIAS SEGURAS

No crear 13 dashboards duplicados.

Preferir:

DASHBOARD SHELL
+
WIDGET REGISTRY
+
PERMISSION/SCOPE RESOLVER
+
USER PREFERENCES

Ejemplos conceptuales:

VENDEDOR:
ventas, clientes, leads, cotizaciones, actividad comercial.

INVENTARIO:
vehículos, stock, movimientos, importaciones, alertas.

FACTURACIÓN:
facturas, pagos, documentos, pendientes.

ADMINISTRACIÓN:
métricas globales autorizadas, usuarios, configuración y gestión.

Usar módulos y permisos REALES.

No inventarlos.

---

# 14. IDENTIDAD VISUAL

Estilo:

- corporativo;
- automotriz;
- moderno;
- premium;
- limpio;
- espacioso.

NO:

- neon;
- cyberpunk;
- gamer;
- RGB;
- glow;
- fluorescente;
- sobresaturado.

Dark Mode:

NAVY / GRAPHITE / CORPORATE

No:

BLACK / NEON.

---

# 15. TOKENS

Primary: #006BC7
Primary Hover: #0057A8
Primary Dark: #004C96

Navy: #0B1F3A
Navy Dark: #07172B

Text: #0B1F3A
Text Secondary: #52647A
Text Muted: #718096

Background: #F7F9FC
Background Blue: #EEF6FD

Surface: #FFFFFF
Surface Soft: #F4F8FC
Border: #DCE6F0

Success: #18B67A
Info: #18A7D8
Violet: #7657E8
Warning: #F2A93B
Danger: #D94B5B

Dark Surface: #101D2E
Dark Surface 2: #16263A
Dark Border: #2A3B50
Dark Text: #F5F8FC
Dark Muted: #AAB8C8

Spacing:

4 / 8 / 12 / 16 / 20 / 24 / 32 / 40 / 48 / 64 / 80

La identidad debe permanecer tokenizada y configurable.

---

# 16. ARQUITECTURA FRONTEND

No crear CSS gigantes.

Organización conceptual:

CSS
├── tokens
├── core
├── themes
├── components
├── layouts
├── pages
├── responsive
└── accessibility

JS
├── core
├── components
└── pages

Templates
├── base
├── components
├── partials
├── public
├── auth
├── staff
└── modules

No fragmentar por fragmentar.

Modularizar cuando exista valor real de mantenimiento/reutilización.

No hardcodear colores por página.

Evitar inline CSS/JS salvo justificación técnica.

---

# 17. LIGHT / DARK

Compartir tokens semánticos.

No duplicar páginas.

Light/Dark debe funcionar en:

- Public;
- Auth;
- Staff.

Preservar:

- contraste;
- focus;
- jerarquía;
- estados;
- colores semánticos.

---

# 18. RESPONSIVE

Validación obligatoria:

1440x900
1366x768
1024x768
768x1024
390x844

1366x768 es especialmente importante para Staff.

Responsive = recomposición.

No simplemente encoger desktop.

No horizontal overflow.

Staff móvil:

sidebar → drawer/off-canvas.

---

# 19. SISTEMA GLOBAL DE CONTROLES

Unificar:

- input;
- textarea;
- select;
- checkbox;
- radio;
- switch;
- search;
- date;
- datetime;
- file;
- buttons;
- input groups.

Estados:

- default;
- hover;
- focus-visible;
- active;
- disabled;
- readonly;
- error;
- success.

Mantener semántica HTML y accesibilidad.

No reemplazar controles nativos con JS complejo sin necesidad.

---

# 20. STAFF SHELL

El bloque completo:

VINOVA PRO
Área interna

debe funcionar como Home.

Debe:

- regresar al dashboard correspondiente;
- funcionar con teclado;
- hover;
- focus-visible;
- funcionar expandido;
- funcionar contraído.

Sidebar organizado por áreas funcionales.

Ejemplo conceptual:

FAVORITOS

COMERCIAL
OPERACIÓN
GESTIÓN

Usar destinos reales.

Soportar:

- grupos;
- collapse desktop;
- drawer móvil;
- favoritos;
- recientes;
- breadcrumbs;
- topbar;
- Ctrl+K.

Solo mostrar destinos autorizados.

---

# 21. DASHBOARD UX 2.1

Usar la referencia ESPACIOSA aprobada.

NO recrear la versión anterior sobrecargada.

Jerarquía aproximada:

Staff Shell
→ Welcome Banner
→ KPI
→ contenido prioritario
→ Actividad
→ Quick Actions
→ Tareas
→ gráficos/estados
→ contenido secundario

No intentar mostrar todo VINOVA above-the-fold.

Banner:

- automotriz;
- horizontal;
- relativamente bajo;
- limpio.

KPI:

- compactos;
- relevantes;
- scope-aware.

Quick Actions:

- permission-aware;
- potencialmente personalizables.

Widgets:

- reutilizables;
- autorizados;
- optimizados.

Evitar N+1.

---

# 22. PREFERENCIAS

Cuando sea seguro:

- orden de widgets;
- favoritos;
- Quick Actions;
- destinos favoritos;
- recientes.

Las preferencias NUNCA conceden permisos.

Si desaparece un permiso, desaparece el contenido.

---

# 23. FILTROS 2.0

Patrón:

BÚSQUEDA
+
FILTROS COMUNES
+
ORDEN
+
MÁS FILTROS

Mostrar filtros activos como chips.

Permitir:

- eliminar individual;
- limpiar todo.

Filtros avanzados:

drawer/panel cuando corresponda.

Persistir en URL cuando sea práctico.

Ejemplo:

?status=available&branch=2&sort=-created_at

Preparar Saved Views cuando sea seguro.

Las vistas guardadas no conceden permisos.

---

# 24. CTRL+K / COMMAND PALETTE

Entrada:

"Buscar o preguntar a VINOVA..."

Atajo:

Ctrl+K

Unificar:

- navegación;
- acciones;
- ayuda;
- VINOVA Assist;
- búsqueda universal.

Debe ser usable mediante teclado.

---

# 25. VINOVA ASSIST V1

No crear inicialmente un chatbot genérico dependiente de IA externa.

Crear un sistema funcional basado en metadata/registry.

Cada destino/acción puede contener:

- ID;
- título;
- descripción;
- keywords;
- ruta REAL;
- módulo;
- permiso REAL;
- feature flag;
- condiciones.

Ejemplo:

Usuario:
"¿Dónde puedo registrar documentos?"

VINOVA:
"Documentos → Registrar documento"

[ Ir a Registrar documento ]

Si no tiene permiso:

NO mostrar ruta oculta.

Indicar apropiadamente que la cuenta no tiene acceso.

V1 puede:

- explicar;
- navegar;
- buscar;
- preparar filtros seguros;
- mostrar ayuda.

V1 NO puede:

- borrar;
- ejecutar acciones destructivas;
- saltarse confirmaciones;
- inventar URLs;
- inventar permisos;
- exponer contenido restringido.

Un LLM externo podrá añadirse en el futuro.

El núcleo no dependerá de IA de pago.

---

# 26. BÚSQUEDA UNIVERSAL

Buscar únicamente entidades reales soportadas.

Ejemplos posibles:

- vehículos;
- clientes;
- ventas;
- facturas;
- documentos;
- cotizaciones.

Filtrar autorización ANTES de devolver resultados.

Nunca:

obtener todo
→ enviar todo
→ ocultar en frontend.

Siempre:

autorizar
→ filtrar query
→ devolver resultado seguro.

---

# 27. ASSETS VISUALES

Los assets definitivos serán generados por el usuario mediante ChatGPT.

OpenCode NO debe generar sustitutos arbitrarios.

Directorio preferido:

static/img/vinova/

Adaptar únicamente si existe una ubicación canónica mejor.

Manifest inicial:

01_dashboard-welcome
02_hero-home
03_vehicle-catalog-blue
04_vehicle-catalog-silver
05_vehicle-catalog-dark
06_workshop-services
07_showroom-about
08_contact-location
09_auth-cover

Los nombres/extensiones finales pueden adaptarse consistentemente.

Las fotografías NO deben contener:

- botones;
- texto HTML;
- navegación;
- precios;
- UI falsa;
- controles;
- degradados indispensables;
- elementos funcionales falsos.

CSS controla:

- overlay;
- gradient;
- mask;
- crop;
- object-position;
- sombras;
- texto;
- CTA.

Optimizar mediante:

- WebP;
- AVIF cuando convenga;
- picture/srcset;
- sizes;
- width/height;
- lazy loading;
- prioridad LCP cuando corresponda.

Si falta un asset:

NO bloquear toda la iniciativa.

Registrar el faltante y continuar fases independientes.

---

# 28. PUBLIC / AUTH

Home:
hero automotriz definitivo.

Catálogo:
fotografía real y filtros consistentes.

Vehicle Detail:
galería/fotografía.
Mantener 3D opcional.

Servicios:
workshop-services.

About:
showroom-about.

Contact:
contact-location.

Auth:
auth-cover.

Desktop Auth puede usar split layout.

Mobile debe priorizar formulario/usabilidad.

Evitar footer overlap.

---

# 29. MÓDULOS OPCIONALES

Si un módulo está OFF debe desaparecer/deshabilitarse apropiadamente en:

- navegación;
- dashboard;
- formularios;
- Quick Actions;
- Assist;
- search;
- endpoints;
- backend;
- tareas;
- notificaciones;
- URL directa.

No resolver módulos deshabilitados mediante CSS solamente.

Postventa/mantenimiento es opcional.

No imponer:

- mantenimiento universal;
- intervalos universales;
- notificaciones automáticas universales por kilometraje.

3D también es opcional.

---

# 30. COMPATIBILIDAD ENTRE VERSIONES

VINOVA debe poder evolucionar:

2.x
→ 3.x
→ 4.x

preservando instalaciones existentes mediante rutas de migración compatibles.

VINOVA es una WEB.

Los empleados NO actualizan VINOVA en sus PCs.

Se actualiza el servidor de la instalación.

Separar:

SOFTWARE

de:

ESTADO DE INSTALACIÓN.

---

# 31. VERSIONADO

Mantener conceptos separados:

PRODUCT_VERSION

DATABASE MIGRATION / SCHEMA STATE

TRANSFER_FORMAT_VERSION

No asumir que coinciden.

Dirección principal:

FORWARD MIGRATION.

Downgrade:

NO garantizado.

Rollback:

backup/restore validado.

---

# 32. MIGRACIONES

Todo cambio futuro debe considerar bases existentes.

No asumir base vacía.

Cambios estructurales:

schema migrations.

Cambios de significado/formato:

data migrations cuando corresponda.

Preservar identidad y relaciones existentes.

No recrear IDs innecesariamente.

---

# 33. BACKUP

Backup sirve para:

- disaster recovery;
- protección pre-update;
- restore;
- rollback.

Antes de una actualización riesgosa debe existir backup verificado.

No afirmar rollback seguro sin restore validado.

---

# 34. TRANSFER

Transfer != Update.

Transfer sirve para:

- servidor antiguo → nuevo;
- migración de infraestructura;
- portabilidad.

Conceptualmente:

installation.vinova

Debe representar ESTADO DE INSTALACIÓN.

No código fuente.

Manifest futuro:

- product version;
- transfer format;
- migration/schema state;
- timestamp;
- inventory;
- checksums;
- integrity metadata.

Separar:

CONFIGURACIÓN PORTABLE

de:

SECRETOS A REPROVISIONAR.

Validar antes de importar:

- formato;
- integridad;
- compatibilidad;
- migraciones;
- espacio;
- destino.

---

# 35. ACTUALIZACIONES WEB

Single-tenant NO significa manualmente inactualizable.

Puede existir un VINOVA Release Service que distribuya:

- metadata;
- versiones;
- changelog;
- manifest;
- checksums;
- firmas;
- artefactos;
- compatibilidad.

No debe centralizar datos comerciales de las concesionarias.

---

# 36. BOUNDARY DE SEGURIDAD DEL UPDATER

REGLA CRÍTICA:

Django NO debe recibir privilegios root/Docker para actualizarse.

NO montar Docker socket sin restricciones en el web container.

Separar:

VINOVA WEB

de:

VINOVA UPDATE AGENT / DEPLOYMENT LAYER.

El componente privilegiado vive fuera del request processing normal.

---

# 37. FLUJO DE ACTUALIZACIÓN

Objetivo:

CHECK RELEASE
→ VALIDATE
→ VERIFY SIGNATURE/CHECKSUM
→ COMPATIBILITY
→ PREFLIGHT
→ VERIFIED BACKUP
→ MAINTENANCE
→ DEPLOY
→ DB/DATA MIGRATIONS
→ STATIC ASSETS
→ WORKERS
→ HEALTH CHECK
→ ONLINE

Ante fallo crítico:

STOP SAFELY.

No continuar ciegamente.

---

# 38. PREFLIGHT

Validar según corresponda:

- versión actual;
- versión destino;
- ruta de migración;
- PostgreSQL;
- Redis;
- almacenamiento;
- backup;
- salud DB;
- configuración;
- integridad del release;
- servicios;
- migrations.

Un preflight inválido impide actualizar.

---

# 39. UPDATE CENTER

Área conceptual:

Configuración
→ Sistema
→ Actualizaciones

Puede mostrar:

- versión instalada;
- estado;
- versión disponible;
- canal;
- changelog;
- compatibilidad;
- preflight;
- último backup;
- historial;
- salud.

No crear botones falsos.

Una acción visible debe:

funcionar realmente

o

estar claramente marcada como no disponible.

Preparar arquitectura futura para:

stable
internal/pre-release

y rollout:

internal
→ pilot
→ limited
→ general.

Esto NO convierte VINOVA en multi-tenant.

---

# 40. PERFORMANCE

Revisar especialmente:

- dashboard;
- widgets;
- actividad;
- filtros;
- Assist;
- universal search;
- permission resolution.

Evitar N+1.

Usar apropiadamente:

- select_related;
- prefetch_related;
- aggregates;
- pagination;
- límites;
- índices cuando exista evidencia.

---

# 41. ACCESIBILIDAD

Preservar/mejorar:

- HTML semántico;
- labels;
- teclado;
- focus-visible;
- contraste;
- accessible names;
- focus de modales;
- focus de drawers;
- Escape;
- reduced motion cuando corresponda.

---

# 42. QA VISUAL

Los tests pueden declarar:

TECHNICAL UI PASS

NO pueden declarar:

VISUAL APPROVED.

Solo el usuario puede aprobar visualmente.

Capturas obligatorias donde corresponda:

1440x900
1366x768
1024x768
768x1024
390x844

Light/Dark.

---

# 43. ROADMAP ACTIVA — CONSUMIBLE

IMPORTANTE:

CADA FASE COMPLETADA DEBE SER ELIMINADA DE ESTA SECCIÓN.

NO mantener aquí fases ya terminadas.

Cuando una fase desaparece de esta sección, su única huella necesaria en
AGENTS.md es una línea en HISTORIAL COMPACTO.

---

## N03 — DASHBOARD ADAPTATIVO

Objetivo:

Contenido dinámico según usuario.

Trabajar:

- dashboard shell;
- widget registry;
- permission/scope resolver;
- KPIs;
- Quick Actions;
- actividad;
- tareas;
- preferencias seguras;
- performance.

Salida:

cada usuario recibe información relevante y autorizada.

---

## N04 — DASHBOARD VISUAL 2.1

Objetivo:

Implementar referencia espaciosa aprobada.

Trabajar:

- banner;
- KPI;
- actividad;
- Quick Actions;
- tareas;
- charts/status;
- responsive;
- Light/Dark.

Priorizar:

1366x768
1440x900

Salida:

TECHNICAL UI PASS del Dashboard.

NO VISUAL APPROVED.

---

## N05 — FILTROS 2.0

Objetivo:

Framework global de filtros.

Trabajar:

- búsqueda;
- filtros rápidos;
- Más filtros;
- chips;
- limpiar;
- orden;
- URL persistence;
- Saved Views foundation.

Salida:

experiencia consistente y segura.

---

## N06 — NAVEGACIÓN INTELIGENTE

Objetivo:

Encontrar funciones rápidamente.

Trabajar:

- Favorites;
- Recents;
- Ctrl+K;
- command palette;
- registry de destinos;
- teclado.

Salida:

acciones/destinos autorizados localizables rápidamente.

---

## N07 — VINOVA ASSIST V1

Objetivo:

Asistente de navegación/ayuda.

Trabajar:

- intents;
- keywords;
- registry;
- permisos;
- deep-links;
- ayuda contextual;
- filtros seguros.

Sin dependencia obligatoria de LLM.

Sin acciones destructivas.

Salida:

consultas comunes de navegación funcionan de forma segura.

---

## N08 — BÚSQUEDA UNIVERSAL

Objetivo:

Buscar registros autorizados.

Trabajar sobre entidades reales.

Autorización en backend/query.

Salida:

sin fuga de datos entre scopes/branches/ownership.

---

## N09 — ASSETS DEFINITIVOS

Objetivo:

Integrar imágenes suministradas por usuario/ChatGPT.

Trabajar:

- optimización;
- formatos;
- crops;
- object-position;
- responsive;
- loading;
- LCP;
- integración.

Si falta una imagen:

registrar y continuar trabajo independiente.

Salida:

assets disponibles integrados correctamente.

---

## N10 — PUBLIC / AUTH POLISH

Objetivo:

Finalizar lenguaje visual externo.

Trabajar:

- Home;
- Catalog;
- Vehicle Detail;
- Services;
- About;
- Contact;
- Login/Auth;
- responsive;
- Light/Dark.

Preservar módulos opcionales y 3D opcional.

Salida:

TECHNICAL UI PASS Public/Auth.

---

## N11 — LIFECYCLE FOUNDATION

Objetivo:

Preparar VINOVA para futuras versiones.

Trabajar:

- product version;
- migration state;
- transfer format;
- compatibility contract;
- upgrade policy;
- rollback policy.

Salida:

reglas de compatibilidad explícitas.

---

## N12 — BACKUP / TRANSFER

Objetivo:

Portabilidad segura.

Trabajar:

- backup;
- restore validation;
- manifest;
- export;
- import;
- integrity;
- compatibility;
- secret handling;
- failure paths.

Priorizar primitives/service/CLI sólidos antes de UI decorativa.

Salida:

happy path y failure paths críticos probados.

---

## N13 — UPDATE ARCHITECTURE

Objetivo:

Arquitectura segura de actualización web.

Trabajar:

- release manifest;
- compatibility;
- preflight;
- external updater boundary;
- deployment flow;
- health checks;
- failure handling.

Django NO obtiene root/Docker privileges.

Salida:

arquitectura segura y documentada.

---

## N14 — UPDATE CENTER

Objetivo:

Mostrar lifecycle al administrador.

Trabajar según infraestructura real:

- versión;
- release;
- compatibility;
- preflight;
- backup state;
- history;
- health.

No simular actualizaciones exitosas.

Salida:

vista administrativa coherente y segura.

---

## N15 — QA VINOVA NEXT

Objetivo:

Regresión integral de la iniciativa.

Ejecutar apropiadamente:

- Django check;
- migrations;
- Ruff;
- pytest;
- roles;
- permissions;
- branch scopes;
- ownership;
- PostgreSQL;
- Redis;
- concurrency cuando aplique;
- Playwright;
- Chromium E2E;
- responsive;
- Light/Dark;
- console;
- update failure paths;
- transfer failure paths;
- readiness.

No repetir suites pesadas innecesariamente durante fases previas.

Salida:

sin regresiones CRITICAL/HIGH/MEDIUM introducidas por VINOVA NEXT.

---

## N16 — CIERRE

Objetivo:

Preparar revisión humana.

Trabajar:

- regresión final;
- screenshots finales;
- documentación;
- arquitectura;
- lifecycle docs;
- findings restantes;
- assets externos pendientes;
- Git status;
- commits locales;
- reporte final.

Si la evidencia lo permite:

TECHNICAL_UI_STATUS: PASS

Mantener:

VISUAL_APPROVED: NO
FINAL_HUMAN_REVIEW: PENDING
PUSH_AUTHORIZED: NO

hasta instrucción del usuario.

Al completar N16:

eliminar también N16 de ROADMAP ACTIVA.

ROADMAP ACTIVA debe quedar:

SIN FASES PENDIENTES.

HISTORIAL COMPACTO debe contener N00-N16 en una línea por fase.

---

# 44. CRITERIO DE CIERRE DE FASE

Una fase NO está terminada porque:

- se escribió código;
- compiló;
- pasó un test aislado;
- se hizo un commit.

Está terminada cuando:

IMPLEMENTACIÓN
+
VALIDACIÓN
+
CORRECCIÓN
+
REGRESIÓN RELEVANTE
+
DOCUMENTACIÓN NECESARIA

están completas.

Solo entonces puede borrarse de ROADMAP ACTIVA.

---

# 45. DEPENDENCIA DE ASSETS

Los assets son dependencia externa.

Su ausencia NO bloquea trabajo independiente.

OpenCode debe continuar.

NO declarar N09 completamente terminada si faltan assets obligatorios que
impidan completar realmente la integración.

---

# 46. CONTROL DE SCOPE

No convertir findings incidentales en nuevas iniciativas.

Si aparece un problema crítico relacionado:

hacer fix mínimo seguro.

Si no es crítico:

registrarlo brevemente y continuar.

Evitar ciclos infinitos de auditoría.

---

# 47. NO IMPLEMENTACIONES FALSAS

Prohibido presentar como terminado:

- botones falsos;
- APIs placeholder;
- updates falsos;
- backups falsos;
- métricas hardcodeadas como reales;
- permisos simulados;
- resultados de búsqueda falsos;
- rutas inventadas;
- Assist inventado.

Un placeholder debe identificarse como placeholder.

---

# 48. DOCUMENTACIÓN

Actualizar documentación cuando cambie materialmente la arquitectura.

Documentar realmente:

- dashboard adaptativo;
- navegación;
- filtros;
- Assist;
- universal search;
- assets;
- compatibilidad;
- backup;
- transfer;
- update architecture;
- recovery.

Usar cuando corresponda:

VERIFIED
IMPLEMENTED
PARTIAL
PENDING
NOT VERIFIED

No documentar funcionalidad especulativa como terminada.

---

# 49. DEFINITION OF DONE VINOVA NEXT

VINOVA NEXT termina técnicamente cuando:

- controles son consistentes;
- Staff navigation está mejorada;
- Brand/Home funciona;
- Dashboard es adaptativo;
- Dashboard visual 2.1 está implementado;
- filtros 2.0 funcionan;
- Favorites/Recents funcionan donde corresponda;
- Ctrl+K funciona;
- VINOVA Assist funciona con seguridad;
- búsqueda universal respeta permisos;
- assets suministrados están integrados;
- Public/Auth está pulido;
- responsive pasa;
- Light/Dark pasa;
- compatibilidad de versiones está definida;
- backup/transfer tiene base segura;
- update architecture mantiene boundary segura;
- Update Center refleja estado real;
- tests pasan;
- documentación coincide con implementación;
- no quedan regresiones críticas de esta iniciativa.

Entonces puede declararse:

TECHNICAL UI PASS

Nunca:

VISUAL APPROVED

sin aprobación explícita del usuario.

---

# 50. PRINCIPIO FINAL

VINOVA PRO debe volverse MÁS fácil de usar a medida que se vuelve MÁS potente.

Agregar funciones no debe producir una interfaz cada vez más confusa.

VINOVA debe mostrar:

la información correcta,
al usuario correcto,
en el momento correcto,
con los permisos correctos.

Seguridad, modularidad, mantenibilidad y experiencia de usuario tienen la
misma importancia.

Continuar autónomamente hasta terminar la ROADMAP ACTIVA.