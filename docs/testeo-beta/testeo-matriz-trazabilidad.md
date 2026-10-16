# Testeo beta — matriz de trazabilidad

La matriz enlaza capacidades reales, permisos, casos manuales y evidencia automatizada. Los rangos remiten a las guías modulares; la guía de rol decide qué casos corresponden a cada evaluador.

| Requisito | Permisos / condición | Casos manuales | Evidencia automatizada principal |
|---|---|---|---|
| autenticación y sesión | cuenta activa | `AS-001..AS-006` | cuentas, security center, D5 auth/CSRF |
| vigencia RBAC y URL directa | 63 códigos; rol activo/vigente | `AS-007..AS-010`, casos `ROL-*` | `test_integral_rbac_matrix.py`, D5/D7, E2E roles |
| empresa y configuración | `companies.manage`, `enterprise.manage`, `approvals.manage` | `ESP-001..ESP-003` | enterprise/companies tests |
| sucursales e instituciones | `branches.manage`; publicación activa | `ESP-004..ESP-010` | branches tests y flujo B3 |
| catálogo/garaje/códigos | `vehicles.*`, `portal.access`, ownership | `VEH-001..VEH-009` | vehicles, portal garage, E2E |
| clientes y cuenta | `customers.*`, `portal.access` | `CP-001..CP-010` | customer scope y client access |
| inventario y stock | `inventory.*`; sucursal | `INV-001..INV-009` | inventory services/scope/concurrency |
| CRM, leads y venta | `leads.*`, `sales.*` | `CV-001..CV-012` | leads/sales lifecycle y D7 |
| comprobantes y pagos | `invoices.*`; venta/sucursal | `FD-001..FD-007` | invoices y portal invoice tests |
| documentos privados | `documents.*`; ownership | `FD-008..FD-012` | document scope/download/security |
| postventa opcional | `post_sales.*`; módulo ON/OFF | `PN-001..PN-005` | post_sales y module-flag tests |
| mensajes y campañas | `notifications.*`, `campaigns.*`, consentimiento | `PN-006..PN-013` | notification/campaign tests |
| reportes, BI y analítica | `reports.view`, `data.export`, `analytics.*` | `RAI-001..RAI-007` | reports/analytics/export authorization |
| importaciones | `imports.manage`; confirmar explícitamente | `RAI-008..RAI-013` | imports parsing/application/scope |
| privacidad | `privacy.*`; verificación/alcance | `PA-001..PA-007` | privacy services y D5 |
| auditoría | `audit.*`; hash y redacción | `PA-008..PA-013` | audit integrity/resilience/export |
| API y webhooks | `integrations.*`; scopes, HMAC, SSRF | `IC-001..IC-009` | API integrations/BI/security |
| continuidad | `continuity.*`; gate no productivo | `IC-010..IC-015` | continuity archive/transfer/release |
| módulos ON/OFF | permiso + feature flag | `QAC-001..QAC-003` | optional module/E2E role tests |
| QA, ayuda y responsive | `quality.*`, `help.*`; viewports | `QAC-004..QAC-010` | quality runner, help, Playwright/a11y |

## Cobertura negativa común

Cada guía de rol incluye al menos una URL no autorizada y, cuando corresponde, un recurso de otra sucursal. `cliente` añade acceso horizontal entre dos expedientes. Las mutaciones deben confirmar CSRF, persistencia y evento de auditoría cuando el flujo lo define.
