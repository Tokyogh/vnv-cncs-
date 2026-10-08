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

## VINOVA PRO FUNCTIONAL REDESIGN (R00–R16)

Iniciativa autorizada mediante orden de ejecución expresa del usuario.

Transformación funcional profunda con `./web_carros/` como referencia de solo
lectura: auditoría de paridad, identidad cédula/RUC, expedientes, avatar,
portal del cliente, garaje y vinculación, postventa, manuales, facturación
documental, notificaciones, mapas/storage y sitio público modular.

- Reglas normativas del programa: PARTE B de este archivo (§B.0–B.8).
- Fases y checkpoint: §43 ROADMAP ACTIVA y §4 ESTADO DE EJECUCIÓN.
- VINOVA NEXT (N00–N16 + post-cierre) permanece COMPLETADA; no reabrirlo.
- El checklist "Definition of Done" de VINOVA NEXT (§49) sigue vigente para su
  alcance; el programa de rediseño añade sus propios criterios en §B.8.

---

# 4. ESTADO DE EJECUCIÓN

CURRENT_PHASE: R00
PHASE_STATUS: IN_PROGRESS
CURRENT_STEP: R00-BASELINE-EN-CURSO

LAST_COMPLETED: POST-N16 HERO PHOTO GEOMETRY — Capa absoluta y máscara alfa directa validadas en Light/Dark responsive.
RESUME: Orden de ejecución del programa de rediseño recibida. AGENTS.md fusionado (Parte I intacta + Parte B normativa),
`web_carros/` excluido del staging vía .git/info/exclude. R00 en curso: baseline Django (check/migraciones/tests),
documentación docs/vinova-redesign/ y matriz inicial; después continuar con R01 (auditoría exhaustiva de la referencia)
sin editar `web_carros/`. VINOVA NEXT permanece cerrado. `tilin/` intacto. VISUAL_APPROVED NO, sin push.

PUSH_AUTHORIZED: NO
TECHNICAL_UI_STATUS: PASS
FUNCTIONAL_PARITY: NOT_AUDITED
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
N03 — COMPLETADA — Dashboard compartido adaptativo: registry permission-aware, selectores scoped, KPIs/acciones/actividad/tareas reales y preferencias seguras; query budget y regresión de scopes en verde.
N04 — COMPLETADA — Dashboard Visual 2.1 espacioso y corporativo, responsive Light/Dark en cinco viewports; Chromium 4/4 y TECHNICAL UI PASS del Dashboard (sin aprobación visual humana).
N05 — COMPLETADA — Filtros 2.0 reutilizables en siete listados: búsqueda, orden allowlisted, avanzados, chips, URL/paginación persistente y Saved Views locales seguras; Chromium 5/5.
N06 — COMPLETADA — Navegación inteligente permission/module-aware: favoritos, recientes y Ctrl+K con teclado/foco accesible, persistencia local filtrada y registry sin SQL; Chromium 6/6.
N07 — COMPLETADA — VINOVA Assist V1 determinista: intents/keywords, ayuda, deep-links y filtros seguros autorizados en backend, sin LLM ni acciones destructivas; permisos en una consulta y Chromium 7/7.
N08 — COMPLETADA — Búsqueda universal de seis entidades reales con autorización previa, scope branch/ownership en backend, límites por fuente y Ctrl+K; Chromium 8/8.
N09 — COMPLETADA — Nueve assets definitivos WebP integrados con variantes responsive, LCP/lazy loading y Chromium 17/17 en cinco viewports Light/Dark.
N10 — COMPLETADA — Public/Auth con TECHNICAL UI PASS en cinco rutas, cinco viewports y Light/Dark; sin overflow, imágenes rotas, controles sin nombre ni errores de consola.
N11 — COMPLETADA — Lifecycle separa product version, migration ledger, backup/transfer formats y define upgrade forward y rollback por restore verificado.
N12 — COMPLETADA — Backup v3 y transfer .vinova con inventario/hash, compatibilidad, staging seguro, secretos reprovisionables y failure paths críticos probados.
N13 — COMPLETADA — Manifest Ed25519 y preflight fail-closed con updater externo; Django permanece sin privilegios de host/Docker y failure flow documentado.
N14 — COMPLETADA — Update Center autorizado y read-only muestra lifecycle, backup, health, release/preflight y agente sólo desde estado real saneado; sin acciones web falsas.
N15 — COMPLETADA — QA full en PostgreSQL/Redis aislados: 9/9 gates, 2181 pytest y Chromium 29/29 PASS; sin warnings ni regresiones CRITICAL/HIGH/MEDIUM.
N16 — COMPLETADA — Cierre técnico documentado, regresión y evidencia revisadas, roadmap vaciada y revisión visual humana pendiente.
POST-N16 — COMPLETADA — Navegación pública persistente, hero dark continuo, nueve iconos de acciones y marcas Home/Dashboard validados en la matriz final.
POST-N16 BRAND — COMPLETADA — Marca Staff alineada y enlazada al Home público con sesión preservada; 27 WebP versionados y tilin excluido sólo localmente.
POST-N16 HERO PHOTO — COMPLETADA — Foto absoluta a tamaño completo con máscara alfa directa; geometría desktop y apilado responsive verificados.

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

