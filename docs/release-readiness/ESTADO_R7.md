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
| R7-04 Visibilidad de BI | EN CURSO | Siguiente: diseñar permisos analíticos por dominio sin romper el permiso legado `analytics.view` |
| R7-01/03 BI y filtros | PENDIENTE | Continuar sobre `apps/analytics`; no crear módulo paralelo |
| R7-05 Roles avanzados | PENDIENTE | Añadir listado y búsqueda administrativa reutilizando el RBAC actual |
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

## Pruebas y resultados / Tests and results

- `python -m pytest apps/accounts/tests/test_effective_permissions_r7.py apps/accounts/tests/test_roles.py apps/accounts/tests/test_role_privilege_boundary.py -q`
  → **15 passed**.
- `python -m ruff check apps/accounts/selectors.py apps/accounts/views.py apps/accounts/tests/test_effective_permissions_r7.py`
  → **PASS**.
- `git diff --check` → **PASS**; solo advertencias informativas de conversión
  LF/CRLF del entorno Windows.

## Git, riesgos y bloqueos / Git, risks and blockers

- HEAD de partida: `d7b5392d75b14b8ea39f605863b54e4a39799094`.
- Commit funcional del bloque: `ab263ac5` (`feat(accounts): explicar permisos efectivos`).
- Cambios del propietario preservados y excluidos: `.gitignore`, `AGENTS.md` y
  eliminación de `docs/ui/reference-v2.png`.
- Riesgos externos heredados sin cambio: D-025, D-010, staging real, DNS/TLS,
  proveedores, capacidad formal, pentesting autorizado, beta humana, revisión
  jurídica y aceptación empresarial.
- No se iniciaron pruebas humanas, VINOVA LAB, despliegues ni cambios reales de
  firewall/DNS.

## Próxima acción exacta / Exact next action

Definir y probar una política central de visibilidad analítica por dominio
(ejecutivo, ingresos, costes, rentabilidad, ventas, inventario, CRM,
facturación, alcance global y exportación), con compatibilidad explícita para
los roles R6 existentes y aplicación en vistas, API, selectores y exportaciones.
