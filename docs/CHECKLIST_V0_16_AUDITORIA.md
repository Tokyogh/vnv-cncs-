# Checklist v0.16

## Instalación

- [ ] Copiar los archivos del ZIP sobre el proyecto principal.
- [ ] Conservar `.env`, `media/`, `private/` y base de datos.
- [ ] Ejecutar `docker compose down` sin `-v`.
- [ ] Construir imágenes.
- [ ] Ejecutar migraciones.
- [ ] Ejecutar `seed_roles`.
- [ ] Levantar servicios.

## Vehículos

- [ ] Crear un vehículo sin VIN real.
- [ ] Confirmar que se genera `internal_code`.
- [ ] Crear otra unidad igual y confirmar sufijo `-02`.
- [ ] Importar un vehículo con VIN vacío.
- [ ] Reimportar usando `codigo_interno` y confirmar actualización.
- [ ] Confirmar que ventas, reportes y facturas muestran el código interno.

## Auditoría

- [ ] Abrir `/dashboard/audit/` con Superadmin.
- [ ] Probar filtros por usuario, acción, fecha, sucursal e IP.
- [ ] Editar un vehículo y revisar before/after.
- [ ] Descargar un documento privado y revisar evento sensible.
- [ ] Fallar un login y revisar la alerta.
- [ ] Probar exportación CSV y XLSX.
- [ ] Resolver una alerta como Administrador general.
- [ ] Confirmar que Auditor no puede cerrar alertas.
- [ ] Abrir verificación de integridad.
- [ ] Ejecutar `python manage.py verify_audit_integrity`.

## Seguridad

- [ ] Confirmar que claves/tokens aparecen redactados.
- [ ] Confirmar que usuarios sin `audit.view` reciben 403.
- [ ] Confirmar que la API es solo lectura.
- [ ] Mantener `VINOVA_TRUST_PROXY_HEADERS=False` salvo proxy controlado.
