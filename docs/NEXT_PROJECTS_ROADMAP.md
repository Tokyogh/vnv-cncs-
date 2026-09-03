# Roadmap inmediato posterior a Vinova Pro v1.0.1

## Gate 1 — Cierre formal de Vinova Pro ✅ CERRADO

Staging desplegado y validado. Dos ciclos de escritura/cleanup ejecutados (38/38 passed × 2). TLS regenerado. Cuentas temporales desactivadas. Evidencia en `private/qa_reports/`.

## Gate 2 — Auditoría de Vinova Lite ✅ CERRADO (RETIRADO)

Auditoría completa de Vinova Lite (Flask/SQLite, 85 archivos, ~2100 líneas core). Resultado: **todo RETIRADO** — Pro ya tiene estructura Django superior. Hallazgos clave:
- Auth/CSRF sólidos, SQL injection seguro, file storage protegido
- CRITICAL: `.db` files con datos de usuario en git history
- Monolito (core.py=2120L, admin.py=2170L), 2 roles hardcoded, sin ORM, 1 archivo de tests
- Nada que migrar a Pro. Carpeta eliminada del workspace.

## Gate 3 — Descubrimiento de Postventa ✅ CERRADO (ya implementado en v1.4.0)

El dominio de postventa ya está implementado y validado. No requiere descubrimiento: `apps/post_sales` tiene `ServiceOrder`/`ServiceOrderLine`/`ServiceOrderHistory`, estados, costos por línea, history con snapshot, y es opcional vía `is_module_enabled("post_sales")` (OFF no afecta core). Respeta restricciones: NO mantenimiento obligatorio, NO intervalos universales, NO avisos automáticos por kilometraje, NO chat interno.

## Gate 4 — Arquitectura compartida ✅ CERRADO (ya presente)

Las capacidades comunes ya existen como apps transversales con límites claros, sin bases de datos ni módulos acoplados: `apps/common` (modules, db_locks, rate_limit, validators, http, lookups, normalization, health, logging), más `audit`, `api`, `documents`, `notifications`, `security_center`, `quality`, `analytics`, `continuity`, `imports`. Autenticación (accounts), auditoría, almacenamiento (documents), notificaciones, API endurecida y QA ya son capacidades compartidas reutilizadas por los módulos.

---

## Conclusión de traspaso

Los 4 gates del roadmap inmediato posterior a v1.0.1 quedan cerrados:
- **Gate 1** staging real + 2 ciclos escritura/cleanup (38/38 ×2)
- **Gate 2** Vinova Lite auditada → RETIRADA (nada que migrar)
- **Gate 3** postventa ya implementada en v1.4.0
- **Gate 4** arquitectura compartida ya presente

**Estado**: Vinova Pro v1.0.1 cerrado, traspaso completo. No hay gates pendientes en este roadmap. El siguiente trabajo es continuar el ROADMAP.md principal (v1.4.0 en adelante) sobre la base ya existente.
