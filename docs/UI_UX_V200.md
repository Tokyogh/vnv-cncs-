# VINOVA PRO — UI/UX Design System v4 (Editorial Automotive)

## Resumen
Sistema de diseño corporativo/automotriz profesional aplicado SOBRE la arquitectura existente (161 templates, 427+ clases CSS). Arquitectura en capas: TOKENS → BASE → COMPONENTS → LAYOUTS → PAGES → RESPONSIVE → A11Y → PRINT. Temas claro/oscuro nativos, responsive completo, accesibilidad y performance.

Corresponde a la **UI recovery** de v2.0.0 (POST-ROADMAP). El primer intento fue rechazado por look genérico; v3 reconstruyó el sistema con superposición limpia sobre el legacy tokenizado; v4 ejecuta el **RECOVERY PASS editorial**: azul como acento (nunca fondo pantalla), hero de portada con fotografía protagonista (50/50→46/54), login split con cover `auth-cover`, catálogo/solicitudes sin banner navy, responsive multi-viewport sin overflow.

## Assets Pendientes
- Logo oficial Vinova Pro (reemplazar marca "V" placeholder).
- Favicon.
- **hero-home** (`hero-frame`): fotografía editorial del vehículo destacado.
- **vehicle-demo** (`vehicle-image-placeholder` / `.vehicle-media-grid`): las imágenes del vehículo.
- **showroom-about** / **workshop-services** (secciones institucionales).
- **contact-location** (sucursales / ficha de contacto).
- **auth-cover** (`login-intro .auth-cover`): fotografía de showroom con overlay dado en CSS (la imagen se reemplaza sin tocar CSS).
- Fotos de vehículos en detalle/modal.
- Los placeholders ya presentan una silueta automotriz SVG (data-uri) hasta que existan los assets reales.

## Cómo Ejecutar
```bash
# Sin Docker (desarrollo local)
python manage.py runserver
# El CSS se carga automáticamente, no hay build step

# Con Docker
docker compose up -d
# Acceder a http://localhost:8000

# Theme toggle: botón "Oscuro/Claro" en sidebar, topbar, nav pública, login
```

## Arquitectura de Archivos

```
static/css/
  vinova.css          # Legacy tokenizado (v0.5-v2.0): ~64.6KB, 852 reglas.
                      #   ~70 colores hardcoded convertidos a var(--...).
                      #   NO ELIMINAR — capa base.
  design-system.css   # Design System v3: ~56.7KB, 1115 líneas.
                      #   Arquitectura: TOKENS→BASE→COMPONENTS→LAYOUTS→PAGES.
                      #   Aplica SOBRE vinova.css.
static/js/
  vinova.js           # Theme toggle + searchable selects + modals + imports.
templates/
  base/base.html      # Staff shell (no-flash + theme toggle + ambas CSS).
  base/public.html    # Public shell (no-flash + theme toggle + ambas CSS).
  accounts/login.html # Login standalone (no-flash + theme toggle + ambas CSS).
  components/sidebar.html # Sidebar staff (theme toggle).
```

Ambos CSS se cargan en cada base template. `design-system.css` define valores de tokens y toda la capa de componentes/páginas; `vinova.css` usa variables token.

## Paleta de Colores

