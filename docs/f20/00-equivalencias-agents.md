# F20 — Consolidación de AGENTS.md

Fecha: 2026-11-03

## Fuentes comparadas

- versión confirmada en `HEAD`: 12 secciones compactas y 114 líneas medidas;
- borrador local proporcionado por el propietario: 15 secciones y 148 líneas medidas;
- respaldo local previo a F20: `run/f20/AGENTS.before-f20.md`, ignorado por Git.

Las cifras observadas en el repositorio no coinciden con la estimación de 419
líneas y 33 secciones del encargo. Se utilizó el contenido real del archivo, sin
inventar secciones ausentes.

## Equivalencias

| Versión anterior | Versión consolidada | Resultado |
|---|---|---|
| Proyecto, paridad y datos | Identidad, arquitectura, vehículos y experiencia visual | Conserva monocompañía/multisucursal, referencia LITE de solo lectura y prohibición de datos ficticios |
| Autonomía | Autonomía y continuidad | Conserva bloques verificables, checkpoint, no invención y preservación de cambios ajenos |
| Arquitectura | Arquitectura e integridad | Añade feature flags, idempotencia, auditoría y verificación del flujo completo |
| Seguridad y roles | Ciberseguridad, Staff Access y autorizaciones críticas | Conserva RBAC/ownership y documenta el motor F19 sin instrucciones históricas de implementación |
| Diseño y paridad | Experiencia visual y responsive | Mantiene referencia aprobada, mobile-first, accesibilidad y ocho anchos obligatorios |
| Documentación, pruebas y beta | Documentación y pruebas | Consolida evidencia, mapas, guías beta, comentarios bilingües y clasificación de resultados |
| Git y cierre | Git, distribución y cierre | Mantiene rama autorizada, no force push, exclusiones y separación comercial |

## Correcciones expresas F20

- SRI deja de estar excluido y se define como módulo opcional, configurable y
  desactivado por defecto.
- El código VNV queda descrito sin ambigüedad: prefijo `VNV` y cuatro bloques
  alfanuméricos, coherente con modelo, formulario y pruebas vigentes.
- F16–F19 se consideran línea base cerrada; solo se reabren ante regresión o
  cambio de alcance demostrado.
- Se incorporan reglas específicas para mensajería, WhatsApp, antivirus/CDR,
  onboarding, simulación financiera, analítica de inventario, responsive y
  pentesting Strix aislado.
- Se registra que retirar un secreto del árbol actual no sustituye la rotación
  de credenciales históricamente expuestas.

## Exclusiones preservadas

`web_carros/`, el repositorio comercial, datos reales, secretos, instalador F18,
merge, despliegue y reescritura de historial permanecen fuera de la
consolidación.
