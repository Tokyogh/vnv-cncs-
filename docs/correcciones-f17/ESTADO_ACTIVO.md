# F17 — Estado activo

Fecha: 2026-10-18
Rama: `integration/lite-pro`
Base: `fd51251b`

## Bloque actual

F17.5–F17.7 — Formato VNV, canje sin kilometraje y gestión ampliada de vehículos.

## Avances

- Rama, HEAD y remoto verificados: local y `origin/integration/lite-pro` sincronizados al iniciar.
- Cambios ajenos identificados y excluidos: `AGENTS.md` y `.gitignore`.
- Flujos relevantes localizados sin modificar `web_carros/`.
- F17.1–F17.4: defectos de contacto reproducidos, validadores reutilizados y obligatoriedad contextual definida.
- Solicitudes comerciales conservadas como captura pública referencial, con Decimal, límites técnicos y rate limiting existente.
- Auditor heredado de contacto añadido como procedimiento de solo lectura y sin exposición del valor.

## Pendientes

- Ejecutar F17.5–F17.12 por bloques probados y con commits independientes.

## Bloqueos

- No existe una política empresarial aprobada de montos mínimos comerciales; no se inventó una.

## Pruebas

- F17 contacto/solicitudes: 10 aprobadas.
- Regresión de cuentas, clientes, leads, privacidad y portal: 201 aprobadas, 5 omitidas.
- Django check, Ruff y compileall: aprobados.

## Commits

- Primer commit F17 pendiente de crear tras revisar el índice.

## Próxima acción exacta

Corregir el contrato real del código VNV, retirar el kilometraje del canje y completar la gestión autorizada de atributos relacionados del vehículo.