### Light Theme (`:root`)
| Token | Valor | Uso |
|-------|-------|-----|
| `--primary` | `#0f2f4d` | Azul corporativo profundo, CTA principal |
| `--primary-2` | `#1b5e86` | Azul secundario, gradients |
| `--primary-3` | `#2b7cb4` | Azul claro, acentos, focus |
| `--primary-soft` | `#e6f0f8` | Fondos azules suaves |
| `--primary-soft-2` | `#d7e6f2` | Hover de soft |
| `--accent` | `#c8a24a` | Dorado premium, eyebrow, CTA hero |
| `--accent-soft` | `#f5edda` | Fondo dorado suave |
| `--bg` | `#eef1f5` | Fondo general |
| `--surface` | `#ffffff` | Tarjetas, paneles, modales |
| `--surface-2` | `#f5f7fa` | Fondos secundarios, thead |
| `--surface-3` | `#e9eef4` | Fondos terciarios, hover |
| `--surface-raised` | `#ffffff` | Superficies elevadas |
| `--text` | `#16283a` | Texto principal |
| `--text-2` | `#3d5167` | Texto secundario |
| `--muted` | `#6b7d90` | Texto deshabilitado, metadatos |
| `--on-primary` | `#ffffff` | Texto sobre primary |
| `--border` | `#dbe3ec` | Bordes generales |
| `--border-strong` | `#c3d0dd` | Bordes activos, hover |
| `--success` / `--success-bg` | `#1f7a4d` / `#e4f4ec` | Estados exitosos |
| `--warning` / `--warning-bg` | `#9a6a12` / `#fbf1dc` | Advertencias |
| `--danger` / `--danger-bg` | `#b4231c` / `#fbe9e7` | Errores |
| `--info` / `--info-bg` | `#1f6aa5` / `#e7f1fa` | Información |

### Dark Theme (`[data-theme="dark"]`)
Invierte la jerarquía de superficies con tonos azul-pizarra:
| Token | Valor | Uso |
|-------|-------|-----|
| `--bg` | `#0e1620` | Fondo general |
| `--surface` | `#16222f` | Tarjetas, paneles |
| `--surface-2` | `#1c2a39` | Fondos secundarios |
| `--surface-3` | `#223448` | Terciarios |
| `--primary` | `#7fb4e0` | Azul claro legible |
| `--primary-3` | `#5b93c4` | Acents claros |
| `--accent` | `#d3b576` | Dorado más cálido |
| `--text` | `#e6edf4` | Texto claro |
| `--muted` | `#8b9fb4` | Texto deshabilitado |
| `--on-primary` | `#082033` | Texto sobre primary |
| borders | `#2a3b4d` / `#3a4f63` | Bordes re-encendidos |

## Theme System

### Mecanismo
1. **No-flash script** inline en `<head>`: lee `localStorage('vinova-theme')` (o `system` → `prefers-color-scheme`) y aplica `data-theme` en `<html>` antes del primer paint.
2. **Theme toggle** (`data-theme-toggle`) en sidebar, topbar, nav pública, login: conmuta `data-theme` y persiste en `localStorage`.
3. **Iconos** — reglas NO contradictorias corregidas:
   ```css
   .theme-toggle .ico-moon { display: inline; }   /* light: muestra luna */
   .theme-toggle .ico-sun  { display: none; }
   [data-theme="dark"] .theme-toggle .ico-moon { display: none; }
   [data-theme="dark"] .theme-toggle .ico-sun  { display: inline; }
   ```
4. **Interacción dark**: los colores de estado (`.state-*`, `.crm-status-*`, `.audit-*`) usan pares `*-bg`/`color` token que se adaptan automáticamente (ej. `background:var(--success-bg); color:var(--success)`).

### Persistencia
- Key: `vinova-theme` · Valores: `'light'`, `'dark'`, `'system'` · Default: `'system'`.

### Overrides dark de heroes legacy
`vinova.css` conserva `linear-gradient(135deg,#ffffff,…)` en heroes de rol. Se añade override en `design-system.css`:
```css
[data-theme="dark"] .role-dashboard-hero, .profile-public-hero, .help-search-hero,
[data-theme="dark"] .admin-hero, .branch-hero, .seller-hero, /* + role heroes */
  { background: linear-gradient(135deg, var(--surface), var(--surface-2)); }
[data-theme="dark"] .catalog-hero, .public-hero { background: linear-gradient(135deg, #0b1c2b, #123b63 55%, #1b5e86); }
```

## Design Tokens

### Radio
| Token | Valor |
|-------|-------|
| `--radius-sm` | `8px` |
| `--radius` | `12px` |
| `--radius-lg` | `18px` |
| `--radius-pill` | `999px` |