## FASE ACTIVA — R00 | Baseline, alcance y protección de fuentes

**Estado:** EN_CURSO (orden de ejecución recibida).

**Objetivo:** establecer línea base segura sin modificar comportamiento.

**Acciones:**
- Localizar proyecto Django, `AGENTS.md` existente y `web_carros/` en la raíz. ✔
- Fusionar este AGENTS con las reglas permanentes existentes, sin reemplazar historial ni perder decisiones. ✔
- Comprobar estado de rama y cambios sin revelar archivos sensibles. ✔
- Confirmar referencia solo lectura, exclusión de staging y rutas seguras de exploración. ✔
- Levantar inventario inicial de módulos, permisos, rutas y tests existentes.
- Crear carpeta de documentación y matriz inicial, sin copiar bases de datos ni secretos.
- Establecer pruebas base y registrar riesgos.

**Criterios de cierre:** referencia protegida, baseline reproducible, roadmap/checkpoint persistidos, alcance validado, sin alteración funcional ni push.

**Cola pendiente de R00:** inventario inicial + `docs/vinova-redesign/` + baseline (check, migraciones, tests) + riesgos + informe + commit.

---

## COLA DE FASES — RESUMEN (NO CONSUMIR HASTA ACTIVAR)

- **R01 — Auditoría completa de `web_carros/`:** rutas, modelos, formularios, servicios, templates, JS, permisos, filtros, APIs, factura, mapas, storage y casos borde; inventario con referencias exactas.
- **R02 — Brechas y arquitectura Django:** matriz de paridad, entidades y relaciones, módulos ON/OFF, políticas de acceso, migraciones seguras, contratos de integración y pruebas.
- **R03 — Identidad y expedientes:** cédula/RUC, normalización, validación, deduplicación, cuentas vs. clientes, cambios auditados y permisos.
- **R04 — Avatar y perfil global:** foto de perfil, menús en todas las navbars autenticadas, edición, accesibilidad, validación y almacenamiento desacoplado.
- **R05 — Gestión Staff y búsqueda unificada:** consulta por cédula/RUC, placa, VIN, nombre, correo, teléfono; filtros, paginación, ámbito de sucursal y auditoría.
- **R06 — Vehículos, garaje y vinculación:** identidad de unidad, fotos, códigos privados, propiedad, transferencia, archivo y permisos.
- **R07 — Portal del cliente:** panel, Mi garaje, detalle, actividad, documentos, navegación y paridad funcional de la referencia.
- **R08 — Postventa núcleo:** recepción, órdenes, estados, trabajos, kilometraje, responsables, cierre e historial técnico.
- **R09 — Postventa cliente y documentos:** historial publicado, próximos servicios informativos, manuales, adjuntos y control de visibilidad.
- **R10 — Facturación documental:** plantilla corporativa, líneas/impuestos, PDF, numeración, almacenamiento, filtros, anulaciones y acceso privado; sin SRI.
- **R11 — Notificaciones:** bandeja, contador navbar, preferencias, lectura, archivado y eventos de negocio autorizados.
- **R12 — Integraciones externas:** proveedor real de storage, fotos de perfil y documentos; proveedor real de mapas, sucursales, cuotas, fallbacks y pruebas.
- **R13 — Sitio público modular:** index breve, páginas separadas equivalentes a referencia, navbar actual intacta, hero congelado, rutas/SEO y CSS modular.
- **R14 — Integración Staff y dashboards:** permisos, navegación, indicadores, módulos ON/OFF, búsqueda universal y coherencia entre áreas.
- **R15 — QA integral:** regresión, seguridad, permisos, datos, performance, Playwright Light/Dark responsive, migraciones y paridad funcional por fila.
- **R16 — Cierre y entrega:** informe final, pendientes reales, capturas, instrucciones de configuración, checklist humano y commits locales; sin push ni aprobación ficticia.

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

