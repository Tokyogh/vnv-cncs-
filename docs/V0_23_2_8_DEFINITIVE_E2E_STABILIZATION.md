# Vinova Pro v0.23.2.8 — Estabilización E2E definitiva

## Objetivo

Cerrar los dos fallos restantes observados en v0.23.2.7 y evitar nuevas iteraciones completas para depurar errores aislados.

## Cambios funcionales

1. El E2E de inventario consulta `InventoryItem.stock_records`, que es el `related_name` real de `BranchStock`.
2. `CustomerSearchForm`, `SaleSearchForm` e `InventoryItemSearchForm` aplican una configuración común de accesibilidad.
3. Los controles compactos reciben `aria-label` basado en su etiqueta Django.
4. El diagnóstico responsive devuelve etiqueta, nombre, ID y tipo de cada control sin nombre accesible.
5. Los selectores de dashboard consultan `Customer.assigned_branch`, no el campo inexistente `Customer.branch`.

## Cambios operativos

- `scripts/run_e2e.py --tests test_05,test_10` ejecuta escenarios concretos.
- `--fail-fast` añade `--maxfail=1` a Pytest.
- La selección está limitada a `test_01`–`test_10`; no acepta expresiones Pytest arbitrarias.
- Se añaden `vinova-e2e.cmd`, `vinova-e2e.ps1` y `vinova-e2e.sh`.
- La evidencia dirigida se conserva bajo `private/qa_reports`.

## Alcance

No se modifican modelos, migraciones, permisos, rutas productivas ni datos empresariales.