### Sombras (light → dark se oscurecen)
| Token | Light | Dark |
|-------|-------|------|
| `--shadow-xs` | `0 1px 2px rgba(15,35,57,.04)` | `0 1px 2px rgba(0,0,0,.3)` |
| `--shadow-sm` | `0 2px 8px rgba(15,35,57,.06)` | `0 2px 8px rgba(0,0,0,.3)` |
| `--shadow` | `0 4px 16px rgba(15,35,57,.08)` | `0 4px 16px rgba(0,0,0,.35)` |
| `--shadow-lg` | `0 12px 40px rgba(15,35,57,.12)` | `0 12px 40px rgba(0,0,0,.45)` |

### Layout
| Token | Valor | Uso |
|-------|-------|-----|
| `--sidebar-w` | `264px` | Sidebar staff |
| `--font` | `Inter, ui-sans-serif, system-ui…` | Tipografía principal |
| `--font-mono` | `ui-monospace, SFMono…` | Code/json |

### Transiciones
| Token | Valor | Uso |
|-------|-------|-----|
| `--t-fast` | `0.14s ease` | Hover states, toggles |
| `--t` | `0.22s ease` | Transiciones generales |

## Componentes Principales

### Sidebar (Staff)
- Gradiente navy `#0b1c2b → #10263a → #0b1c2b`, sticky `height:100vh`, scroll interno de nav.
- Brand-mark con gradiente `primary-3 → primary-2` y sombra.
- Nav items hover `rgba(255,255,255,.07)`; active `[aria-current="page"]` con fondo `rgba(43,124,180,.15)`, color `#7fb4e0` y punto indicador `::before`.
- Footer con versión/rol y theme-toggle a diseño oscuro.

### Botones
| Clase | Estilo |
|-------|--------|
| `.btn-primary` | Gradiente `primary-2→primary`, on-primary text, sombra |
| `.btn-secondary` | Fondo `primary-soft`, texto primary |
| `.btn-light` | Bordered surface, texto text-2 |
| `.btn-danger` | Fondo danger |

### Formularios
- Inputs/native/`.form-control`/`.searchable-select-input` con `--border`, radius-sm, focus ring accent.
- `.form-grid`, `.stacked-form`, `.span-2` para layouts.
- Mensajes `.message-{info,success,warning,error}` con pares token semánticos.

### Tablas
- `.data-table` compacta; responsive `.mobile-card-table` → cards `<600px` (usa `data-label`).
- `.table-scroll` para overflow horizontal.
- `.stats-table` con totals sticky.

### Badges/States
- Pills con `*-bg` + `color` token (adaptan a dark).
- Variantes: `state-*`, `state-customer-*`, `state-movement-*`, `status-*`, `crm-status-*`, `audit-severity-*`/`audit-result-*`, `alert-status-*`.
- Acents decorativos tolerados: `#5b21b6` (reserved/transfer), `#176b73` (test_drive).

### Cards
- `border-radius: var(--radius-lg)`, `box-shadow: var(--shadow-sm)`, hover elevación.
- `.metric-card`, `.panel-card`, `.vehicle-card`, `.compact-row`, `.dashboard-module-card`.

### Modales / Galería
- Backdrop blur `rgba(8,18,28,.55)`, close circular, tabs pill, `gallery-layout` (main + thumbs), `model-viewer-box`.

## Páginas Clave

### Home público (editorial automotive)
- **Hero two-column 50/50**: overlay CSS (`::before` gradiente navy) sobre columna visual; texto + CTA + `.public-stats` en columna izquierda; `.public-hero-card` con imagen/placeholder + `.showroom-info` a la derecha. CTA accent dorado.
- `.process-grid` (3 pasos), `.vehicle-grid`, `.branch-public-grid`, footer navy.

### Login (split layout)
- `.split-login` 50/50: `.login-intro` (gradiente navy, brand, features) + `.login-form-panel` (form + theme toggle).
- `<900px`: single-column; `.login-intro` oculto (sin overflow).

