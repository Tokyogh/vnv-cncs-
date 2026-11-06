# F22.4 — Responsive (revalidación de evidencia F21)

Fecha: 2026-11-05.

## Clasificación

**QA LOCAL.** No se generaron capturas nuevas en esta sesión. Se conserva la
última ejecución verificada F21 y se revisa su vigencia frente a los cambios F22.

## Evidencia vigente (F21)

- 386 combinaciones ejecutadas sobre 145 rutas;
- 357 `PASS`, 22 `NOT_APPLICABLE`, 7 `BLOCKED`, 0 `FAIL`;
- 360 capturas reales;
- viewports: 320, 360, 375, 390, 430, 768, 1024 y 1440 px.

## Cambios F22 y riesgo visual

F22.1–F22.3 modificaron modelos, servicios, settings, pruebas y documentación
del SRI, además de documentos de archivos/comunicaciones. No se añadieron ni
modificaron plantillas, CSS, JavaScript, menús, formularios o rutas HTML. Por
ello no existe una superficie visual nueva que exija recaptura y no se observó
regresión propia.

## Bloqueos conservados (7)

1. Registro público deshabilitado por configuración: no hay pantalla navegable.
2. Verificación 2FA requerida: precondición controlada no disponible.
3. Tres pantallas representativas del administrador Django móvil con controles
   táctiles menores a 24 px (botón de cierre de sesión y casillas de selección).
   Son controles del framework de administración, no superficies propias de
   VINOVA; su corrección requiere una decisión de personalización del admin.

Ninguno se reclasifica como `PASS`.

## Inventario

`python scripts/f21_interface_inventory.py` regenera la matriz y, por diseño,
devuelve las filas ejecutadas a `NOT_EXECUTED`. Por eso su salida no se
sobrescribió: hacerlo borraría la evidencia F21. El inventario versionado se
mantiene intacto.

## Gates externos

- ejecución con Chromium/QA stack y empaquetado privado de nuevas capturas;
- revisión manual en dispositivos físicos no probados;
- decisión sobre personalización táctil del Django Admin;
- validación humana de accesibilidad y flujos con datos reales controlados.
