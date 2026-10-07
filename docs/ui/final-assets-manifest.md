# VINOVA final asset handoff

Estado N09: **PENDING — dependencia externa**. Ninguna de las nueve fotografías definitivas ha sido suministrada.
El registry está preparado bajo `static/img/vinova/`: sólo devuelve una URL cuando el archivo allow-listed existe,
por lo que la ausencia conserva el fallback diseñado y no genera solicitudes rotas.

| # | Slot | Archivo canónico | Fuente mínima | Comportamiento |
| --- | --- | --- | --- | --- |
| 01 | Dashboard welcome | `01_dashboard-welcome.webp` | 1920×480, 4:1 | Cover horizontal; texto y overlay permanecen en CSS |
| 02 | Home hero | `02_hero-home.webp` | 1920×1200, 8:5 | Cover, focal 68% 60%; eager y `fetchpriority="high"` |
| 03 | Catálogo azul | `03_vehicle-catalog-blue.webp` | 1600×1200, 4:3 | Asset editorial; no sustituye media real automáticamente |
| 04 | Catálogo plata | `04_vehicle-catalog-silver.webp` | 1600×1200, 4:3 | Asset editorial; no sustituye media real automáticamente |
| 05 | Catálogo oscuro | `05_vehicle-catalog-dark.webp` | 1600×1200, 4:3 | Asset editorial; no sustituye media real automáticamente |
| 06 | Taller/servicios | `06_workshop-services.webp` | 1920×840, 16:7 | Cover, focal 72% centro; overlay navy en CSS |
| 07 | Showroom/about | `07_showroom-about.webp` | 1600×1200, 4:3 | Cover, focal 62% centro |
| 08 | Contacto/ubicación | `08_contact-location.webp` | 1200×1600, 3:4 | Cover, focal 66% centro; full-width móvil |
| 09 | Auth cover | `09_auth-cover.webp` | 1440×1800, 4:5 | Cover, focal 72% centro; contraste en CSS |

El logo opcional usa `static/img/vinova/vinova-symbol.svg`. Las fotografías deben ser WebP y no deben contener
copy, botones, precios, navegación, degradados indispensables ni UI falsa. Las tres imágenes de catálogo no se
asignan a vehículos reales: cada vehículo continúa usando su media library para evitar representar un registro con
una fotografía incorrecta.

Tras la entrega, validar dimensiones, peso, decodificación, crops, contraste, responsive y Light/Dark. Los assets
no hero deben usar lazy loading; los LCP de Home/Auth/Dashboard se cargan eager/high según el slot existente.