### Staff
- `.app-shell` (sidebar-w + main), `.topbar` (eyebrow + h1 + actions), metric-grids, role-dashboards, `crm-pipeline`, enterprise/reports/help/qa layouts.

## Responsive Breakpoints
| Viewport | Comportamiento |
|----------|---------------|
| `>1200px` | Grids completos |
| `1050px` | help/reports 2-col |
| `1000px` | vehicle/dashboard 2-col, crm pipeline auto-fill |
| `900px` | **app-shell → 1col** (sidebar a topo), hero 1col (card oculta), split-login 1col, footer vertical |
| `760px` | Todo 1col, tabs en grid, meta 1col |
| `600px` | `mobile-card-table` → cards; touch targets 42px; inputs 16px |
| `480px` | Tipografía compacta, modales full-width |

### Touch
- `min-height: 42px` en buttons/inputs; `font-size:16px` en inputs (evita zoom iOS).

## Accesibilidad
- **Skip link**: `.skip-link` (Saltar al contenido principal) enfoque visible.
- **Focus visible**: `outline: 3px solid var(--accent)` en interativos + rings en btn/toggle/nav.
- **Reduced motion**: `prefers-reduced-motion: reduce` desactiva anim/transiciones.
- **Forced colors**: borders visibles en badges/states.
- **Screen readers**: `.sr-only`.
- **Touch targets**: nav min 40px.

## Performance
- Tokens y reglas compartidas reducen peso global.
- `design-system.css` se carga secuencial tras `vinova.css` (sin build step).
- Scrollbars finos, `scrollbar-color` token.
- Sin dependencias frontend nuevas (HTMX + model-viewer CDN + vinova.js).

## Print
Oculta: sidebar, topbar, headers/nav pública, footer, theme toggle, pagination, skip-link, backdrop modal. Mantiene contenido; botones con color `-webkit-print-color-adjust: exact`.

## Notas de Mantenimiento
- **NO eliminar `vinova.css`**: capa base funcional; sus colores de estado ya usan tokens.
- **Agregar reglas nuevas** preferentemente en `design-system.css` o sobre el archivo que corresponda según capa.
- Verificación rápida tras tocar CSS: balance de llaves + `django check` + E2E `public auth vehicles`.

## Paleta Corporativa Automotriz
- **NO**: neon, cyberpunk, gamer, RGB, glow, fluorescentes, glassmorphism, gradients chillones, colored shadows, animaciones exageradas, emoji como iconos.
- **SÍ**: Azul corporativo profundo como ACENTO (aplicado a: CTAs, links activos, chip eyebrow, números de estadísticas), superficies claras/neutras, fotografía automotriz protagonista, bordes limpios, sombras sutiles, tipografía profesional. Paleta 100% basada en tokens (`--primary`, `--primary-2`, `--primary-3`, `--primary-soft`) y reemplazable.

## Composición Editorial (v4)
- **Portada**: grid `46fr/54fr` (texto 40-45%, fotografía 55-60%) + franja de estadísticas a pie ancho completo; fondo neutro claro; el único azul es acento. La foto va en `.hero-frame` (object-fit/cover) y cambia sin editar CSS; el degradado vive en CSS, no en la imagen.
- **Login**: split `1.06/0.94` (~50-55% visual cover / 45-50% formulario); formulario constreñido a `min(440px,100%)`, centrado vertical, sin overflow; movil una columna con cover compacto y el form íntegro.
- **Catálogo / Solicitudes**: `.catalog-hero` claro con borde y radiante suave (eliminado el banner navy `#102033→#1e5b8f`).
- **Theme toggle**: funciona y persiste (`vinova-theme`); el icono ya no está bloqueado por posición `display:none`.

## Cómo Ejecutar
```bash
# Sin Docker (desarrollo local)
python manage.py runserver
# El CSS se carga automáticamente, no hay build step

# Con Docker
docker compose up -d
# Acceder a http://localhost:8000

# Theme toggle: botón "Oscuro/Claro" en sidebar, topbar, nav pública, login
```
