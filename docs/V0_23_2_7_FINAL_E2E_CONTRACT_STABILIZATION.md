# Vinova Pro v0.23.2.7 — Estabilización final de contratos E2E y accesibilidad

Esta versión corrige los tres hallazgos restantes del perfil `full` ejecutado sobre v0.23.2.6.

## Cambios

- El recorrido de inventario usa el formulario real de movimiento disponible en el detalle del artículo y conserva la ruta de escritura como `POST` exclusivamente.
- La comprobación del documento privado selecciona de forma inequívoca el encabezado principal de nivel 1.
- Los cuatro filtros de la lista interna de clientes reciben nombres accesibles mediante `aria-label`.
- Se mantienen PostgreSQL y Redis QA aislados, Playwright en `/ms-playwright`, código de solo lectura y temporales fuera de `/app`.

No se agregan módulos, migraciones ni cambios de datos empresariales.
