# F19 — Estado activo

## Estado

- **Fase:** F19.2–F19.17 implementadas y verificadas; beta humana y gates externos pendientes.
- **Rama:** `integration/lite-pro`.
- **HEAD inicial:** `77233a1d53717bdcead05b5d231c1658c936b37d`.
- **HEAD ejecutable F19:** `0ebeeafe`.
- **Remoto autorizado:** `origin` → `https://github.com/Tokyogh/vnv-cncs-.git`.
- **Fuera de alcance:** repositorio comercial, `web_carros/`, reconstrucción F18, merge, push y despliegue.
- **Cambios locales preservados:** `.gitignore`, `AGENTS.md` y eliminación local de `docs/ui/reference-v2.png`.

## Avances

- Inventariadas capacidades existentes y operaciones críticas; no se habilitaron reglas empresariales ambiguas.
- Implementado `appointments` con tipos, disponibilidad, capacidad, solicitudes, estados, historial y contactos humanos.
- Integrados descubrimiento público, continuidad segura, portal “Mis citas”, bandeja Staff y configuración por sucursal.
- Ampliada la verificación de correo y añadido OTP telefónico con hash, caducidad, límites, invalidación por cambio y provider cerrado por defecto.
- Implementado `approvals` con payload íntegro, quorum, decisiones independientes, caducidad, revalidación y ejecución atómica/idempotente.
- Integrado el modo global de Staff Access con dos aprobaciones; las reducciones Owner conservan MFA, contraseña actual, motivo y auditoría.
- Corregido el enlace de registro público que terminaba en 404 cuando la empresa deshabilitaba esa función.
- Corregido PostgreSQL `FOR UPDATE` para bloquear solo la fila principal y no relaciones opcionales de un `LEFT JOIN`.
- Cerrado el acceso vacío al panel crítico para Staff sin rol ni solicitudes propias.
- Añadido E2E F19 con OTP QA, ownership, confirmación, doble autorización, Owner y ocho anchos de 320 a 1440 px.
- Publicados arquitectura, STRIDE/ASVS, matriz de permisos, once capturas, mapa funcional y guía beta de 19 casos.

## Evidencia

- Suite completa: **2.743 aprobadas, 46 omitidas**, 0 fallos, 122,94 s.
- PostgreSQL aislado, citas + aprobaciones: **25 aprobadas**, 0 fallos; incluye carreras de último cupo y quorum final.
- PostgreSQL + Redis + Chromium, escenario F19: **2 aprobadas**, 0 fallos, 0 omisiones, 76,73 s.
- `manage.py check`: 0 incidencias.
- `makemigrations --check --dry-run`: sin drift.
- Ruff focal, `compileall` y `git diff --check`: aprobados.
- Gitleaks del bloque ejecutable staged: 0 hallazgos.
- Auditoría bilingüe: código F19 conforme; dos faltantes preexistentes del instalador F18 permanecen fuera de alcance.

## Riesgos y pendientes externos

1. Los 19 casos beta requieren ejecución humana y evidencia segura.
2. SMTP y proveedor telefónico autorizados requieren validación real en staging; el outbox QA no acredita entrega.
3. Safari iOS y Chrome Android físicos no fueron probados.
4. Capacidad sostenida, sink externo de auditoría, TLS y operación de staging siguen como gates de producción.
5. `installer/windows_demo/build.ps1` y `installer/windows_demo/runtime/Common.ps1` conservan faltantes bilingües preexistentes, fuera de F19.

## Commits F19

- `a814b8d3` — inventario focalizado y decisiones de arquitectura.
- `ee774996` — agendamiento, verificación de contacto y notificaciones.
- `7a347bf8` — motor reutilizable de aprobaciones e integración Staff Access.
- `0ebeeafe` — concurrencia PostgreSQL, autorización y recorrido E2E.

## Próxima acción exacta

Ejecutar beta humana F19 en un entorno autorizado y validar proveedores reales exclusivamente en staging. No promover a producción ni publicar sin instrucción expresa y sin completar gates externos.
