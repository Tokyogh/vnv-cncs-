# R7 — Checkpoint activo / Active checkpoint

> **Propósito.** Punto único de reanudación de R7 para desarrollo, QA,
> Seguridad y responsables del producto. Registra solo evidencia ejecutada,
> preserva el cierre histórico de R6 y no autoriza staging ni producción.

Actualizado: 2026-11-25. Rama: `integration/lite-pro`.

## Estado de bloques / Block status

| Bloque | Estado | Resultado o siguiente control |
|---|---|---|
| R7-00 Reconocimiento selectivo | PASS | Ruta, rama, remoto, HEAD, árbol local, BI, dashboards, RBAC y pruebas relacionados revisados |
| R7-06 Permisos efectivos | PASS | Vista explicable por usuario, procedencia por rol, unión territorial y ocultación de asignaciones fuera de autoridad verificadas |
| R7-04 Visibilidad de BI | PASS | Política por dominio aplicada en HTML, API, perfiles y XLSX; migración preserva roles R6 existentes |
| R7-01/03 BI y filtros | PENDIENTE | Continuar sobre `apps/analytics`; no crear módulo paralelo |
| R7-05 Roles avanzados | EN CURSO | Siguiente: administrar visibilidad analítica por rol con búsqueda, agrupación y auditoría |
| R7-07/14 UX y documentos | PENDIENTE | Refinamiento selectivo después de garantías P0/P1 |
| R7-15/16 Infraestructura y rendimiento | PENDIENTE | Preparación reproducible, sin aplicar firewall o DNS reales |

## Bloque cerrado: permisos efectivos / Completed block

- La ficha administrativa de usuario muestra cada permiso efectivo vigente,
  su módulo, carácter sensible, roles de procedencia y alcance global o por
  sucursales.
- Varias asignaciones que aportan el mismo permiso se consolidan sin perder la
  procedencia ni mezclar el alcance de otros permisos.
- Asignaciones futuras, vencidas, inactivas y roles desactivados se excluyen del
  resultado efectivo mediante `User.active_role_assignments()`.
- Un administrador limitado a sucursal no recibe información sobre roles
  globales o superiores fuera de su autoridad existente.
- No se añadieron modelos, dependencias ni migraciones.

Archivos relevantes:

- `apps/accounts/selectors.py`
- `apps/accounts/views.py`
- `templates/accounts/user_detail.html`
- `apps/accounts/tests/test_effective_permissions_r7.py`

## Bloque cerrado: visibilidad de BI / Completed block

- Se añadieron permisos por necesidades reales: resumen ejecutivo, ventas,
  ingresos, costes, rentabilidad, inventario, CRM, facturación, comparativo
  global de sucursales, exportación y administración de visibilidad.
- La migración `accounts.0008_analytics_visibility_permissions` concede los
  nuevos dominios a todo rol existente que ya poseía `analytics.view`, de modo
  que la actualización no recorta silenciosamente el acceso R6.
- El resolver central combina múltiples roles activos y exige una asignación
  global vigente para habilitar el comparativo entre sucursales.
- HTML y API eliminan métricas, totales monetarios, CRM, inventario,
  rentabilidad y comparativos que el usuario no puede consultar.
- El XLSX crea únicamente hojas autorizadas. El dataset de leads y los perfiles
  ejecutivos de cliente/asesor requieren visibilidad CRM además del permiso
  general o de exportación correspondiente.
- Los filtros de asesor y origen no se renderizan ni aceptan valores manipulados
  cuando CRM está denegado; así no exponen identidades laterales.
- No se añadieron dependencias y las capacidades opcionales permanecen OFF.

Archivos relevantes:

- `apps/analytics/permissions.py`
- `apps/analytics/views.py`
- `apps/analytics/api/views.py`
- `apps/analytics/forms.py`
- `templates/analytics/internal/commercial_dashboard.html`
- `apps/accounts/migrations/0008_analytics_visibility_permissions.py`
- `apps/accounts/management/commands/seed_roles.py`
- `apps/analytics/tests/test_visibility_r7.py`

## Pruebas y resultados / Tests and results

- `python -m pytest apps/accounts/tests/test_effective_permissions_r7.py apps/accounts/tests/test_roles.py apps/accounts/tests/test_role_privilege_boundary.py -q`
  → **15 passed**.
- `python -m ruff check apps/accounts/selectors.py apps/accounts/views.py apps/accounts/tests/test_effective_permissions_r7.py`
  → **PASS**.
- `git diff --check` → **PASS**; solo advertencias informativas de conversión
  LF/CRLF del entorno Windows.
- Regresión BI/CRM focalizada → **21 passed**; después de proteger filtros,
  repetición afectada → **18 passed**.
- Regresión ampliada de analítica, CRM, contratos de roles, exportaciones,
  dashboard y límites RBAC → **79 passed, 1 skipped**. El `skip` es preexistente
  y explícito en `test_d5_export_authorization.py`: el endpoint parametrizado
  exige un único permiso y no admite la prueba de permiso parcial.
- `python manage.py check` → **PASS**, sin incidencias.
- `python scripts/audit_bilingual_documentation.py --strict` → **PASS**.
- `python manage.py makemigrations --check --dry-run` → sin cambios de modelos;
  registró una advertencia local porque el host Docker `db` no resuelve fuera
  de Compose, sin invalidar la comprobación de archivos de migración.

## Git, riesgos y bloqueos / Git, risks and blockers

- HEAD de partida: `d7b5392d75b14b8ea39f605863b54e4a39799094`.
- Commit funcional del bloque: `ab263ac5` (`feat(accounts): explicar permisos efectivos`).
- Commit de visibilidad BI: `96a789b3` (`feat(analytics): controlar visibilidad por dominio`).
- Cambios del propietario preservados y excluidos: `.gitignore`, `AGENTS.md` y
  eliminación de `docs/ui/reference-v2.png`.
- Riesgos externos heredados sin cambio: D-025, D-010, staging real, DNS/TLS,
  proveedores, capacidad formal, pentesting autorizado, beta humana, revisión
  jurídica y aceptación empresarial.
- No se iniciaron pruebas humanas, VINOVA LAB, despliegues ni cambios reales de
  firewall/DNS.

## Próxima acción exacta / Exact next action

Implementar la administración avanzada de roles y visibilidad analítica: listado
con búsqueda y categorías, detalle comprensible de permisos, edición restringida
por autoridad, confirmación de cambios sensibles, vista previa de usuarios
afectados y auditoría de la modificación.
