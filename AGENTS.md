# VINOVA PRO

Single-tenant: 1 instalación=1 organización; múltiples sucursales/usuarios/roles/departamentos. NO SaaS/multitenancy/tenant schemas/db/routing/domains. Modelos Company/Organization existentes: auditar antes de modificar; no mega-refactor por nomenclatura.

Prioridad: integridad>seguridad>autorización>trazabilidad>modularidad>mantenibilidad>recuperación>rendimiento>UX.

Fuente verdad: código+migraciones+DB+tests. Docs/histórico no sustituyen inspección. Antes de implementar: buscar→inspeccionar→reutilizar→modificar mínimo. No duplicar funcionalidad.

Docs bajo demanda, NO releer completos:
- `docs/ROADMAP.md`: roadmap funcional principal.
- `docs/SECURITY.md`: seguridad.
- Roadmaps/documentos específicos de una iniciativa activa, si existen.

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

PROTEGER: `.env`,`.env.staging`,credenciales,tokens,keys,certificados,DB/volúmenes/backups/media/private reales. No introducir nuevos secrets en Git.

`nd.txt` es artefacto preexistente protegido y opaco: NO inspeccionar contenido,modificar,borrar,mover,destrackear,sanear historial ni reportar como hallazgo salvo instrucción explícita del usuario. Su existencia/contenido conocido no bloquea iniciativas.

Git inicio: revisar status/rama/cambios. Preservar trabajo previo. PROHIBIDO sin autorización: `git reset --hard`,`git clean`,`docker compose down -v`,`git push --force`,`git push --force-with-lease`.

Flujo AFK por unidad coherente:

inspeccionar→implementar→test→fix→validar→diff/secret-check→git add selectivo→diff staged→commit→continuar.

Commit solo estado sólido.

Push normal SOLO cuando la iniciativa/prompt activo lo autorice explícitamente.

Si push está autorizado y falla: conservar commits y continuar; no reintentar repetidamente ni forzar.

No mezclar cambios preexistentes ambiguos.

Autonomía: no pedir decisiones técnicas menores. Resolver problemas seguros y continuar. Detener solo por riesgo datos, inconsistencia real que exige decisión, credenciales/servicio externo imprescindible, acción destructiva, decisión producto incompatible no definida, conflicto Git que exige reescribir historial, regresión crítica irresoluble o límite técnico/uso.

# ACTIVE INITIATIVE

Una instrucción explícita actual del usuario define la iniciativa activa y tiene prioridad operativa sobre roadmaps históricos o cerrados.

El prompt/instrucción actual define scope,objetivos,exclusiones y criterio de cierre de la iniciativa. AGENTS.md define reglas permanentes. Ante aparente conflicto: preservar seguridad/datos y seguir la instrucción explícita más reciente del usuario; no reinterpretar una exclusión explícita como nueva tarea.

Ejemplos: UI/UX, QA, seguridad, performance, deployment, migración, release, documentación o una nueva versión funcional.

`docs/ROADMAP.md` representa el roadmap funcional principal. Que esté cerrado significa únicamente que ese roadmap funcional está completo.

ROADMAP funcional cerrado != STOP si existe una iniciativa activa con trabajo pendiente.

Si la iniciativa tiene una fuente de verdad específica (ej. `docs/UI_UX_V200.md`), usarla hasta completar esa iniciativa.

No buscar ni ejecutar tareas no relacionadas de otros docs mientras exista una iniciativa activa. Ej.: durante UI/UX no saltar a Trivy/Docker/security/backend/deployment solo porque aparezca un pendiente histórico.

Una unidad/fase/commit/test terminado != STOP.

Después de cerrar una unidad:

validar→commit si corresponde→consultar SOLO la fuente de verdad de la iniciativa activa→continuar al siguiente pendiente.

STOP solo cuando:
- iniciativa activa completa;
- bloqueo real que requiere usuario;
- riesgo/datos/acción destructiva requiere autorización;
- decisión de producto incompatible no inferible;
- límite técnico/uso.

Solo si NO existe iniciativa activa, consultar `docs/ROADMAP.md` por `rg` para encontrar el siguiente gap funcional. Si tampoco hay gaps, STOP.

# SCOPE CONTROL

Respetar el scope de la iniciativa activa.

No convertir un hallazgo incidental en una nueva iniciativa.

Hallazgo fuera de scope:
- si es crítico/inmediato y afecta seguridad, integridad o ejecución actual→resolver mínimo o bloquear según riesgo;
- si no es crítico→registrar brevemente y continuar scope activo.

No repetir auditorías completas ya cerradas salvo fallo/evidencia nueva o instrucción explícita.

CROSS-AGENT: cambios de otro agente requieren validación mínima: diff dirigido+tests/checks relacionados. No reauditar todo por defecto. Profundizar solo ante fallo/riesgo/evidencia. Si pasa, continuar iniciativa activa.

AUDIT→IMPLEMENT: si otro agente ya entregó auditoría concreta, usar sus hallazgos como mapa de trabajo, pero confirmar cada hallazgo de forma dirigida antes de modificar. NO repetir auditoría completa. Auditor implementa diagnóstico; implementador corrige; validación final puede volver a agente independiente.

