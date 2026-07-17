# Roadmap inmediato posterior a Vinova Pro v1.0.1

## Gate 1 — Cierre formal de Vinova Pro

La validación local de lectura y el demo con escritura bajo v1.0.1 ya están aprobados. El siguiente gate es desplegar staging real, ejecutar allí dos ciclos de escritura/cleanup y cerrar el traspaso.

## Gate 2 — Auditoría de Vinova Lite

Auditar estructura, seguridad, permisos, migraciones, dependencias, almacenamiento privado, Docker, QA, rendimiento y deuda técnica. El objetivo es decidir qué corregir, qué retirar y qué migrar; no copiar código automáticamente a Pro.

## Gate 3 — Descubrimiento de Postventa

Definir dominio, roles, órdenes de trabajo, citas, mantenimientos, repuestos, garantías, técnicos, documentos, notificaciones, facturación y auditoría. Preparar backlog y criterios de aceptación antes de implementar.

## Gate 4 — Arquitectura compartida

Reutilizar patrones y contratos, no bases de datos ni módulos acoplados. Priorizar autenticación, auditoría, almacenamiento, notificaciones, API y QA como capacidades comunes con límites claros.
