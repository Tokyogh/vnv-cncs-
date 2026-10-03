# F00 — Auditoría visual + REFERENCE LOCK

Estado: COMPLETA. Este documento es el mapa de arquitectura visual vigente y el
plan técnico para F01+.

## 1. REFERENCE LOCK

`docs/ui/reference-v2.png` es la referencia canónica (collage de 8 pantallas,
1216x1293 px). No se modifica.

Derivados generados (solo análisis, no son referencia):

| Artefacto | Contenido |
| --- | --- |
| `docs/ui/panels/panel_01..08.png` | recortes de cada pantalla del collage |
| `docs/ui/reference-panels.json` | bounding box de cada panel |
| `docs/ui/reference-geometry.md` | bandas horizontales/verticales y bloques por panel |
| `docs/ui/reference-spec.md` | spec compacta en CSS px (header, botones, cards, navy) |

Escala de medición: los crops miden 599 px de ancho para una ventana de diseño
de 1440 px → `PANEL_SCALE = 0.4167`; todo valor del spec está convertido a CSS px.

Hallazgos objetivos de la referencia:

- Paleta: azul primario saturado (medición: `#0050B0`–`#0060C0`, coherente con
  el canónico `#006BC7` degradado por compresión del screenshot).
- Texto navy: medición `#102030`–`#203040` → coherente con `#0B1F3A`.
- Fondo dominante por pantalla: `#F8F8F8` (blanco/ice), no gris oscuro.
- Header público: banda superior clara de 60–72 CSS px.
- Panel 08 (dashboard): barra lateral navy a la izquierda + contenido claro.
- Paneles 04 (servicios) y 07 (login) contienen fotografía a ancho completo /
  bloque oscuro respectively.

## 2. ARQUITECTURA VISUAL ACTUAL

### 2.1 CSS activo

Cargado por `templates/components/head_assets.html` en orden:

| Archivo | Líneas | `!important` | Contenido |
| --- | --- | --- | --- |
| `static/css/ui/core.css` | 185 | 0 | tokens light/dark + reset + base |
| `static/css/ui/components.css` | 377 | 2 | botones, inputs, cards, badges, tablas, modal |
| `static/css/ui/layouts.css` | 157 | 0 | app-shell, sidebar, main-content, topbar, public layout |
| `static/css/ui/pages.css` | 959 | 2 | estilos por página (archivo monolítico) |
| `static/css/ui/themes/light.css` | 109 | 0 | overrides de tema claro |
| `static/css/ui/responsive.css` | 252 | 0 | media queries |
| `static/css/ui/accessibility.css` | 33 | 8 | skip-link, foco, targets táctiles |

Problemas:

1. No existe la arquitectura `core/ components/ layouts/ pages/ responsive/ themes/`
   del AGENTS §9: todo vive plano en `static/css/ui/`.
2. `pages.css` (959 líneas) concentra estilos de páginas heterogéneas.
3. El tema claro vive en un archivo aparte que **redefine** tokens: doble fuente
   de verdad.
4. `accessibility.css` usa `!important` como parche.
5. No hay tokens de spacing/radius/shadow canónicos (valores arbitrarios).
6. Paleta divergente: `--primary: #1769e8` vs canónico `#006BC7`.

### 2.2 Plantillas → layout → CSS → JS

| Pantalla | Template | Layout | CSS principal | JS |
| --- | --- | --- | --- | --- |
| Home | `templates/dashboard/public_home.html` | `base/public.html` | `.public-hero`, `.public-section`, `.vehicle-card`, `.service-*`, `.about-*` | `vinova.js`, `model_viewer.js` |
| Catálogo | `templates/vehicles/catalog.html` | `base/public.html` | `.catalog-hero`, `.public-toolbar`, `.vehicle-grid` | `vinova.js`, htmx modal |
| Detalle vehículo | **no existe página pública** (solo `vehicles/<pk>/modal/` con htmx) | parcial `vehicles/partials/vehicle_detail_modal.html` | `.vehicle-detail-modal` | htmx |
| Servicios | sección `#servicios` dentro de Home | `base/public.html` | `.service-band`, `.services-grid` | — |
| Nosotros | sección `#nosotros` dentro de Home | `base/public.html` | `.public-about`, `.about-stats` | — |
| Contacto | `templates/leads/public/request_form.html` (`/leads/request/`) | `base/public.html` | `.public-form-*` | `vinova.js` |
| Login | `templates/accounts/login.html` (HTML propio, no extiende layout) | — | `.split-login`, `.login-form-panel` | `theme.js` |
| Dashboard staff | `templates/dashboard/staff_dashboard.html` + `role_*.html` | `base/base.html` | `.app-shell`, `#staff-sidebar`, `.topbar`, `.kpi-*` | `vinova.js` |

