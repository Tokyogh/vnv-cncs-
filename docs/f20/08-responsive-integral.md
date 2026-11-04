# F20 — Verificación responsive integral

Fecha de corte: 2026-11-04.

## Resultado

Se incorporó el escenario reproducible `f20` al runner E2E aislado. Recorre 16
rutas reales y ocho anchos, sin sustituir permisos ni crear páginas de muestra.

| Superficie | Rutas representativas |
|---|---|
| pública | portada, catálogo, ficha vehicular, contacto, login y citas |
| portal cliente | inicio, vehículos, citas y notificaciones |
| Staff/administración | dashboard, vehículos, inventario, citas, onboarding y política de seguridad |

Anchos verificados: `320`, `360`, `375`, `390`, `430`, `768`, `1024` y
`1440` px. Son 128 combinaciones de ruta/ancho. El recorrido genera 72 capturas
de las superficies principales bajo
`private/qa_reports/<ejecución>/chromium/responsive-f20/`.

## Comprobaciones automáticas

En cada combinación se verificó:

- respuesta HTTP 200;
- ausencia de overflow horizontal del documento;
- etiquetas asociadas a `input`, `select` y `textarea`;
- área táctil efectiva mínima de 24×24 px para botones y controles; en
  checkbox/radio se mide la etiqueta clicable asociada;
- foco de teclado alcanzable;
- ausencia final de errores de consola y `pageerror`.

## Defecto reproducido y corrección

La primera matriz completa reprodujo overflow horizontal en
`/mi-cuenta/notificaciones/` a 320 px. La causa fue la suma de tamaños
intrínsecos de la cabecera, acciones y metadatos dentro del panel móvil. La
corrección apila esos elementos, permite contracción con `min-width: 0`, hace
que las acciones ocupen el ancho disponible y permite corte de palabras largas.

El primer intento también reportó un checkbox visual de 13 px. No era un target
pequeño: su `label` clicable medía 42 px. El arnés se corrigió para medir el
target efectivo conforme a la interacción del navegador, sin desactivar el
control.

## Ejecución final

```text
scripts\qa-e2e.cmd f20
1 passed in 140.09s
72 capturas PNG
```

Entorno: Chromium headless, PostgreSQL y Redis temporales en red Docker interna,
datos sintéticos y código del workspace montado en solo lectura. Resumen:
`private/qa_reports/e2e-targeted-20261104-015252-273/summary.json`.

Las muestras extremas de portada, ficha vehicular, portal cliente, dashboard y
onboarding fueron inspeccionadas visualmente. No se observaron cortes,
superposiciones ni acciones inaccesibles después de la corrección.

## Límites

- La imagen móvil mencionada por el propietario no estuvo disponible como
  recurso visual accesible. La comparación pixel a pixel queda pendiente.
- No se capturó un baseline inmediatamente antes de cambiar F20. Existen
  evidencias históricas F16/F19, pero no se presentan como un “antes” idéntico
  porque corresponden a datos y fases distintas.
- La aprobación estética humana sigue pendiente; la ejecución demuestra
  comportamiento y geometría, no aceptación de diseño por el propietario.
