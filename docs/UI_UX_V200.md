# VINOVA PRO — UI/UX Design System v2.0

## Resumen
Sistema de diseño corporativo/automotriz premium aplicado sobre la arquitectura existente (161 templates, 427 clases CSS). Incluye temas claro/oscuro, responsive completo, accesibilidad y performance.

## Paleta de Colores

### Light Theme
| Token | Valor | Uso |
|-------|-------|-----|
| `--primary` | `#0f2f4d` | Azul corporativo profundo, sidebar, textos principales |
| `--primary-2` | `#1b5e86` | Azul secundario, gradients |
| `--primary-3` | `#2b7cb4` | Azul claro, borders activos, focus rings |
| `--accent` | `#c8a24a` | Dorado premium, acentos CTA, badges |
| `--bg` | `#eceff3` | Fondo general |
| `--surface` | `#ffffff` | Tarjetas, paneles, modales |
| `--surface-2` | `#f4f7fa` | Fondos secundarios, thead tablas |
| `--surface-3` | `#e9eef4` | Fondos terciarios, hover states |
| `--text` | `#16283a` | Texto principal |
| `--text-2` | `#3d5167` | Texto secundario |
| `--muted` | `#6b7d90` | Texto deshabilitado, metadatos |
| `--border` | `#dbe3ec` | Bordes generales |
| `--border-strong` | `#c3d0dd` | Bordes activos, hover |
| `--success` | `#1f7a4d` | Estados exitosos |
| `--warning` | `#9a6a12` | Estados de advertencia |
| `--danger` | `#b4231c` | Estados de error |
| `--info` | `#1f6aa5` | Estados informativos |

### Dark Theme (`data-theme="dark"`)
El tema oscuro invierte la jerarquía de superficies:
| Token | Valor | Uso |
|-------|-------|-----|
| `--bg` | `#0d1721` | Fondo general |
| `--surface` | `#16222f` | Tarjetas, paneles |
| `--surface-2` | `#1c2a39` | Fondos secundarios |
| `--surface-3` | `#223448` | Fondos terciarios |
| `--primary` | `#7fb4e0` | Azul claro para dark |
| `--accent` | `#d3b576` | Dorado más cálido en dark |

## Arquitectura de Archivos

```
static/css/
  vinova.css          # Legacy (v0.5-v2.0): ~63KB, 427 clases
  design-system.css   # Nuevo Design System: ~70KB, tokens + overrides
static/js/
  vinova.js           # Theme toggle + searchable selects + modals + imports
templates/
  base/base.html      # Staff shell (con theme toggle)
  base/public.html    # Public shell (con theme toggle)
  accounts/login.html # Login standalone (con theme toggle)
  components/sidebar.html # Sidebar staff (con theme toggle)
```

## Theme System

### Mecanismo
1. **No-flash script** inline en `<head>`: lee `localStorage('vinova-theme')` y aplica `data-theme` antes del primer paint
2. **Theme toggle** en sidebar, topbar, nav pública, login: cambia `data-theme` en `<html>` y persiste en `localStorage`
3. **System default**: si no hay preferencia guardada, respeta `prefers-color-scheme`
4. **Reactive**: escucha cambios del SO via `matchMedia`

### Persistencia
- Key: `vinova-theme`
- Valores: `'light'`, `'dark'`, `'system'`
- Default: `'system'`

## Design Tokens

Los tokens se definen en `:root` (light) y `[data-theme="dark"]` (dark). Todos los componentes usan estas variables en lugar de colores hardcoded.

### Radio
| Token | Valor | Uso |
|-------|-------|-----|
| `--radius` | `12px` | Componentes generales |
| `--radius-sm` | `8px` | Buttons pequeños, inputs |
| `--radius-lg` | `18px` | Cards, modals |
| `--radius-pill` | `999px` | Badges, tabs, botones |

