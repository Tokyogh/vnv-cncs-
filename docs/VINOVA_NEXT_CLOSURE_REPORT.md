# VINOVA NEXT — Informe de cierre técnico

Estado: **TECHNICAL UI PASS / N09 Y N16 COMPLETADAS**

Fecha: 2026-10-07

Rama: `feature/v0-2-auth-roles`

HEAD base de las correcciones post-N16: `fcedcff1e61df09486a73996280fe6606575184d`

Este informe cierra técnicamente VINOVA NEXT N00–N16. No equivale a aprobación visual humana ni autorización de
push: `VISUAL_APPROVED: NO`, `FINAL_HUMAN_REVIEW: PENDING` y `PUSH_AUTHORIZED: NO` se mantienen.

## Resultado técnico

- N00–N16 están completos y la roadmap consumible no conserva fases pendientes.
- Dashboard, Staff shell, controles, filtros, favoritos/recientes, Ctrl+K, Assist y búsqueda universal mantienen
  autorización backend y scope de sucursal/ownership.
- Lifecycle, backup/transfer, manifest firmado, preflight y Update Center conservan la separación entre Django y el
  componente privilegiado de despliegue.
- Las nueve fotografías definitivas de N09 están optimizadas, registradas e integradas sin alterar lógica de negocio.
- No se detectaron regresiones CRITICAL, HIGH o MEDIUM introducidas por VINOVA NEXT.

## Integración final de assets N09

- Nueve canónicos WebP reales en `static/img/vinova/`, con 18 variantes responsive de 640/960 px.
- Canónicos entre 103 y 253 KB; originales PNG entre 1.8 y 2.3 MB preservados en `tilin/`.
- `srcset`, `sizes`, dimensiones intrínsecas, prioridad LCP y lazy loading aplicados según el slot.
- Home, catálogo editorial, servicios, Nosotros, contacto, login y Dashboard usan sus fotografías definitivas.
- El catálogo conserva la media real de cada unidad; los tres assets generados sólo forman una composición editorial.
- La fotografía de contacto corresponde visualmente a asesoría en showroom y conserva el nombre canónico compatible
  `08_contact-location.webp`.

El mapeo fuente → destino y la política de crops están documentados en `docs/ui/final-assets-manifest.md`.

## Regresión final

La regresión integral N15 permanece válida: 9/9 gates, 2181 pytest y Chromium 29/29 PASS sobre PostgreSQL/Redis
aislados, sin warnings ni regresiones críticas/altas/medias.

Validación posterior a la integración N09:

| Gate | Resultado |
| --- | --- |
| Django system check | PASS · 0 issues |
| Registry, decodificación WebP y variantes | PASS |
| Tests dirigidos de assets + catálogo | 5/5 PASS |
| Chromium Public/Auth + accesibilidad | 17/17 PASS |
| Viewports | 1440×900 · 1366×768 · 1024×768 · 768×1024 · 390×844 |
| Temas | Light/Dark PASS |
| Imágenes / consola / controles / overflow | Sin 404, errores, controles sin nombre ni overflow horizontal |

Evidencia privada de N09: `private/qa_reports/vinova-next/n09/final/` para la regresión combinada y Dashboard, y
`private/qa_reports/vinova-next/n09/public-final/` para la matriz Public/Auth final con lazy assets decodificados.
Incluye cinco rutas, cinco viewports y ambos temas. Los reportes privados no se versionan.

## Estado de cierre N16

- Arquitectura, lifecycle y documentación coinciden con la implementación verificada.
- Git fue revisado; `tilin/` permanece sin modificar y fuera del staging final.
- No hay assets externos pendientes ni findings nuevos de seguridad abiertos.
- La única acción pendiente es la revisión visual humana opcional y una futura instrucción expresa de push.

Los findings históricos LOW/INFO de D10 continúan documentados en `docs/VINOVA_PRO_FINAL_REPORT.md`.

## Correcciones visuales post-N16

Estado: **IMPLEMENTED / VERIFIED**. Estas correcciones no reabren N09/N16 ni alteran permisos o lógica de negocio.

| Corrección | Causa verificada | Resolución |
| --- | --- | --- |
| Navegación pública activa | Servicios y Nosotros eran fragmentos de Home; el servidor no podía distinguirlos al recargar. La selección restante dependía de subcadenas de URL. | Rutas públicas reales `/servicios/` y `/nosotros/` reutilizan el Home, conservan sus anclas y determinan `aria-current="page"` mediante `resolver_match`. Vehículos y Contacto usan su namespace, incluidas rutas secundarias. Home no marca ninguna sección. |
| Empalme del hero en Dark | El overlay usaba `#0b1f3a`, distinto de la superficie dark semántica. | El degradado desktop/tablet parte de `var(--surface)` y se disuelve con `color-mix`, sin banda ni corte visible. |
| Acciones rápidas numeradas | El template renderizaba el índice del bucle como icono. | Nueve SVG inline semánticos, monocromáticos y coherentes con el sistema visual sustituyen los números sin dependencias externas. |
| Marcas como navegación | La marca pública ya enlazaba a Home, pero faltaba foco visual reforzado; la marca Staff desktop no era enlace. | La marca pública conserva Home con hover/focus; la marca interna enlaza al router autorizado `/dashboard/` y funciona con teclado. |

