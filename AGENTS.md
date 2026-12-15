# AGENTS.md — VINOVA

## 1. Proyecto
- Repositorio: `Tokyogh/vnv-cncs-`
- Rama: `integration/lite-pro`
- Proyecto Django, PostgreSQL, Redis, Celery y Docker.
- Arquitectura monocompañía y multisucursal.
- Objetivo: corregir y completar funcionalidades para la presentación.
- R15, Tailwind y rediseños generales suspendidos.

## 2. Trabajo
- Ejecutar misiones completas y autónomamente.
- Trabajar por lotes, sin interrumpir el desarrollo.
- Investigar causas raíz y corregirlas integralmente.
- Inspeccionar únicamente archivos relevantes.
- Reutilizar código y servicios existentes.
- Evitar refactorizaciones, dependencias y documentación innecesarias.
- Priorizar funcionalidad sobre estética.
- Ahorrar tokens y mantener informes breves.

## 3. Restricciones
- No modificar `web_carros/`, VINOVA-COMERCIAL, respaldos ni datos empresariales.
- `web_carros/` es exclusivamente referencia de consulta.
- No recuperar versiones locales anteriores.
- No eliminar volúmenes ni reiniciar bases de datos.
- No ampliar el alcance autorizado ni habilitar SRI.
- No realizar cambios ajenos a la misión.

## 4. Integridad y seguridad
- Preservar RBAC, ownership, aislamiento por sucursal y auditoría.
- Validar permisos y operaciones siempre en backend.
- Mantener CSRF, autenticación, sesiones y protección de archivos.
- Preservar transacciones, concurrencia e idempotencia.
- Usar Decimal para importes monetarios.
- Evitar duplicados y pérdida de información histórica.
- Mantener migraciones compatibles.
- Las excepciones QA solo pueden existir en entornos de prueba autorizados.

## 5. Pruebas
- NO ejecutar pruebas durante esta etapa.
- No utilizar Pytest, Playwright, Chromium, Firefox, linters, auditorías ni verificaciones automáticas.
- No iniciar campañas QA.
- No modificar expectativas ni introducir soluciones simuladas.
- Reservar todas las pruebas para la fase final, únicamente con autorización expresa.
- Nunca afirmar que algo fue probado si no se ejecutó.

## 6. Git
- Trabajar exclusivamente en la rama autorizada.
- No realizar commits ni pushes sin autorización expresa.
- No utilizar reset destructivo, force push ni reescritura de historial.
- No sobrescribir cambios ajenos.

## 7. Entrega
Al finalizar cada misión, informar brevemente:
- Correcciones realizadas.
- Archivos principales modificados.
- Migraciones necesarias.
- Pendientes o bloqueos reales.

No generar informes extensos ni repetir información.