### Sombras
| Token | Valor | Uso |
|-------|-------|-----|
| `--shadow-sm` | `0 1px 2px + 0 4px 12px` | Cards, table rows |
| `--shadow` | `0 6px 22px + 0 1px 3px` | Cards hover, modals |
| `--shadow-lg` | `0 18px 48px` | Modales principales |

### Layout
| Token | Valor | Uso |
|-------|-------|-----|
| `--sidebar-w` | `268px` | Sidebar staff |
| `--content-pad` | `clamp(18px, 2.4vw, 32px)` | Main content padding |

### Transiciones
| Token | Valor | Uso |
|-------|-------|-----|
| `--t-fast` | `0.14s ease` | Hover states, toggles |
| `--t` | `0.22s ease` | Transiciones generales |

## Componentes Principales

### Sidebar (Staff)
- Gradiente `#0b1c2b` → `#10263a`
- Brand mark con gradiente azul y sombra
- Nav items con hover `rgba(255,255,255,0.08)`
- Active state: fondo `var(--primary-soft)`, indicador de punto

### Botones
| Clase | Estilo |
|-------|--------|
| `.btn-primary` | Gradiente azul, sombra, on-primary text |
| `.btn-secondary` | Fondo azul suave |
| `.btn-light` | Bordered, fondo surface |
| `.btn-danger` | Rojo danger |

### Tablas
- Headers uppercase, letter-spacing, muted text
- Hover rows con surface-2
- Responsive: `.mobile-card-table` convierte a cards en `<600px`

### Badges/States
- Pills redondeados con dot indicador (`::before`)
- Colores: success/warning/danger/info via tokens
- Compatible con 50+ variantes existentes

### Cards
- `border-radius: var(--radius-lg)`
- `box-shadow: var(--shadow-sm)`
- Metric cards: border-top accent de 3px

### Modales
- Backdrop con blur
- Close button circular
- Tabs pill-shaped
- Gallery con thumbnails

## Responsive Breakpoints

| Viewport | Comportamiento |
|----------|---------------|
| `>1100px` | Grid completa (3-4 cols) |
| `900-1100px` | 2 cols grids, sidebar collapse |
| `760-900px` | 1 col, topbar vertical, nav wrap |
| `480-760px` | Todo 1 col, tipografía reducida |
| `<480px` | Compacto, modals full-width |

### Touch
- `min-height: 44px` en buttons/inputs (iOS)
- `font-size: 16px` en inputs (prevenir zoom iOS)

## Accesibilidad

- **Skip link**: `Saltar al contenido principal`
- **Focus visible**: outline dorado `var(--accent)` 3px
- **Reduced motion**: `prefers-reduced-motion: reduce` desactiva animaciones
- **High contrast**: `forced-colors: active` borders visibles
- **Screen readers**: `.sr-only` class disponible
- **Touch targets**: min 42px en nav links

## Performance

- `will-change` en animaciones criticas
- `font-display: swap` para tipografía
- No external font requests (usa Inter local + system-ui)
- CSS loading: vinova.css → design-system.css (sequential, no render-blocking)

## Print

Oculta: sidebar, topbar, nav, footer, pagination, theme toggle.
Mantiene: contenido principal, tarjetas con bordes, botones con color.

## Paleta Corporativa Automotriz
- **NO**: neon, cyberpunk, gamer, RGB, glow, fluorescentes, glassmorphism, gradients chillones, colored shadows, exageradas animaciones, emoji como iconos
- **SÍ**: Azul corporativo profundo, dorado premium, superficies neutras, bordes limpios, sombras sutiles, transiciones suaves

## Assets Pendientes
- Logo oficial Vinova Pro (reemplazar "V" placeholder)
- Favicon
- Hero images oficiales para catálogo
- Photos de sucursales

## Cómo Ejecutar
```bash
# Sin Docker (desarrollo local)
python manage.py runserver
# El CSS se carga automáticamente, no hay build step

# Con Docker
docker compose up -d
# Acceder a http://localhost:8000

# Theme toggle: botón "Oscuro/Claro" en sidebar, topbar, nav pública
```