---

# PARTE B - PROGRAMA VINOVA_PRO_FUNCTIONAL_REDESIGN (REGLAS DEL REDISEÑO)

> Fusionado por orden de ejecución del usuario. Regla de integridad: no reemplazar Parte I.
> Fases R00-R16: ver §43 ROADMAP ACTIVA (consumible). Checkpoint: §4. Historial: §6. Autoridad: §7.
> En conflicto prevalece la restricción más protectora. La Parte I permanece intacta.

## B.0. Misión y alcance

Evolucionar VINOVA PRO, plataforma empresarial automotriz en **Django**, hacia una solución integral de concesionaria con **postventa como eje funcional**, portal del cliente, expedientes, búsqueda por cédula/RUC, garaje, historial, documentación, facturación documental, notificaciones, fotografías de perfil, mapas, almacenamiento externo y sitio público reorganizado.

`web_carros/` es el **proyecto de referencia funcional**: inspeccionar exhaustivamente su comportamiento, rutas, modelos, servicios, plantillas, JS, permisos, validaciones, flujos, proveedores y dependencias. Preservar la experiencia y lógica de negocio útil con **paridad funcional verificable**, pero adaptar a arquitectura Django, seguridad, modelo de datos y estilo visual corporativo actual. No trasplantar ciegamente código de otro framework ni copiar prácticas inseguras. Revisar autoría/licencia antes de copiar código literal; si no hay autorización clara, reimplementar el comportamiento.

**Orden de ejecución recibida:** el trabajo avanza fase por fase según §43 ROADMAP ACTIVA, con autonoma íntegra (§B.3) e informe por fase (§B.8).

## B.1. Límites no negociables

1. **Single-tenant:** una instalación por organización; varias sucursales, empleados, clientes y roles. No introducir multi-tenancy.
2. **Django como sistema de verdad:** reutilizar modelos, servicios, migraciones, permisos, autenticación y módulos existentes; no crear una segunda aplicación independiente ni integrar Flask en producción.
3. **Módulos ON/OFF reales:** postventa/mantenimiento y 3D pueden desactivarse por instalación. Postventa es protagonista cuando está activa. Aplicar flags en vistas, servicios, menús, API, consultas y pruebas; no solo ocultar botones.
4. **Permisos por rol + capacidad + sucursal + propiedad:** acceso mínimo necesario. No confiar en filtros del frontend. El cliente solo ve recursos que le correspondan; Staff solo ve lo permitido por su ámbito.
5. **Identidad corporativa actual:** formal, sobria, minimalista, de oficina, responsive, Light/Dark. Prohibidos neón, glow, cyberpunk, gamer, RGB, efectos futuristas y CSS monolítico.
6. **Navbar pública actual se conserva** en estructura, estilo y comportamiento, salvo integración cuidadosa de avatar/menú autenticado. No rediseñar logotipo ni iconos de acciones rápidas.
7. **Hero Home congelado:** el usuario decidió abandonar temporalmente el problema de difuminado. No reabrirlo, reescribirlo ni alterar sus estilos/imagen salvo autorización explícita. La reorganización del index no autoriza rediseñar el hero.
8. **No activar integración SRI** ni presentar un PDF como factura electrónica autorizada. Facturación interna/documental, con arquitectura preparada para futura integración fiscal independiente.
9. **Sin recordatorios automáticos universales** de mantenimiento/kilometraje, sin chat/WhatsApp interno, sin funciones de pago no autorizadas. Notificaciones solo por eventos y reglas realmente habilitadas.
10. **No push ni despliegue** sin autorización. No asumir aprobación visual. Conservar `VISUAL_APPROVED: NO`, `FINAL_HUMAN_REVIEW: PENDING`, `PUSH_AUTHORIZED: NO`.
11. No alterar ni leer `nd.txt`, ni imprimir su nombre en informes o comandos exploratorios. No inspeccionar `.env`, claves, tokens, archivos privados, bases de datos o respaldos de la referencia. No borrar `tilin/`.
12. No ejecutar `git clean`, `git reset --hard`, `git push --force`, `git push --force-with-lease`, `docker compose down -v` ni comandos destructivos equivalentes. Preservar cambios no confirmados.
13. **Una sola herramienta editando a la vez:** nunca ejecutar Codex y OpenCode simultáneamente sobre el mismo repositorio.

