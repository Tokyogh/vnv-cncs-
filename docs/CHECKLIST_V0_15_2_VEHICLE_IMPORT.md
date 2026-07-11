# Checklist de validación — v0.15.2 Importación de vehículos

## Instalación

- [ ] Ejecutar `docker compose down` sin `-v`.
- [ ] Reconstruir con `docker compose build`.
- [ ] Ejecutar migraciones con `docker compose run --rm web python manage.py migrate`.
- [ ] Levantar con `docker compose up`.

## Permisos y navegación

- [ ] Iniciar sesión como superadmin o usuario con `imports.manage`.
- [ ] Abrir `/dashboard/vehicles/`.
- [ ] Confirmar que aparece el botón **Importar vehículos**.
- [ ] Confirmar que un usuario sin `imports.manage` no puede usar `/dashboard/imports/`.

## Plantilla

- [ ] Descargar `/dashboard/imports/templates/vehicles/?format=xlsx`.
- [ ] Confirmar hojas: `datos`, `instrucciones`, `ejemplo`, `sucursales`, `valores_validos`.
- [ ] Confirmar que la hoja `datos` no contiene el vehículo de ejemplo.
- [ ] Confirmar listas desplegables de estado, sí/no y sucursal.

## Importación válida

- [ ] Completar marca, modelo, año y VIN.
- [ ] Subir el archivo y verificar que el lote quede **Validado**.
- [ ] Confirmar la importación.
- [ ] Abrir el vehículo desde el detalle del lote.
- [ ] Confirmar que la marca/modelo no se duplican por mayúsculas/minúsculas.

## Catálogo público

- [ ] Importar un vehículo Disponible con `publicar_en_catalogo=si` y comprobar que aparece en `/vehicles/`.
- [ ] Importar otro Disponible con `publicar_en_catalogo=no` y comprobar que solo aparece internamente.
- [ ] Actualizar por VIN el vehículo publicado usando `publicar_en_catalogo=no` y comprobar que desaparece del catálogo.

## Validaciones negativas

- [ ] Repetir un VIN en dos filas y comprobar que ambas quedan inválidas.
- [ ] Usar un estado desconocido y comprobar el mensaje de error.
- [ ] Usar `talvez` en una columna sí/no y comprobar el mensaje de error.
- [ ] Usar precio o kilometraje negativo y comprobar el rechazo.
- [ ] Subir una plantilla vacía y comprobar que no puede confirmarse.

## Multimedia

- [ ] Confirmar que la importación no intenta cargar imágenes o documentos.
- [ ] Subir multimedia desde `/dashboard/vehicles/<id>/` después de importar.
