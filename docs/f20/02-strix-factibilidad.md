# F20 — Factibilidad de Strix

Fecha de revisión: 2026-11-03

## Fuente y versión observada

- repositorio oficial: <https://github.com/usestrix/strix>;
- paquete observado en `pyproject.toml`: `strix-agent` 1.7.0;
- licencia declarada: Apache-2.0;
- runtime: Python 3.12 o superior y Docker;
- operación: requiere un modelo LLM configurado; el coste y transferencia de
  datos dependen del proveedor seleccionado;
- la primera ejecución puede descargar una imagen sandbox.

## Decisión

**PENDIENTE EXTERNO — no ejecutado.** El equipo tiene Docker y Python
compatibles, pero esta misión no suministró una credencial LLM QA, un proveedor
aprobado ni una autorización de transferencia de código, prompts y resultados.
Inventar una clave o reutilizar secretos existentes violaría el alcance.

## Condiciones para una ejecución futura

1. Instancia VINOVA efímera, sin conexión a producción ni terceros.
2. Base de datos y usuarios exclusivamente sintéticos.
3. Allowlist del target y prohibición expresa de SRI/proveedores reales.
4. Clave LLM creada para QA, con presupuesto y retención aprobados.
5. Registro de versión, imagen, hashes, prompts, hora de inicio y parada.
6. Alcance: RBAC, IDOR, sesiones, citas, mensajería, aprobaciones, archivos y
   APIs propias.
7. Verificación manual de cada hallazgo antes de modificar código.
8. Eliminación segura del entorno y rotación de cualquier secreto temporal.

Strix sería evidencia complementaria, no certificación ni sustituto de las
pruebas de seguridad existentes.