### 2.3 Layouts compartidos

- `templates/base/public.html`: shell público (header + drawer móvil + footer).
  Navegación actual: Inicio, Vehículos, Servicios, Nosotros, Contacto.
- `templates/base/base.html`: shell staff (sidebar + topbar + main).
- `templates/components/sidebar.html`: navegación staff (264 px actuales).
- `templates/components/head_assets.html`: carga de CSS/JS + versión de caché.

### 2.4 JS

- `static/js/theme.js` — light/dark, persistido en `localStorage['vinova-theme']`.
- `static/js/vinova.js` — drawer, theme toggle, tooltips, htmx helpers.
- `static/js/model_viewer.js` — visor de ficha del vehículo.
- htmx 2.0.10 vía `static/vendor/htmx/htmx.min.js`.

### 2.5 Assets

No hay fotografías definitivas. El sistema usa "asset slots" vacíos con
`data-asset-slot` (`hero-home`, `vehicle-photo`, `showroom-about`,
`workshop-services`, `auth-cover`). Los vehículos sin media caen en
`.vehicle-image-placeholder`.

## 3. MEDICIÓN DEL ESTADO ACTUAL (1440x900, light)

Capturado con `scripts/ui/shots.py --label baseline`
(`run/ui/baseline/geometry.json` + PNG).

| Pantalla | Hallazgo |
| --- | --- |
| Home | `h1` 72 px, header 64 px, doc 4021 px; sin hero fotográfico real |
| Catálogo | **doc = 900 px** (sin gridUtilizable), `h1` 41.6 px, sin filtros |
| Detalle | **404** — la ruta pública no existe |
| Servicios | heredado de Home; sin hero fotográfico a ancho completo |
| Nosotros | heredado de Home; 3 estadísticas (referencia pide 4) |
| Contacto | 1458 px, 1 formulario; sin zona de información/3 columnas |
| Login | `h1` 38.4 px; falta "Recordarme" y "¿Olvidaste tu contraseña?" |
| Dashboard | sidebar 264 px (objetivo 230–250), topbar 113 px (objetivo 64–72) |

Overflow horizontal: ninguno detectado en 1440x900 (buena base).

## 4. PLAN TÉCNICO F01+

1. **F01** — Crear `static/css/ui/core/{tokens,reset,base,typography}.css` con la
   paleta canónica y escalas de spacing/radius/shadow. Mover tokens fuera de
   `core.css`/`themes/light.css` (una sola fuente de verdad). Mantener los
   nombres de token existentes para no romper componentes.
2. **F02** — Header público 64–72 px, container 1200 px, nav activa, drawer móvil.
3. **F03** — Home: hero horizontal (texto 45% / foto 55%), 4 beneficios, sliders.
4. **F04** — Catálogo: filtros marca/modelo/precio/año/tipo, contador, orden,
   sidebar de categorías + grid compacto.
5. **F05** — Nueva vista pública de detalle (`/vehicles/<slug>/`) reutilizando
   `Vehicle`, `VehicleMedia`, `VehicleCommercialHighlight`, `VehiclePartSpecification`.
   Solo lectura; la ficha modal existente se conserva.
6. **F06** — Servicios: hero fotográfico + 4 tarjetas con acentos.
7. **F07** — Nosotros: layout horizontal + 4 estadísticas (datos reales del
   modelo, sin inventar cifras).
8. **F08** — Contacto: 3 zonas (información / formulario / foto + sucursales).
9. **F09** — Login 50/50 con panel de formulario; verificar soporte real de
   "recordarme" / recuperación antes de mostrarlos.
10. **F10/F11** — Staff shell (sidebar 240 px, topbar 68 px) + dashboard KPI.
11. **F12..F16** — módulos, responsive, dark, assets, polish.

## 5. COMANDOS DE VALIDACIÓN

```powershell
docker compose up -d
docker compose exec -T web python scripts/ui/shots.py --label <nombre> --viewports 1440x900 --themes light,dark
python scripts/ui/ref_spec.py          # re-extrae la spec de la referencia
docker compose exec -T web python manage.py check
```