# Beta F20 — Consolidación y responsive

Esta guía es para revisión humana; no registra resultados automáticamente ni
constituye certificación.

RBAC significa control de acceso basado en roles; la interfaz debe reflejarlo,
pero la autorización efectiva se valida siempre en backend.

## Preparación

Use únicamente cuentas y datos de prueba. Repita cada caso en 320, 360, 375,
390, 430, 768, 1024 y 1440 px, o en dispositivos equivalentes. No introduzca
datos personales reales.

| ID | Área | Pasos | Resultado esperado | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|
| F20-B01 | Web pública | Abra portada, catálogo, una ficha, contacto y citas; abra/cierre el menú y use Tab/Escape. | No hay desplazamiento horizontal, solapamientos ni acciones fuera de pantalla; el menú devuelve el foco. | pendiente | | |
| F20-B02 | Autenticación | Abra login, provoque un error vacío y vuelva a intentarlo con una cuenta QA. | Campos y errores son legibles; no se pierde el destino autorizado ni se revela información sensible. | pendiente | | |
| F20-B03 | Portal cliente | Recorra inicio, vehículos, citas y notificaciones; abra/cierre el drawer. | Solo aparecen datos propios; tarjetas, filtros y acciones se apilan sin ampliar el lienzo. | pendiente | | |
| F20-B04 | Notificaciones 320 px | Abra la bandeja, aplique filtros, marque leídas y archive un aviso QA. | Cabecera, botones, fecha, estado y contenido permanecen dentro del ancho. | pendiente | | |
| F20-B05 | Staff | Recorra dashboard, vehículos, inventario y citas con un nombre largo. | Barra, nombre, búsqueda, tarjetas y acciones permanecen disponibles y sujetas a RBAC. | pendiente | | |
| F20-B06 | Onboarding | Seleccione una sucursal y revise cada paso calculado. | El porcentaje coincide con datos existentes; SRI se identifica como opcional y no altera el porcentaje. | pendiente | | |
| F20-B07 | Teclado y foco | Recorra controles con Tab/Shift+Tab; abra menús y cierre con Escape. | El foco es visible, predecible y no queda atrapado fuera de modales/drawers. | pendiente | | |
| F20-B08 | Tema y contraste | Alterne claro/oscuro en público, portal y Staff. | Texto, iconos, bordes, estados y foco siguen siendo distinguibles. | pendiente | | |

Registre capturas únicamente con datos sintéticos y anote el navegador, sistema,
ancho exacto y cualquier diferencia visual observada.
