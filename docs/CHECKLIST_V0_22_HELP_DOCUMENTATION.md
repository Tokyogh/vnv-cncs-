# Checklist v0.22 — Ayuda interna y documentación

## Aplicación

- [ ] Ejecutar migraciones.
- [ ] Ejecutar `seed_roles`.
- [ ] Ejecutar `seed_help_center`.
- [ ] Confirmar acceso a `/dashboard/help/` con un usuario interno.
- [ ] Confirmar que un cliente no ve el Centro de ayuda.

## Contenido y permisos

- [ ] Un vendedor ve su manual y no el manual del administrador.
- [ ] Facturación ve su manual y checklist.
- [ ] Auditor ve auditoría, seguridad y contenido autorizado.
- [ ] Los artículos no autorizados responden 404 para no revelar su existencia.
- [ ] La búsqueda no muestra contenido fuera del rol.

## Capacitación

- [ ] Activar modo capacitación.
- [ ] Abrir vehículos, CRM, inventario o facturación.
- [ ] Confirmar el consejo contextual.
- [ ] Desactivar el modo desde el consejo.
- [ ] Confirmar que la preferencia persiste para el usuario.

## Checklists

- [ ] Marcar y desmarcar pasos.
- [ ] Confirmar porcentaje y conteo.
- [ ] Confirmar que otro usuario no comparte el progreso.
- [ ] Revisar eventos `help.checklist.updated` en auditoría.

## Documentación

- [ ] Abrir la vista imprimible de un manual.
- [ ] Probar “Imprimir o guardar como PDF” en el navegador.
- [ ] Revisar `docs/manuals/README.md`.
- [ ] Confirmar que README y versión muestran v0.22.
