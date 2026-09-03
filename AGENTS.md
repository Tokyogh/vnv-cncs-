# VINOVA PRO
Single-tenant: 1 instalación=1 organización; múltiples sucursales/usuarios/roles/departamentos. NO SaaS/multitenancy/tenant schemas/db/routing/domains. Modelos Company/Organization existentes: auditar antes de modificar; no mega-refactor por nomenclatura.

Prioridad: integridad>seguridad>autorización>trazabilidad>modularidad>mantenibilidad>recuperación>rendimiento>UX.

Fuente verdad: código+migraciones+DB+tests. Docs/histórico no sustituyen inspección. Antes de implementar: buscar→inspeccionar→reutilizar→modificar mínimo. No duplicar funcionalidad.

Docs bajo demanda, NO releer completos:
- `docs/ROADMAP.md`: versiones/funciones.
- `docs/SECURITY.md`: seguridad.
Usar `rg` para sección/término necesario.

Stack: Python3.12,Django,DRF,PostgreSQL,Redis,Celery/Beat,Gunicorn,Nginx,Docker/Compose,Templates,HTMX,Alpine,pytest,Playwright,Ruff,PowerShell. No React/Vue/Next/Angular sin decisión explícita.

Arquitectura: models=integridad; forms/serializers=validación; views/API=HTTP; services=negocio; selectors=queries; permissions/scopes=autorización; tasks=async; tests=regresión. Reutilizar services desde HTML/API/Celery/commands/CRM. No duplicar reglas críticas.

Scopes: sucursal+usuario+rol+permisos+ownership+estado. Aplicar en views/API/selectors/search/autocomplete/dashboard/reports/exports/docs/Celery. Roles altos autorizados pueden alcance global. UI oculta != autorización backend.

Módulos opcionales centralizados. OFF debe bloquear nav/dashboard/forms/actions/views/API/HTMX/tasks/notifs/URL directa. Incremental; no flags arbitrarios ni mega-refactor. Mantenimiento/postventa/3D opcionales. NO mantenimiento obligatorio, intervalos universales ni avisos automáticos por kilometraje. NO chat/WhatsApp interno. NO SRI obligatorio.

Seguridad siempre: VALIDAR+AUTENTICAR+AUTORIZAR+AISLAR+LIMITAR+AUDITAR. Input externo=no confiable; frontend=no frontera seguridad. Consultar `docs/SECURITY.md` solo cuando relevante. Vulnerabilidad corregida→test regresión cuando razonable.

Operaciones críticas: `transaction.atomic`, locks/`select_for_update`, constraints DB, idempotencia, estados y concurrencia cuando corresponda. No reducir garantías comerciales existentes.

Bloque v1.1 integridad comercial ya cerrado: doble reserva/venta, exclusividad RESERVED/SOLD, expiración, Celery, liberación, inventario, sobrepago, concurrencia, permisos temporales, branch scope, API endurecida, services centrales, `sales.0002_commercial_integrity_v110`. No reimplementar; verificar solo si necesario.

Docker: hostname `db` funciona dentro Compose. Checks PostgreSQL dependientes→Docker. Nunca `docker compose down -v` sin autorización.

Migraciones: solo necesarias; prevalidar antes de constraints; no alterar datos reales silenciosamente; inconsistencia que requiere decisión→detener esa operación. No modificar applied migrations casualmente.

Tests: afectado→módulo→relacionados→suite amplia al cierre. Fallo→causa raíz→fix→retest. No alterar tests válidos para esconder bugs. PostgreSQL real para constraints/locks/concurrencia/transacciones/RLS; Redis/Celery real cuando aplique.

Performance oportunista: N+1,paginación,queries repetidas/agregaciones/cargas pesadas. Preferir select_related/prefetch_related/annotate/aggregate/selectors/índices justificados. No microoptimizar sin necesidad.

PROTEGER: `.env`,`.env.staging`,`nd.txt`,credenciales,tokens,keys,certificados,DB/volúmenes/backups/media/private reales. Nunca secrets en Git.

Git inicio: revisar status/rama/cambios. Preservar trabajo previo. PROHIBIDO sin autorización: `git reset --hard`,`git clean`,`docker compose down -v`,`git push --force`,`git push --force-with-lease`.

Flujo AFK por unidad coherente:
inspeccionar→implementar→test→fix→validar→diff/secret-check→git add selectivo→diff staged→commit→push→continuar.
Commit solo estado sólido. Push normal tras tests. Si push bloqueado: conservar commits y continuar; no reintentar repetidamente ni forzar. No mezclar cambios preexistentes ambiguos.

Autonomía: no pedir decisiones técnicas menores. Resolver problemas seguros y continuar. Detener solo por riesgo datos, inconsistencia real que exige decisión, credenciales/servicio externo imprescindible, acción destructiva, decisión producto incompatible no definida, conflicto Git que exige reescribir historial o regresión crítica irresoluble.

Contexto/tokens: usar `rg`,símbolos,tests,diffs y archivos mínimos. NO releer docs completos, imprimir archivos/logs/diffs enormes, repetir auditorías ya hechas ni producir reportes intermedios innecesarios.

Al terminar/bloqueo: reporte breve con versiones/bloques cerrados,cambios,seguridad,migraciones,tests,commits/push,bloqueo,pendientes,próximo paso.
OUTPUT: minimizar texto al máximo. Durante trabajo AFK no narrar razonamiento, planes, archivos leídos, comandos, progreso ni resultados parciales salvo bloqueo/riesgo. Usar herramientas directamente. Si debe informar, máximo 1 línea técnica compacta. No repetir contexto conocido. Reporte final breve solo al terminar/bloquearse.
TOKEN/OUTPUT: tools>text. No narrar plan/progreso/comandos/resultados parciales. Texto solo si bloqueo real; máximo 1 línea. Acumular resultados para reporte final mínimo. Unidad/version terminada != stop: consultar ROADMAP por rg y continuar automáticamente al siguiente gap. Stop solo: bloqueo real, límite de uso o roadmap completo.
CROSS-AGENT: cambios de otro agente requieren validación mínima, no auditoría completa: diff corto+tests/checks relacionados. Profundizar solo ante fallo/riesgo. Si pasa, continuar desarrollo inmediatamente.