# FRONTEND / UI ARCHITECTURE

Mantener frontend modular, legible y mantenible al nivel del backend.

Evitar:
- god CSS files;
- JS monolítico;
- templates gigantes con responsabilidades múltiples;
- estilos/scripts inline innecesarios;
- duplicación entre páginas;
- colores/spacing hardcoded cuando existe token;
- selectores ambiguos (`box1`,`container2`,`new`,`final`);
- `!important` salvo necesidad técnica justificada;
- mega-refactors puramente estéticos.

Preferir separación conceptual coherente con el proyecto:

CSS:

tokens/core → themes → components → layouts → pages/responsive/accessibility.

JS:

core → components → pages, cuando la escala lo justifique.

Templates:

base → partials/components → public/auth/staff/modules.

No imponer carpetas por dogma ni fragmentar archivos pequeños sin beneficio. Cada archivo debe tener responsabilidad clara. Reutilizar componentes antes de copiar markup/CSS/JS.

Refactor arquitectónico debe preservar comportamiento y apariencia salvo instrucción contraria. Migrar por responsabilidad y consumidores reales: identificar→mover/consolidar→validar→retirar legacy. No mantener indefinidamente dos implementaciones activas de la misma responsabilidad. No medir calidad por LOC ni cantidad de archivos.

# UI / UX QUALITY

En iniciativas UI/UX, funcionamiento técnico != aprobación visual.

Tests verdes, screenshots generados, ausencia de overflow o E2E PASS permiten reportar `TECHNICAL UI PASS`, pero NO `VISUAL APPROVED` sin revisión del usuario.

Si el usuario proporciona imagen/mockup/referencia visual, esa referencia es especificación visual prioritaria sobre interpretaciones genéricas como "moderno", "corporativo", "premium" o "automotriz".

Antes de marcar una pantalla técnicamente DONE verificar según aplique:
- funcionalidad;
- referencia visual/dirección asignada;
- responsive;
- Light/Dark;
- accesibilidad básica;
- estados interactivos;
- ausencia de overflow/cortes.

No sustituir una referencia específica por una plantilla genérica.

No inventar datos/funcionalidades para imitar una referencia. Adaptar la composición a capacidades/datos reales.

# THEMING

Light/Dark debe usar una implementación global compartida, no lógica duplicada por página.

Preferir design tokens/CSS custom properties. Paleta reemplazable principalmente desde tokens/themes.

Preferencia de tema debe persistir coherentemente entre public/auth/staff. Respetar `prefers-color-scheme` cuando corresponda y evitar flash incorrecto si es viable.

Cambiar paleta no debe exigir reescribir páginas/componentes.

# RESPONSIVE

Responsive es requisito de implementación, no parche final.

Diseñar/recomponer según contenido. No comprimir desktop hasta que "quepa".

Validar viewports representativos cuando la iniciativa afecte UI.

No considerar responsive correcto con:
- overflow accidental;
- navegación rota;
- controles fuera del viewport;
- formularios/modals cortados;
- texto ilegible;
- imágenes deformadas;
- tablas inutilizables.

En tablas densas: adaptar/priorizar/recomponer en móvil; scroll horizontal solo cuando sea deliberadamente la mejor UX.

Touch no debe depender de hover.

# VISUAL ASSETS

Imagen=asset. Efectos necesarios para composición/legibilidad=CSS/UI.

No depender de imágenes preeditadas con texto, botones, gradientes u overlays obligatorios.

Assets visuales deben poder reemplazarse sin reescribir estructura CSS/layout.

Usar `object-fit`,`object-position`,`srcset/sizes`,lazy loading/prioridad cuando corresponda.

No descargar assets aleatorios ni añadir dependencias visuales pesadas sin necesidad/instrucción.

# UI VALIDATION

Automatización visual valida técnica, no gusto humano.

Usar Playwright/browser cuando corresponda para:
- overflow;
- navegación;
- theme persistence;
- formularios;
- estados;
- responsive;
- errores JS;
- screenshots de inspección.

No crear pixel-perfect tests frágiles salvo requerimiento explícito.

Cambios UI no deben romper auth,CSRF,permissions,scopes,feature flags,HTMX/API/forms/workflows.

# CONTEXT / TOKENS

Usar `rg`,símbolos,tests,diffs y archivos mínimos. NO releer docs completos, imprimir archivos/logs/diffs enormes, repetir auditorías ya hechas ni producir reportes intermedios innecesarios.

OUTPUT: tools>text. Durante trabajo AFK no narrar razonamiento,planes,archivos leídos,comandos,progreso ni resultados parciales salvo bloqueo/riesgo. Si debe informar, máximo 1 línea técnica compacta. No repetir contexto conocido.

Al terminar/bloqueo: reporte breve con iniciativa/estado,cambios,seguridad,migraciones,tests,commits/push,bloqueo,pendientes/próximo paso.

Para UI distinguir:
- `TECHNICAL UI PASS`: validaciones automáticas/técnicas verdes.
- `VISUAL APPROVAL`: solo después de revisión explícita del usuario.