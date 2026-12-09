# AGENTS.md — VINOVA

## 1. Alcance y entorno

- Proyecto monocompañía y multisucursal. No SaaS ni multitenant.
- Repositorio: `C:\Users\elias\OneDrive\Escritorio\vinova-cns+`.
- Remoto: `Tokyogh/vnv-cncs-`.
- Rama activa: `integration/lite-pro`.
- Priorizar estabilidad funcional. R15, Tailwind y rediseño general suspendidos.
- No modificar `web_carros/`, VINOVA-COMERCIAL, respaldos, datos empresariales ni cambios ajenos a la misión.
- Verificar rama, HEAD, remoto y cambios locales antes de intervenir.

## 2. Autonomía y ahorro de tokens

- Ejecutar la misión completa autónomamente, dividida internamente en fases.
- Inspeccionar únicamente archivos y dependencias relevantes.
- Reutilizar funcionalidades existentes antes de desarrollar nuevas.
- Evitar auditorías repetidas, lecturas masivas, explicaciones extensas y salidas innecesarias.
- Utilizar búsquedas dirigidas, diffs y resultados resumidos.
- Mantener un único checkpoint compacto con avances, pruebas, errores y siguiente acción.
- Reanudar desde el checkpoint sin repetir trabajo completado.
- Resolver decisiones técnicas ordinarias sin solicitar autorización.
- Ante bloqueos externos, continuar las tareas independientes.
- Nunca inventar resultados ni declarar completadas tareas sin verificar.

## 3. Arquitectura e integridad

- Preservar Django, PostgreSQL, Redis, Celery, Docker, Nginx, Templates, CSS y JavaScript actuales.
- No introducir frameworks o dependencias innecesarias.
- Mantener modularidad, comentarios bilingües útiles y encabezados de propósito en archivos propios.
- Preservar RBAC, ownership, aislamiento por sucursal, auditoría, transacciones e idempotencia.
- Validar y autorizar siempre en backend.
- Mantener integridad histórica, migraciones compatibles y Decimal para importes monetarios.
- No duplicar clientes, ventas, pagos, facturas ni movimientos de inventario.
- No ampliar el alcance tributario ni habilitar SRI, GA4 o integraciones no autorizadas.

## 4. Correcciones y experiencia de usuario

- Investigar causas raíz, no ocultar síntomas.
- Verificar efectos relacionados entre módulos.
- Conservar estilos e identidad visual actuales.
- Corregir responsive, overflow, formularios, navegación y accesibilidad cuando afecten la funcionalidad.
- Reutilizar componentes compartidos.
- No realizar rediseños generales ni cambios estéticos ajenos a la misión.

## 5. Seguridad

- Preservar autenticación, MFA, sesiones, CSRF, permisos, validación, protección de archivos y privacidad.
- Mantener controles de concurrencia y operaciones críticas.
- No debilitar seguridad para aprobar pruebas.
- No ocultar vulnerabilidades, modificar expectativas ni añadir skips injustificados.
- Distinguir documentos comerciales internos de comprobantes autorizados por SRI.
- No presentar verificaciones locales como certificaciones externas.

## 6. Pruebas durante el desarrollo

- Reproducir cada defecto y añadir regresiones pertinentes.
- Ejecutar pruebas rápidas y focalizadas después de cada cambio.
- Al cerrar cada fase, comprobar únicamente módulos afectados y dependencias relevantes.
- Utilizar Ruff, Django check, Pytest selectivo y Playwright focalizado según corresponda.
- Corregir inmediatamente los fallos detectados.
- No ejecutar suites completas repetidamente.
- Reservar las pruebas extensivas para el candidato final.

## 7. Validación final

- Ejecutar una campaña integral de backend, integración, E2E, RBAC, seguridad, concurrencia, migraciones y regresión.
- Verificar instalación portable, arranque, persistencia y flujos empresariales reales.
- Utilizar pruebas de navegador y responsive sobre las superficies afectadas.
- Registrar resultados reales, skips, advertencias y bloqueos.
- Corregir defectos y repetir las comprobaciones necesarias.
- Reservar beta humana, aceptación empresarial y VINOVA LAB intensivo para autorización expresa.
- No declarar producción lista únicamente por aprobar pruebas locales.

## 8. Distribución portable y Git

- Garantizar instalación mediante ZIP y BAT existente en `portable/`.
- No exigir modificaciones manuales de configuración al usuario final.
- Mantener sincronizados instalador, Docker Compose, imágenes, dependencias, migraciones y configuración.
- Integrar Brevo SMTP y conservar Mailpit como alternativa local.
- No imprimir credenciales en logs ni incluirlas en evidencias.
- No eliminar volúmenes ni restaurar bases de datos indiscriminadamente.
- No realizar force push, reset destructivo ni reescritura de historial.
- Publicar únicamente los cambios correspondientes a la misión autorizada.
- No incorporar R15 ni cambios visuales pendientes.

## 9. Cierre

Entregar un resumen compacto con:

- Incidencias corregidas y pendientes.
- Archivos y módulos afectados.
- Pruebas ejecutadas y resultados reales.
- Estado de la instalación portable.
- Riesgos y bloqueos.
- Commit, push y sincronización, cuando corresponda.

La evidencia prevalece sobre las afirmaciones.
