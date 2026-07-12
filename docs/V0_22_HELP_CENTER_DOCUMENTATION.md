# Vinova Pro v0.22 — Ayuda interna y documentación final

## Objetivo

v0.22 incorpora una capa de ayuda operativa dentro del producto. No reemplaza permisos, procedimientos internos ni asesoría jurídica o tributaria. Su finalidad es enseñar el uso seguro de Vinova Pro desde las pantallas reales y conservar manuales versionados junto al código.

## Componentes

- App `apps/help_center/` separada de los módulos operativos.
- Centro interno en `/dashboard/help/`.
- Búsqueda por título, resumen, contenido, palabras clave y categoría.
- Acceso filtrado por `help.view`, permisos del módulo y roles específicos.
- Manuales de administrador, sucursal, vendedor, CRM, inventario, facturación, importaciones, reportes, seguridad, auditoría, privacidad, backups, API e integraciones.
- Ayuda contextual asociada a nombres de URL reales.
- Modo capacitación individual.
- Checklists con progreso privado por usuario.
- Vista imprimible para usar la opción del navegador “Guardar como PDF”.
- Auditoría del cambio de modo capacitación y del progreso de checklists.
- Copias Markdown en `docs/manuals/`.
- Administración editorial mediante Django Admin para usuarios autorizados.

## Permisos

- `help.view`: entrar al centro de ayuda y consultar contenido permitido.
- `help.manage`: administrar contenido desde el área administrativa.

`seed_roles` asigna `help.view` a los roles internos y nunca al rol `cliente`. `admin_general` y `superadmin` reciben capacidad de administración.

Un artículo puede exigir además:

- un permiso funcional, por ejemplo `invoices.view`;
- uno o varios códigos de rol, por ejemplo `auditor`;
- ambos requisitos simultáneamente.

## Contenido inicial

El comando idempotente:

```bash
python manage.py seed_help_center
```

carga o actualiza:

- 9 categorías;
- 16 artículos;
- 8 checklists operativos.

Los artículos se actualizan por `slug`. Los pasos de checklist se actualizan por checklist y orden. El comando no elimina el progreso de los usuarios.

## Ayuda contextual

El context processor identifica `request.resolver_match.view_name`. Si existe un artículo publicado asociado a esa ruta y el usuario puede verlo:

- aparece “Ayuda de esta pantalla” en la barra superior;
- con modo capacitación activo se muestra un consejo debajo del encabezado.

La ayuda contextual no concede acceso al módulo relacionado ni evita sus controles backend.

## Checklists

El progreso se registra en `UserChecklistProgress` con restricción única por usuario y paso. Un usuario no puede consultar ni modificar el progreso de otro mediante las vistas del centro.

Ejemplos incluidos:

- puesta en marcha del administrador;
- rutina diaria del vendedor;
- control diario de inventario;
- emisión segura de una factura;
- importación masiva segura;
- revisión periódica de seguridad;
- verificación de backup;
- alta segura de una integración API.

## Rutas

```text
/dashboard/help/
/dashboard/help/search/
/dashboard/help/articles/<slug>/
/dashboard/help/articles/<slug>/print/
/dashboard/help/checklists/<slug>/
/dashboard/help/checklists/items/<id>/toggle/
/dashboard/help/training-mode/
```

## Actualización desde v0.21

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose run --rm web python manage.py seed_help_center
docker compose up -d --remove-orphans
docker compose ps
```

No reemplaces `.env`, `media/` ni `private/`. No uses `docker compose down -v` en una actualización normal.