## B.2. Ubicación de fuentes y protección de la referencia

- Raíz de trabajo: carpeta actual de VINOVA PRO (identificarla con `pwd` y estructura del proyecto; no suponer una ruta absoluta).
- Referencia: `./web_carros/`. Si no existe, **detenerse y solicitar confirmación**, no descargar otra versión ni inventar rutas.
- `web_carros/` es **SOLO LECTURA**: no editar, formatear, migrar, instalar dependencias dentro de ella, ejecutar su aplicación contra datos reales ni hacer commits allí.
- La referencia **no debe incluirse en los commits de VINOVA PRO**. Si aparece como untracked, evitar `git add .`; usar staging selectivo. Puede añadirse una exclusión estrictamente local a `.git/info/exclude` cuando sea apropiado, sin tocar archivos personales ni alterar el repositorio compartido.
- Examinar selectivamente archivos de código y documentación públicos: Python, HTML, CSS, JS, manifiestos y configuración no sensible. Excluir `nd.txt`, `.env*`, `*.sqlite*`, `*.db`, `*.sql`, backups, `media/`, `uploads/`, `private/`, llaves, credenciales, sesiones y archivos binarios de usuarios.
- No copiar datos de clientes, números de cédula reales, facturas, imágenes privadas, claves API ni respaldos desde `web_carros/`.
- Si un servicio externo necesita credenciales, definir variables de entorno y un contrato de configuración; solicitar al usuario que las configure de forma segura, sin pedirlas en el chat ni almacenarlas en Git.

## B.3. Metodología autónoma y protección del progreso

### Antes de cada fase

1. Leer este documento y el `AGENTS.md` vigente, checkpoint y reglas permanentes; revisar la fase activa.
2. Verificar rama, cambios locales y últimos commits **sin exponer archivos sensibles**. Preservar cualquier trabajo ajeno.
3. Consultar el inventario funcional, mapa de equivalencias y decisiones previas.
4. Identificar dependencias y establecer pruebas de aceptación concretas antes de editar.
5. Limitar la fase a un conjunto coherente de módulos, migraciones, templates y CSS/JS propios.

### Durante la fase

- Avanzar autónomamente sin preguntas triviales; detenerse solo ante bloqueos reales, ambigüedad de negocio, credenciales, acciones destructivas o cambios irreversibles.
- Preferir componentes y servicios reutilizables. Separar vistas, formularios, validadores, modelos, servicios, selectores, políticas de permisos, templates, CSS y JS por responsabilidad.
- Evitar `views.py`, `services.py`, `styles.css` o `script.js` gigantes; refactorizar sin romper APIs públicas.
- Preservar datos existentes: migraciones aditivas, reversibles cuando sea posible, y plan de backfill. No destruir ni reescribir históricos silenciosamente.
- Nunca marcar una característica como implementada solo porque aparece visualmente: verificar backend, permisos, persistencia, errores y pruebas.
- Si el repositorio de referencia contiene una conducta insegura, reproducir la intención funcional, **no la vulnerabilidad**, y registrar la desviación.