### Verificación post-N16

- Django check: PASS, 0 issues.
- Registry/formatos/rutas dirigidas: 17/17 pytest PASS; Ruff PASS.
- Chromium dirigido: 22/22 PASS después de corregir una aserción de prueba para navegación oculta en móvil.
- Matriz Public/Auth: Home, catálogo, detalle, Servicios, Nosotros, Contacto y Login; 1440×900, 1366×768,
  1024×768, 768×1024 y 390×844; Light/Dark; 70 capturas.
- Matriz Dashboard: los mismos cinco viewports y ambos temas; 10 capturas.
- Sin overflow horizontal, imágenes rotas, errores de consola ni controles sin nombre; enlaces de marca y estado activo
  verificados también mediante teclado.
- Evidencia privada: `private/qa_reports/vinova-next/post-n16-public-rerun/` (matriz Public/Auth final) y
  `private/qa_reports/vinova-next/post-n16-visual-corrections/` (Dashboard y regresión Staff/accesibilidad).

### Revalidación física de N09

Los nueve canónicos y sus 18 variantes se abrieron físicamente con Pillow: 27/27 reportan formato `WEBP`, modo RGB
y dimensiones proporcionales. `findstatic` resolvió cada canónico desde `static/img/vinova/`. No existen referencias
de ejecución a `tilin/`, rutas absolutas Windows ni duplicados funcionales; los originales permanecen intactos y fuera
del staging.

Se mantienen `TECHNICAL_UI_STATUS: PASS`, `VISUAL_APPROVED: NO`, `FINAL_HUMAN_REVIEW: PENDING` y
`PUSH_AUTHORIZED: NO`.

## Marca Staff y respaldo local `tilin/`

Estado: **IMPLEMENTED / VERIFIED**.

- La regla genérica `.sidebar .brand-block span` anulaba el `display: grid` del icono por mayor especificidad y
  desalineaba el icono respecto del copy. Los selectores ahora se limitan a `.sidebar-brand-copy`; el enlace usa una
  fila flex estable, el icono conserva 40×40 y el texto evita saltos de línea.
- El conjunto icono + nombre enlaza mediante `{% url 'dashboard:home' %}` al index público `/`. Un usuario Staff
  autenticado puede abrirlo sin redirección al panel ni pérdida de sesión, y conserva “Panel interno” para regresar al
  router autorizado del dashboard.
- Los 27 WebP de `static/img/vinova/` están versionados: nueve canónicos y 18 variantes responsive. No hay uso directo
  de `tilin/` ni dependencia funcional de sus PNG; `collectstatic` resuelve los assets canónicos.
- `tilin/` permanece intacto como respaldo local temporal y está oculto únicamente mediante `.git/info/exclude`, que
  no se versiona. Es prescindible sólo después de que el propietario autorice expresamente su eliminación.
- Evidencia privada Light/Dark desktop/móvil: `private/qa_reports/vinova-next/staff-brand-home-link/`.

## Corrección definitiva del hero Dark

Estado: **IMPLEMENTED / TECHNICALLY VERIFIED / HUMAN REVIEW PENDING**.

- El commit `6f7a68c` eliminó la antigua limitación de columna, pero no neutralizó el token global
  `--asset-ratio: 4 / 3`: `.hero-image.asset-slot` seguía midiendo 1440×1080 dentro de un media de 1440×560. La
  fotografía y su pseudo-overlay se recortaban con geometrías distintas a la fila visible, y la caída más fuerte del
  gradiente entre 40–54% conservaba la percepción de una costura.
- Solución final: el slot del hero usa `aspect-ratio: auto` con especificidad local; fotografía, media y nueva capa DOM
  `.hero-photo-overlay` comparten exactamente la misma geometría. El gradiente horizontal cubre todo el contenedor y
  reduce su opacidad progresivamente en ocho puntos entre 0–96%, sin saltos alrededor del 40–55%.
- `sizes="100vw"` hace que escritorio use una fuente adecuada al ancho real, evitando ampliar la variante de 960 px.
- A 900 px o menos se conserva la recomposición apilada y el overlay vertical para mantener encuadre y legibilidad.
- La fotografía original, navbar, logotipo, botones, dashboard, permisos y lógica de negocio no cambiaron.
- Playwright Public: 9/9 PASS; Home Light/Dark validado en 1440×900, 1366×768, 1024×768, 768×1024 y 390×844,
  sin deformación, overflow, imágenes rotas ni errores de consola.
- Evidencia anterior al ajuste final: `private/qa_reports/vinova-next/hero-dark-continuous-final/`.
- Evidencia final: `private/qa_reports/vinova-next/hero-dark-seam-final/`.
- Recorte comparativo 40–55%: `private/qa_reports/vinova-next/hero-dark-seam-comparison/`.

Se mantienen `VISUAL_APPROVED: NO`, `FINAL_HUMAN_REVIEW: PENDING` y `PUSH_AUTHORIZED: NO`.
