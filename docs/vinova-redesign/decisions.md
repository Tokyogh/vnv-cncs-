# Decisions — arquitectura y negocio

> Registro de decisiones de VINOVA PRO FUNCTIONAL REDESIGN. R00–R01 base.

## R00

1. **Repositorio único**: continuar en `feature/v0-2-auth-roles`; no crear proyecto nuevo.
2. **`web_carros/` solo lectura**: excluido de git vía `.git/info/exclude`; nunca commitear ni migrar su BD.
3. **AGENTS.md único y depurado**: se fusionaron y deduplicaron encabezados; reglas permanentes intactas; checkpoint conservado (sección 4).
4. **Checkpoint conservador**: `PUSH_AUTHORIZED: NO`, `VISUAL_APPROVED: NO`, `FINAL_HUMAN_REVIEW: PENDING` durante toda la hoja de ruta.
5. **Baseline con pruebas preexistentes**: 5 fallos conocidos documentados (2 en `test_d5_privilege_escalation.py` de páginas públicas, 3 en `test_conversion_concurrency_v110.py`); no se atribuyen a esta iniciativa.
6. **Single-tenant sin excepción**: ninguna fase puede introducir multi-tenancy.

## R01

7. **Auditoría por bloques con subagentes**: los 8 ámbitos de R01 se auditaron en paralelo sobre `web_carros/` y se volcaron en `reference-inventory.md` con referencias `archivo:línea`.
8. **Referencia funcional es Flask, no Django**: se adopta la lógica de negocio, no la arquitectura (sin SQLAlchemy/raw SQL en el código nuevo; usar ORM y migraciones Django).
9. **Identidad del vehículo**: conservar `vin`+`internal_code` de VINOVA PRO; la referencia no tiene VIN (usa `codigo_catalogo`+placa) → no degradar el modelo actual.
10. **Cédula/RUC**: no usar identificación como clave primaria; módulo 10/11 se porta como validador (R03), manteniendo separación cuenta↔expediente.
11. **Storage**: único candidato externo verificado = Cloudinary (solo avatares en referencia); se implementará adaptador con fallback local (R04/R12). No se evalúan proveedores nuevos sin evidencia.
12. **Mapas**: se conserva MapTiler/MapLibre (proveedor real de la referencia), con fallback sin clave. Coordenadas reales de sucursales, nunca inventadas.
13. **PDF**: WeasyPrint es la referencia funcional; librería final por decidir en R10 (WeasyPrint vs ReportLab) según despliegue; storage privado ya existente en VINOVA PRO.
14. **Módulos**: la referencia es monolítica; se diseña matriz ON/OFF configurable (R14) sin romper módulos actuales.
15. **No copiar debilidades**: lista `S1–S22` de `reference-inventory.md` §13; cada nueva implementación debe superar la referencia, no reproducirla.