### Cierre de cada fase

1. Ejecutar tests específicos, Django check, linters pertinentes y pruebas de permisos; Playwright visual donde aplique.
2. Revisar `git diff` y comprobar que **no** se incluyen `web_carros/`, secretos, datos, capturas privadas ni cambios fuera del alcance.
3. Crear **commit local selectivo** con mensaje claro solo si la fase está completa y las pruebas pasan.
4. Registrar un informe breve con archivos, decisiones, pruebas, incidencias y commit en `docs/vinova-redesign/`.
5. **Consumir la fase:** eliminar su descripción detallada de la sección `FASE ACTIVA` de este AGENTS; agregar una línea compacta a `HISTORIAL`; mover la siguiente fase de la cola a `FASE ACTIVA`; actualizar `CURRENT_PHASE`, `CURRENT_STEP`, `RESUME`.
6. No borrar reglas permanentes, fases futuras, decisiones históricas ni evidencias. No declarar aprobación visual ni hacer push.
7. Si una fase queda bloqueada, conservarla activa y registrar exactamente qué falta para reanudar, sin inventar un PASS.

## B.4. Inventario y paridad funcional: contrato obligatorio

Antes de implementar, generar y mantener:

- `docs/vinova-redesign/reference-inventory.md`: **inventario exhaustivo** de `web_carros/`, incluyendo árbol de módulos, rutas, templates, modelos, servicios, JS, validadores, filtros, eventos, APIs, integraciones y operaciones CRUD.
- `docs/vinova-redesign/functional-parity-matrix.md`: una fila por función, con `ID`, archivo/ruta de origen, actor, precondiciones, datos, reglas, permisos, efectos, UI, estado actual VINOVA PRO, adaptación Django, pruebas y estado `PENDIENTE | EN_PROGRESO | IMPLEMENTADO | VALIDADO | DESCARTADO_CON_MOTIVO`.
- `docs/vinova-redesign/data-model-map.md`: equivalencias y diferencias entre entidades de referencia y Django, claves, cardinalidades, ownership, constraints, índices y migraciones.
- `docs/vinova-redesign/integrations-register.md`: proveedor real, endpoint, finalidad, dependencias, credenciales necesarias, privacidad, costos, cuotas, fallback y pruebas. **No adivinar proveedor de mapas o almacenamiento.**
- `docs/vinova-redesign/decisions.md`: decisiones, riesgos, desviaciones de paridad, aprobaciones pendientes.

Auditar también **funciones poco visibles**: búsqueda por cédula/RUC, validación y deduplicación, cambio de documento, perfiles, avatar, códigos de vinculación, transferencia de titularidad, vehículo archivado, búsqueda por placa/VIN, filtros Staff, mantenimientos, próximos servicios, manuales, facturas, notificaciones, lectura/ocultación, auditoría, permisos, documentos, formularios, mensajes de error y navegación.

**No declarar «toda la lógica replicada» hasta que cada fila de la matriz tenga resultado probado o descarte justificado.** Distinguir lo realmente existente en la referencia de propuestas nuevas.

## B.5. Reglas funcionales transversales

### B.5.1 Cuentas, clientes e identidad

- Separar `User` (autenticación), `CustomerProfile`/expediente (persona o entidad), y `VehicleOwnership`/vinculación. No usar cédula como PK, secreto o prueba suficiente de titularidad.
- Identificación ecuatoriana: cédula/RUC, normalización, validación según tipo y reglas aplicables; permitir excepciones justificadas para extranjeros/pasaportes cuando el negocio lo requiera. Evitar asumir que todos son personas naturales.
- Detectar duplicados por documento normalizado y resolver conflictos con permisos y auditoría. No fusionar automáticamente expedientes históricos.
- Staff: búsqueda exacta por cédula/RUC y filtros por nombre, correo, teléfono, placa, VIN, sucursal y estado, sujetos a permisos. Paginación, índices, orden, rate limiting y resultados minimizados.
- Acceso por cédula no equivale a autorización. Enmascarar datos sensibles en listados cuando corresponda; registrar accesos y modificaciones relevantes.

