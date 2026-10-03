# VINOVA PRO — AGENTS.md
# VISUAL REBUILD v2
# REFERENCE-DRIVEN DEVELOPMENT

==================================================
0. EXECUTION STATE — READ FIRST
==================================================

CURRENT_PHASE: FASE 1
PHASE_STATUS: IN_PROGRESS
CURRENT_STEP: F1-2
RESUME: F00 cerrada (audit-f00.md). F01 core layer en pie: core/{tokens,reset,base,typography}.css + components/*.css, paleta canónica viva (#006BC7). Falta cerrar F01 con verificación de tokens sin regresión y pasar a F02.
LAST_COMPLETED: F00

REGLA:

Este bloque es el estado oficial de la iniciativa.

NO inferir la fase por:
- commits
- fechas
- archivos modificados
- memoria del agente
- reportes anteriores

Usar siempre este estado.

Si PHASE_STATUS = IN_PROGRESS:
reanudar CURRENT_PHASE desde CURRENT_STEP.

Si PHASE_STATUS = READY:
iniciar CURRENT_PHASE.

NO revisar fases eliminadas.

==================================================
1. OBJETIVO
==================================================

Reconstruir visualmente VINOVA PRO tomando como referencia
principal la imagen proporcionada por el usuario.

La referencia es una ESPECIFICACIÓN VISUAL, no inspiración.

Objetivo:

- alta fidelidad visual
- CSS modular
- responsive real
- Light/Dark
- identidad automotriz corporativa
- componentes consistentes
- mantener funcionalidad existente

La implementación debe adaptarse a la referencia.

NO hacer que la referencia se adapte a la implementación.

==================================================
2. REFERENCIA CANÓNICA
==================================================

REFERENCE_FILE:

docs/ui/reference-v2.png

Debe contener exactamente la imagen de referencia entregada
por el usuario.

No modificarla.

IMPORTANTE:

La imagen es un COLLAGE de 8 pantallas.

NO implementar el collage.

Reconstruir cada pantalla como una página independiente.

Las etiquetas:

01. Inicio / Home
02. Catálogo
03. Detalle
04. Servicios
05. Nosotros
06. Contacto
07. Login
08. Dashboard

son anotaciones de la referencia y NO forman parte de la UI.

La zona exterior del collage tampoco forma parte de la UI.

==================================================
3. OBJETIVO VISUAL GLOBAL
==================================================

VINOVA debe parecer:

- plataforma automotriz empresarial
- corporativa
- moderna
- limpia
- profesional
- premium
- precisa
- tecnológica
- accesible

NO utilizar:

- cyberpunk
- neon
- RGB
- gamer
- glow excesivo
- sombras fluorescentes
- gradientes futuristas
- glassmorphism excesivo
- estética SaaS genérica

La referencia tiene prioridad sobre cualquier interpretación.

==================================================
4. REFERENCIA GEOMÉTRICA
==================================================

Viewport principal de validación:

1440x900

Responsive mínimo:

390x844
768x1024
1440x900

Targets generales iniciales:

Public header:
64–72px

Staff sidebar desktop:
aprox. 230–250px

Container público:
aprox. 1180–1240px

Cards:
radius aproximado 8–14px

Buttons:
aprox. 38–44px de alto

Inputs:
aprox. 38–44px de alto

La medida final debe ajustarse mediante comparación visual.

NO aceptar diferencias grandes de:

- ancho
- alto
- proporción
- alineación
- spacing
- wrapping

==================================================
5. PALETA VISUAL CANÓNICA
==================================================

Centralizar mediante CSS variables.

Primary:
#006BC7

Primary hover:
#0057A8

Primary dark:
#004C96

Navy:
#0B1F3A

Navy dark:
#07172B

Text:
#0B1F3A

Text secondary:
#52647A

Text muted:
#718096

Background:
#F7F9FC

Background blue:
#EEF6FD

Surface:
#FFFFFF

Surface soft:
#F4F8FC

Border:
#DCE6F0

Success:
#18B67A

Info/Cyan:
#18A7D8

Violet:
#7657E8

Warning:
#F2A93B

Danger:
#D94B5B

Dark surface:
#101D2E

Dark surface 2:
#16263A

Dark border:
#2A3B50

Dark text:
#F5F8FC

Dark muted:
#AAB8C8

REGLA:

No repetir hexadecimales arbitrariamente.

Usar tokens.

Si la comparación visual demuestra que un valor necesita ajuste,
ajustar el token central, no crear excepciones.

==================================================
6. TIPOGRAFÍA
==================================================

La tipografía debe ser:

- moderna
- limpia
- corporativa
- altamente legible

Mantener la familia ya existente si visualmente corresponde.

Centralizar:

font-family
font-size
font-weight
line-height
letter-spacing

Jerarquía aproximada:

body:
14–16px

small:
12–13px

h1 público:
42–56px desktop

hero h1:
48–64px desktop

h2:
30–40px

h3:
20–26px

mobile:
reducir proporcionalmente sin perder jerarquía.

No permitir:

- texto cortado
- wrapping accidental
- títulos verticales involuntarios
- columnas demasiado estrechas

==================================================
7. SPACING
==================================================

Usar escala centralizada:

4
8
12
16
20
24
32
40
48
64
80

Crear tokens.

Evitar valores arbitrarios repetidos.

El spacing final debe seguir la referencia.

==================================================
8. RADIOS / BORDERS / SHADOWS
==================================================

Radius:

sm:
6px

md:
8px

lg:
12px

xl:
16px

pill:
999px

Borders:

1px sólidos y suaves.

Shadows:

sutiles y neutrales.

NO utilizar:

- glow
- sombras RGB
- sombras azules intensas
- múltiples sombras innecesarias

==================================================
9. CSS ARCHITECTURE
==================================================

Mantener CSS modular.

Arquitectura conceptual:

static/css/ui/
    core/
    components/
    layouts/
    pages/
    responsive/
    themes/

CORE:
tokens
reset
base
typography

COMPONENTS:
buttons
inputs
cards
badges
header
navigation
sidebar
drawer
modal
tabs
tables
filters
vehicle-card
service-card
forms
KPI

LAYOUTS:
public
staff
auth
containers
grids

PAGES:
home
catalog
vehicle-detail
services
about
contact
login
dashboard
staff modules

RESPONSIVE:
breakpoints
mobile
tablet
responsive utilities

THEMES:
light
dark

NO crear nuevamente un CSS monolítico.

NO reactivar CSS legacy sin comprobar dependencias.

NO usar !important como parche.

==================================================
10. COMPONENTES
==================================================

Componentes compartidos deben tener una única base visual.

Especialmente:

- public header
- staff sidebar
- mobile drawer
- buttons
- inputs
- cards
- badges
- filters
- tables
- modals
- vehicle cards
- service cards
- KPI cards
- forms

Si el mismo componente aparece en varias páginas:

misma base visual.

Las diferencias deben venir de variantes/tokens,
no de duplicación.

==================================================
11. RESPONSIVE
==================================================

Responsive = recomposición.

NO simplemente reducir Desktop.

Mobile debe poder cambiar:

- navegación
- sidebar
- grids
- filtros
- formularios
- tablas
- modales
- imágenes
- botones

NO permitir:

- overflow horizontal accidental
- contenido cortado
- sidebar permanente ocupando toda la pantalla
- header excesivamente alto
- botones fuera de viewport
- tablas inutilizables

Staff mobile:

sidebar => drawer/off-canvas.

Public mobile:

header => navegación compacta/drawer.

==================================================
12. IMÁGENES
==================================================

Las fotografías forman parte de la composición.

Assets principales:

- hero Home
- vehículos
- showroom
- workshop
- contacto
- login

Referencia visual:

Home:
SUV Hyundai Tucson plateado + showroom moderno.

Detalle:
vehículo protagonista + galería.

Servicios:
taller automotriz + técnico.

Nosotros:
showroom moderno.

Contacto:
fachada/sucursal.

Login:
vehículo oscuro / ambiente nocturno.

No deformar imágenes.

Usar:

object-fit
object-position

y overlays/masks cuando sean necesarios.

NO incrustar texto obligatorio dentro de la imagen.

==================================================
13. DARK MODE
==================================================

Dark mode debe conservar el lenguaje corporativo.

Base:

navy
graphite
dark surfaces
light text
corporate blue

NO:

black + neon
cyan glow
RGB
gaming aesthetic

El Light Mode de la referencia tiene prioridad durante
la reconstrucción inicial.

==================================================
14. FUNCIONALIDAD
==================================================

No modificar innecesariamente:

- backend
- modelos
- permisos
- autenticación
- autorización
- ventas
- inventario
- CRM
- facturación
- APIs
- Celery
- seguridad

La UI debe representar funcionalidad existente.

NO inventar funcionalidades solo para parecerse a la imagen.

Los datos de la referencia son ejemplos visuales.

NO hardcodear precios, usuarios, estadísticas, etc.

==================================================
15. SEGURIDAD
==================================================

Nunca sacrificar:

- autenticación
- autorización
- permisos
- CSRF
- CSP
- sesiones
- scopes
- validaciones
- uploads

No introducir scripts inline inseguros.

==================================================
16. DESARROLLO AUTÓNOMO
==================================================

Durante esta iniciativa NO solicitar revisión humana
al terminar cada fase.

El agente debe:

INSPECTAR
→ IMPLEMENTAR
→ TEST
→ SCREENSHOT
→ COMPARAR
→ CORREGIR
→ REGRESIÓN
→ COMMIT
→ SIGUIENTE FASE

Continuar automáticamente.

Preguntar únicamente por:

- bloqueo real
- decisión funcional inexistente
- riesgo destructivo
- pérdida de datos
- credenciales
- cambio arquitectónico mayor

==================================================
17. VALIDACIÓN VISUAL
==================================================

Tests técnicos NO equivalen a fidelidad visual.

Validar visualmente:

- geometría
- layout
- proporciones
- spacing
- tipografía
- colores
- imágenes
- iconos
- bordes
- sombras
- responsive
- contraste
- estados

Capturar screenshots reales.

Comparar contra:

docs/ui/reference-v2.png

No declarar VISUAL APPROVED.

Solo:

TECHNICAL UI PASS

hasta finalizar toda la roadmap.

La aprobación visual final corresponde al usuario.

==================================================
18. HANDOFF OPENCODE → CODEX
==================================================

El estado de AGENTS.md es la fuente de verdad.

Si OpenCode se queda sin tokens:

NO rehacer auditoría completa.

Codex debe:

1. leer STATE;
2. identificar CURRENT_PHASE;
3. identificar CURRENT_STEP;
4. leer únicamente esa fase;
5. revisar git status/diff;
6. revisar únicamente archivos relacionados;
7. continuar.

NO revisar fases anteriores salvo evidencia de regresión.

NO reiniciar la iniciativa.

NO revertir trabajo.

==================================================
19. CHECKPOINTS
==================================================

Si una fase tiene varios pasos:

actualizar:

CURRENT_STEP
RESUME

después de cada bloque importante.

Ejemplo:

CURRENT_PHASE: FASE 4
PHASE_STATUS: IN_PROGRESS
CURRENT_STEP: F4-2
RESUME: "Header y filtros terminados; falta grid de vehículos."

Si el agente se queda sin tokens aquí,
el siguiente agente continúa desde ese punto.

No hacer commits por cada checkpoint.

El checkpoint puede quedar sin commit.

==================================================
20. FINALIZACIÓN DE FASE
==================================================

Una fase solo termina cuando:

[ ] implementación completa
[ ] comparación visual realizada
[ ] problemas visuales corregidos
[ ] responsive validado si corresponde
[ ] regresiones verificadas
[ ] tests relevantes pasan
[ ] screenshot final de fase
[ ] código limpio

Después:

1. actualizar LAST_COMPLETED;
2. cambiar CURRENT_PHASE;
3. cambiar CURRENT_STEP;
4. cambiar PHASE_STATUS a READY;
5. eliminar SOLO el bloque de la fase terminada;
6. commit de código + AGENTS;
7. continuar inmediatamente.

NO eliminar reglas permanentes.

NO eliminar fases futuras.

NO renumerar fases.

==================================================
21. REGLA DE ELIMINACIÓN DE FASE
==================================================

Cada fase estará delimitada:

BEGIN PHASE FXX
...
END PHASE FXX

Al terminar:

ELIMINAR TODO ese bloque.

Esto reduce progresivamente el tamaño de AGENTS.md.

NO borrar:

- STATE
- reglas permanentes
- tokens
- arquitectura
- fases pendientes

==================================================
22. SI HAY REGRESIÓN
==================================================

Si una modificación rompe una fase anterior:

hacer el mínimo fix necesario.

NO reabrir toda la fase anterior.

NO rehacer auditoría completa.

Después volver a CURRENT_PHASE.

==================================================
23. GIT
==================================================

Antes de modificar:

git status
git branch

Preservar cambios existentes.

NO utilizar sin autorización:

git reset --hard
git clean
git push --force
git push --force-with-lease
docker compose down -v

No revertir trabajo automáticamente.

Commit por fase.

NO push salvo autorización explícita.

==================================================
24. ARCHIVOS PROTEGIDOS
==================================================

NO modificar:

.env
.env.staging
nd.txt

nd.txt está fuera de alcance.

NO:

- inspeccionarlo
- imprimirlo
- limpiarlo
- modificarlo
- reportar su contenido
- limpiar Git history relacionado

==================================================
25. REPORTES
==================================================

Minimizar texto.

Tools > narration.

No narrar comandos.

No narrar cada cambio.

Al finalizar una fase:

FASE:
ESTADO:
CAMBIOS:
TESTS:
SCREENSHOT:
COMMIT:
RESUME:

Luego continuar.

==================================================
26. ORDEN DE CORRECCIÓN
==================================================

Siempre:

1. estructura
2. layout
3. responsive
4. proporciones
5. spacing
6. tipografía
7. imágenes
8. colores
9. borders/radius
10. shadows
11. iconos
12. microdetalles

No pulir sombras mientras el layout esté mal.

==================================================
27. PHASE ROADMAP
==================================================

Las siguientes fases son SECUENCIALES.

NO saltar.

NO fusionar varias fases sin completar sus validaciones.

==================================================
BEGIN PHASE F00
AUDITORÍA + REFERENCE LOCK
==================================================

Objetivo:

determinar exactamente qué CSS/HTML/JS está generando
actualmente las pantallas.

Analizar:

- CSS activo
- CSS legacy
- imports
- variables
- componentes
- layouts
- templates
- media queries
- inline styles/scripts
- duplicaciones
- !important
- reglas globales

Mapear:

pantalla → template → layout → CSS → JS → assets.

Confirmar que:

docs/ui/reference-v2.png

es la referencia canónica.

NO rediseñar todavía.

Resultado:

mapa de arquitectura visual + plan técnico para F01.

==================================================
END PHASE F00


==================================================
BEGIN PHASE F01
FOUNDATIONS / DESIGN TOKENS
==================================================

Construir/normalizar:

- colores
- typography
- spacing
- radius
- shadows
- borders
- containers
- breakpoints
- transitions
- z-index

Usar la paleta definida arriba.

Objetivo:

crear una base visual única que permita reproducir la referencia
sin valores arbitrarios.

NO reconstruir todavía las páginas completas.

Validar que los tokens no rompan funcionalidad existente.

==================================================
END PHASE F01


==================================================
BEGIN PHASE F02
PUBLIC SHELL
==================================================

Reconstruir el shell público.

Header objetivo:

izquierda:
VINOVA

centro:
Vehículos
Servicios
Nosotros
Contacto

derecha:
buscar
usuario
Ingresar

Características:

- blanco
- compacto
- limpio
- alineación precisa
- border inferior sutil
- azul corporativo
- navegación activa clara

Desktop:
navegación horizontal.

Mobile:
logo + acciones + drawer.

Debe ser compartido por:

Home
Catálogo
Detalle
Servicios
Nosotros
Contacto

==================================================
END PHASE F02


==================================================
BEGIN PHASE F03
HOME
==================================================

Referencia:

"Tu próximo viaje comienza aquí"

Composición:

hero horizontal.

Izquierda:
- eyebrow/contexto
- H1 grande
- "aquí" azul
- descripción
- CTA principal azul
- CTA secundario blanco

Derecha:
- SUV protagonista
- showroom
- integración con fondo

Abajo:
- indicadores de carrusel
- franja de 4 beneficios

Beneficios:

- asesoría personalizada
- opciones de financiamiento
- servicio y postventa
- sucursales

Visual:

- fondo blanco/ice
- mucho aire
- azul corporativo
- imagen dominante
- texto oscuro navy

No convertir hero en una tarjeta genérica.

Mobile:
hero apilado y fotografía preservando protagonismo.

==================================================
END PHASE F03


==================================================
BEGIN PHASE F04
CATÁLOGO
==================================================

Header igual al público.

Zona superior:

- H1
- subtítulo
- filtros
- búsqueda

Filtros:

Marca
Modelo
Precio
Año
Tipo

Búsqueda a la derecha.

Debajo:

contador de resultados
ordenamiento

Contenido:

sidebar de categorías + grid.

Categorías:

SUV
Sedán
Hatchback
Pickup
Híbrido/Eléctrico
Comercial

Vehicle card:

- fotografía
- favorito
- badge
- marca/modelo
- metadata
- precio
- CTA

Cards compactas.

No crear filtros verticales gigantes en desktop.

Mobile:
filtros compactos/panel.

==================================================
END PHASE F04


==================================================
BEGIN PHASE F05
DETALLE DE VEHÍCULO
==================================================

Layout:

izquierda:
galería

derecha:
información comercial.

Galería:

- thumbnails verticales
- imagen principal
- botón 360°

Información:

- marca
- modelo
- disponibilidad
- precio
- CTA principal
- CTA secundario

Specs:

- transmisión
- combustible
- pasajeros
- tipo

Tabs:

Características
Equipamiento
Dimensiones
Galería

Cards de especificaciones debajo.

Fotografía debe ser protagonista.

==================================================
END PHASE F05


==================================================
BEGIN PHASE F06
SERVICIOS / POSTVENTA
==================================================

Hero:

fotografía de taller a ancho completo.

Overlay navy/oscuro.

Izquierda:

"Tu vehículo
siempre en las
mejores manos"

Texto + CTA.

Debajo:

4 servicios.

1. Servicio técnico
2. Repuestos originales
3. Agendamiento en línea
4. Asesoría postventa

Cada uno:

icono
título
descripción

Acentos:

blue
cyan
green
violet

moderados.

==================================================
END PHASE F06


==================================================
BEGIN PHASE F07
NOSOTROS
==================================================

Layout horizontal.

Izquierda:

"SOBRE VINOVA"

"Más que vehículos,
impulsamos historias"

Descripción.

CTA.

Derecha:

showroom automotriz.

Abajo:

estadísticas horizontales.

- años de experiencia
- sucursales
- clientes satisfechos
- profesionales

Debe sentirse institucional y premium.

==================================================
END PHASE F07


==================================================
BEGIN PHASE F08
CONTACTO
==================================================

Tres zonas:

izquierda:
información

centro:
formulario

derecha:
fotografía vertical + tarjeta.

Información:

Ventas
Postventa
Matriz

Formulario:

Nombre
Correo
Teléfono
Motivo
Mensaje

CTA:

Enviar solicitud

Fotografía:

sucursal/showroom.

Tarjeta:

"Nuestras sucursales"

Responsive:

apilar sin overflow.

==================================================
END PHASE F08


==================================================
BEGIN PHASE F09
LOGIN
==================================================

Desktop:

50/50.

Izquierda:

fotografía oscura de vehículo.

VINOVA.

"Bienvenido de vuelta"

texto.

Información inferior.

Derecha:

fondo blanco.

"Iniciar sesión"

subtexto.

Campos:

Correo electrónico
Contraseña

Recordarme.

¿Olvidaste tu contraseña?

CTA azul.

Contacto inferior.

Evitar absolutamente:

- texto partido verticalmente
- columnas demasiado estrechas
- contenido cortado
- overflow

Mobile:

recomposición real.

==================================================
END PHASE F09


==================================================
BEGIN PHASE F10
STAFF SHELL
==================================================

Staff diferente al público.

Sidebar:

navy profundo.

Items:

Inicio
CRM
Ventas
Inventario
Postventa
Clientes
Finanzas
Reportes
Administración

Elemento activo:

blue.

Content:

fondo claro
topbar
search
usuario
notificaciones
branch selector

Mobile:

sidebar => drawer.

Nunca sidebar fijo ocupando toda la pantalla.

==================================================
END PHASE F10


==================================================
BEGIN PHASE F11
STAFF DASHBOARD
==================================================

Referencia:

sidebar navy + contenido claro.

Top:

search
notifications
branch
user

Heading:

Resumen ejecutivo

KPI cards:

Ventas
Ingresos
Reservas
Conversión

Cada KPI:

valor grande
variación
indicador

Contenido inferior:

gráfico de evolución
actividad reciente

Mantener alta densidad empresarial.

No convertir en dashboard de marketing.

==================================================
END PHASE F11


==================================================
BEGIN PHASE F12
STAFF MODULES
==================================================

Aplicar el mismo sistema visual a:

- Vehículos
- Inventario
- CRM
- Ventas
- Postventa
- Clientes
- Finanzas
- Reportes
- Usuarios
- Roles

Reglas:

- filtros compactos
- tablas legibles
- acciones consistentes
- cards KPI cuando correspondan
- forms compactos
- spacing empresarial

No reconstruir cada módulo como sistema independiente.

==================================================
END PHASE F12


==================================================
BEGIN PHASE F13
RESPONSIVE GLOBAL
==================================================

Validar:

390x844
430x932
768x1024
1024x768
1280x800
1440x900

Revisar:

- header
- navegación
- drawer
- sidebar
- grids
- cards
- filtros
- tablas
- formularios
- modales
- imágenes
- botones

Eliminar:

- overflow
- cortes
- columnas imposibles
- scroll accidental
- controles inaccesibles

==================================================
END PHASE F13


==================================================
BEGIN PHASE F14
DARK MODE
==================================================

Aplicar Light/Dark mediante tokens.

Dark:

navy
graphite
dark surfaces
white/light text
blue primary

Validar:

Home
Catálogo
Detalle
Servicios
Contacto
Login
Dashboard
Staff modules

No cambiar la geometría para implementar Dark.

Solo adaptar superficie, contraste y tokens.

==================================================
END PHASE F14


==================================================
BEGIN PHASE F15
FINAL ASSETS
==================================================

Integrar assets definitivos.

Prioridad:

1. logo
2. Home hero
3. vehículos
4. showroom
5. workshop
6. contacto
7. login

Validar:

- resolución
- crop
- object-position
- contraste
- integración con fondo
- overlays

No permitir placeholders dominantes en la versión final.

==================================================
END PHASE F15


==================================================
BEGIN PHASE F16
FINAL VISUAL POLISH
==================================================

Última fase.

Comparar todas las pantallas contra la referencia.

Ajustar:

- 1–3px spacing
- tamaños
- line-height
- alineaciones
- botones
- inputs
- cards
- imágenes
- crop
- colores
- borders
- radius
- shadows
- iconos
- jerarquía

Validar:

Home
Catálogo
Detalle
Servicios
Nosotros
Contacto
Login
Dashboard

Desktop + mobile.

Ejecutar regresión completa.

Crear screenshots finales.

NO modificar funcionalidad salvo regresión causada por la UI.

Al completar:

- actualizar STATE
- no eliminar F16 hasta validar completamente
- commit final
- dejar `PHASE_STATUS: COMPLETE`

Solo después de esto:

SOLICITAR REVISIÓN VISUAL DEL USUARIO.

==================================================
END PHASE F16
==================================================