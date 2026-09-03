# Roadmap inmediato posterior a Vinova Pro v1.0.1

## Gate 1 — Cierre formal de Vinova Pro ✅ CERRADO

Staging desplegado y validado. Dos ciclos de escritura/cleanup ejecutados (38/38 passed × 2). TLS regenerado. Cuentas temporales desactivadas. Evidencia en `private/qa_reports/`.

## Gate 2 — Auditoría de Vinova Lite ✅ CERRADO (RETIRADO)

Auditoría completa de Vinova Lite (Flask/SQLite, 85 archivos, ~2100 líneas core). Resultado: **todo RETIRADO** — Pro ya tiene estructura Django superior. Hallazgos clave:
- Auth/CSRF sólidos, SQL injection seguro, file storage protegido
- CRITICAL: `.db` files con datos de usuario en git history
- Monolito (core.py=2120L, admin.py=2170L), 2 roles hardcoded, sin ORM, 1 archivo de tests
- Nada que migrar a Pro. Carpeta eliminada del workspace.

## Gate 3 — Descubrimiento de Postventa

Definir dominio, roles, órdenes de trabajo, citas, mantenimientos, repuestos, garantías, técnicos, documentos, notificaciones, facturación y auditoría. Preparar backlog y criterios de aceptación antes de implementar.

## Gate 4 — Arquitectura compartida

Reutilizar patrones y contratos, no bases de datos ni módulos acoplados. Priorizar autenticación, auditoría, almacenamiento, notificaciones, API y QA como capacidades comunes con límites claros.