### B.5.2 Fotografías de perfil y navegación

- Avatar visible en **todas las navbars autenticadas**: sitio público cuando hay sesión, portal cliente y Staff. Mantener accesibilidad, menú y navegación actuales.
- Subir, recortar si procede, sustituir y eliminar; avatar de reserva con iniciales. Validar tipo real de archivo, tamaño, dimensiones, procesar imágenes, evitar SVG ejecutable y nombres de archivo inseguros.
- El almacenamiento externo se implementará mediante adaptador de Django y proveedor **confirmado** en la referencia; separar avatar público de documentos privados, manejar fallos, URLs, permisos y eliminación.

### B.5.3 Garaje, vehículos y propiedad

- Cada vehículo tendrá identidad técnica estable (VIN/chasis cuando exista, placa con historial si cambia, marca, modelo, versión, año, motor, imágenes, estado y sucursal según proceda).
- Distinguir vehículo de inventario, vehículo vendido y vehículo atendido en taller; evitar duplicación de la misma unidad.
- Vínculo cliente–vehículo con estado, fechas, rol de titular/usuario autorizado y trazabilidad; soportar cambio de propietario sin perder historial técnico ni filtrar documentos privados del propietario anterior.
- Activación por código: tokens aleatorios no predecibles, expiración, un solo uso cuando aplique, revocación, intentos limitados, validación de identidad y auditoría.
- Portal cliente: resumen, Mi garaje, detalle/fotos, historial, próximos servicios informativos, manuales, facturas/documentos, notificaciones y perfil.

### B.5.4 Postventa operativa

- Flujo real: recepción → identificación cliente/vehículo → orden de servicio → diagnóstico/observaciones → trabajo y repuestos/servicios → cierre → historial → documentación/factura → consulta del cliente.
- Adaptar exactamente los estados y transiciones verificados de `web_carros/` cuando sean válidos; documentar extensiones necesarias.
- Registros con fecha, sucursal, responsable, kilometraje, descripción, trabajos, costos, adjuntos y cambios auditados; no permitir alteraciones silenciosas de servicios cerrados.
- Cliente consulta registros publicados/autorizados; no edita datos oficiales. No generar recordatorios universales automáticos.
- El módulo debe poder apagarse sin romper ventas, perfiles, navegación ni expedientes.

### B.5.5 Facturación documental y archivos

- Auditar completamente el generador, plantilla y servicio de facturas de `web_carros/`; replicar comportamiento útil con Django.
- Plantilla corporativa reusable para PDF: datos del emisor y sucursal, cliente, cédula/RUC, fecha, numeración interna, conceptos, cantidades, precios `Decimal`, descuentos, impuestos configurables, totales, vehículo/orden y notas.
- Generación transaccional, numeración consistente, snapshots inmutables de datos emitidos, estados, anulaciones/correcciones trazables; evitar colisiones y doble emisión.
- Almacenar metadatos en DB y PDF/adjuntos en almacenamiento autorizado; acceso privado con comprobación de propiedad/permiso, descarga segura, retención y copias de seguridad.
- **No declarar validez tributaria electrónica ni autorización SRI.** El usuario debe aprobar una fase fiscal independiente si se requiere emisión oficial.
- Manuales y documentos: versionado, tipo, modelo/vehículo, permisos, tamaño, MIME real, acceso seguro y auditoría.

### B.5.6 Notificaciones

- Bandeja con contador no leído, listado, detalle, marcar leído, marcar todas, ocultar/archivar cuando la referencia lo permita, preferencias y enlaces al recurso autorizado.
- Eventos desde operaciones reales; emisión idempotente, aislamiento por destinatario y controles de permisos. No divulgar datos personales en avisos públicos.
- Sin canal WhatsApp/chat interno ni recordatorios universales de kilometraje o fecha no aprobados.

