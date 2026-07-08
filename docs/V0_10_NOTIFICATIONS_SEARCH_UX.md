# Vinova Pro v0.10 — Notificaciones internas y búsquedas en selects

## Objetivo

Esta versión agrega mensajería interna trazable y mejora la experiencia de formularios con selects grandes. La prioridad es que personal no técnico pueda operar el sistema desde la web sin editar archivos, rutas del proyecto, IDs de base de datos ni enlaces manuales.

## Rutas internas

- `/dashboard/notifications/` — bandeja del usuario.
- `/dashboard/notifications/sent/` — mensajes enviados.
- `/dashboard/notifications/compose/` — enviar notificación.
- `/dashboard/notifications/templates/` — plantillas reutilizables.
- `/dashboard/lookups/<recurso>/` — endpoints JSON para búsquedas dinámicas internas.

## API REST

- `/api/notification-messages/`
- `/api/notification-recipients/`
- `/api/notification-templates/`
- `/api/notification-messages/metrics/`

## Búsquedas dinámicas y selects grandes

Los formularios críticos ahora incluyen una mejora progresiva para buscar dentro de selects:

- clientes;
- usuarios;
- vehículos;
- sucursales;
- artículos de inventario;
- ventas;
- documentos;
- plantillas.

Si JavaScript está desactivado, los formularios siguen funcionando como selects normales de Django.

## Permisos nuevos

- `notifications.view`
- `notifications.send`
- `notifications.manage_templates`

## Seguridad y trazabilidad

- Las notificaciones requieren usuario autenticado.
- El acceso a bandeja, envío y plantillas está controlado por permisos.
- Cada envío registra remitente, destinatarios, fecha, prioridad y relaciones comerciales.
- La lectura se registra por destinatario.
- Archivado de mensajes y plantillas se audita.

## Comando demo

```bash
python manage.py seed_demo_notifications
```

## Validaciones realizadas

- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `pytest`
