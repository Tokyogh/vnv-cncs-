# F20 — Inteligencia de inventario y rentabilidad

## Indicadores incorporados

El panel protegido por `analytics.view` añade:

- antigüedad de vehículos disponibles desde `Vehicle.created_at`;
- promedio de días desde alta hasta venta cuando existe venta trazable;
- baja rotación solo cuando el usuario define expresamente un umbral de días;
- margen unitario y margen potencial del stock actual de repuestos;
- salidas confirmadas del período y ratio salidas/stock actual;
- conteo de artículos excluidos por no tener coste registrado.

La exportación protegida por `analytics.export` añade hojas de antigüedad
vehicular y rentabilidad de stock.

## Interpretación correcta

“Días en sistema” no equivale necesariamente a permanencia física en patio. El
margen potencial se calcula como `(precio - coste) × stock actual`; no incluye
impuestos, gastos, devoluciones ni coste histórico y no representa utilidad
contable realizada.

VINOVA no registra actualmente coste de adquisición por vehículo. Por ello no
se publica margen vehicular. La ausencia se muestra expresamente en la interfaz.

## Precios externos

Existe un contrato de adaptador cerrado por defecto mediante
`VINOVA_MARKET_PRICE_PROVIDER=disabled`. No hay proveedor implementado, scraping
ni acceso a red. Cualquier futura fuente deberá aportar autorización, licencia,
moneda, fecha de observación, procedencia y manejo de errores antes de mezclarse
con los datos internos.

## Evidencia

- aislamiento de sucursal para vehículos, stock y movimientos;
- cálculo de margen potencial únicamente con coste presente;
- exclusión visible de artículos sin coste;
- clasificación de baja rotación desactivada sin umbral explícito;
- proveedor de mercado desactivado sin llamadas externas;
- 5 pruebas aprobadas, Ruff y Django check sin errores.