### B.5.7 Mapas y ubicaciones

- Identificar proveedor/API **real** de `web_carros/`, condiciones de uso, geocodificación, rutas, marcadores y claves; no asumir Google Maps ni otra plataforma sin evidencia.
- Integrar ubicación de sucursales y mapa de contacto/servicios, enlaces a navegación y fallback accesible si falla API, faltan claves o se supera cuota.
- No exponer claves privadas ni ubicación sensible de clientes; usar coordenadas de sedes verificadas y respetar consentimiento si se solicita geolocalización.

### B.5.8 Sitio público e identidad visual

- Conservar navbar actual. Reducir el index a portada breve y útil: hero existente **sin rediseñarlo**, destacados moderados, acceso claro a catálogo y postventa y CTA.
- Páginas independientes: Inicio, Vehículos/Catálogo, Servicios/Postventa, Nosotros y Contacto/Ubicaciones. Revisar qué rutas ya existen y **reutilizarlas**, no duplicarlas.
- Tomar estructura funcional y contenido útil de la referencia, cambiando CSS al lenguaje corporativo actual; no copiar su estética anterior.
- CSS tokenizado y por componente/página; JS modular, templates parciales, accesibilidad, responsive y Light/Dark. Preservar rutas públicas y SEO mediante redirecciones si cambia una URL.

## B.6. Seguridad, privacidad y calidad

- Usar ORM y consultas parametrizadas; nunca concatenar SQL con entrada de usuarios.
- Escapar HTML, usar CSRF, validación de formularios/serializadores, permisos por objeto, límites de carga y protección contra IDOR, XSS, archivos maliciosos y fuerza bruta.
- Datos de cédula/RUC, facturas y documentos: minimización, control de acceso, auditoría, políticas de retención y tratamiento conforme al marco de protección de datos aplicable en Ecuador; no registrar datos completos innecesariamente en logs.
- Tests de aislamiento entre clientes, sucursales y roles, módulos desactivados, documentos privados, emisión duplicada, transferencia de titularidad, cambios de identificación, fallos de APIs y búsquedas masivas.
- Mantener pruebas existentes verdes. Ejecutar Django check, tests dirigidos, linters, Playwright cuando proceda y verificar Light/Dark y 1440×900, 1366×768, 1024×768, 768×1024, 390×844.
- Diferenciar PASS técnico de aceptación humana: capturas y reportes no implican `VISUAL_APPROVED: YES`.


## B.7. Plan de fases (R00-R16)

Las fases R00-R16 se gestionan EXCLUSIVAMENTE en §43 ROADMAP ACTIVA de la Parte I
(regla consumible §5): fase activa con detalle y cola resumida. Al cerrar una fase: eliminarla
de §43, añadir UNA línea a §6 HISTORIAL COMPACTO y actualizar §4 ESTADO DE EJECUCIÓN.

## B.8. Formato de informe al usuario por fase

Responder en español, de manera clara y verificable:

1. **Fase y estado:** completada, parcial o bloqueada.
2. **Referencia verificada:** qué rutas/archivos/comportamientos de `web_carros/` se estudiaron, sin divulgar secretos.
3. **Cambios realizados:** módulos y comportamiento, diferenciando paridad de mejoras nuevas.
4. **Pruebas:** comandos, resultados, fallos y límites de verificación.
5. **Datos y seguridad:** migraciones, permisos, privacidad, almacenamiento y riesgos.
6. **Git:** commit local si procede; nunca push no autorizado.
7. **Checkpoint:** fase consumida, siguiente fase y tarea exacta para reanudar.
8. **Aprobación humana:** dejar explícito lo que todavía no ha sido revisado visualmente.

**Principio final:** VINOVA PRO debe operar como una concesionaria real, no como una colección de pantallas. Cada dato y acción debe tener propietario, ámbito, trazabilidad, persistencia, permisos, pruebas y una utilidad empresarial demostrable.

