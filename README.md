# Vinova Pro v0.17 — CRM, leads y analítica comercial

Vinova Pro es una plataforma empresarial modular para gestión automotriz. Esta entrega incluye todos los módulos anteriores y agrega captación pública de leads, pipeline comercial, seguimiento, test drives, conversión a clientes/cotizaciones y analítica preparada para BI.

## Versión actual

`v0.17_crm_leads_analytics_comercial`

Base utilizada: `v0.16_auditoria_avanzada_trazabilidad_ciberseguridad`.

## Módulos nuevos

### CRM y leads

- Leads desde el catálogo público y solicitudes generales.
- Tipos de solicitud: información, cotización, test drive, financiamiento y otras.
- Pipeline: Nuevo, Contactado, Interesado, Cotización enviada, Test drive, Negociación, Ganado y Perdido.
- Prioridad, puntaje automático, origen, ciudad, provincia, presupuesto y compra estimada.
- Asignación por sucursal y asesor.
- Seguimientos, llamadas, correos, WhatsApp, visitas, notas y resultados.
- Motivo obligatorio al marcar un lead como perdido.
- Conversión controlada a cliente.
- Creación de cotización desde el lead.
- Agenda de test drive con vehículo, sucursal, asesor y horario.
- Exportación CSV/XLSX.
- API REST con alcance por rol y sucursal.

### Captación pública

- Formulario general: `/leads/request/`.
- Formulario asociado a vehículo: `/leads/request/vehicle/<id>/`.
- Consentimiento de tratamiento de datos obligatorio.
- Protección básica contra bots mediante campo honeypot.
- El cliente no ve usuarios, roles, inventario, auditoría ni datos internos.
- IP y sesión se almacenan como hashes SHA-256, no como valores originales.

### Analítica comercial

- Embudo comercial.
- Conversión total y tasa de cierre.
- Cotizaciones y test drives.
- Seguimientos vencidos.
- Interacciones del catálogo y fichas de vehículos.
- Vehículos con mayor interés.
- Demanda por ciudad y provincia.
- Rendimiento por origen y asesor.
- Perfiles ejecutivos de clientes y vendedores.
- Dataset Excel con hojas separadas para leads, embudo, vehículos, ciudades, orígenes y asesores.
- Endpoints preparados para BI.

## Código interno de vehículos

Se conserva la mejora de v0.16:

- El código interno Vinova se genera automáticamente, por ejemplo `VIN-FOTON-TUNLAND-G7-2026`.
- El VIN real del fabricante continúa siendo opcional y no se inventa.
- El código interno se usa para búsquedas, importaciones, leads, ventas, documentos y trazabilidad.

## Permisos nuevos

- `leads.view`
- `leads.manage`
- `leads.assign`
- `leads.export`
- `analytics.view`
- `analytics.export`

Los vendedores reciben acceso a sus leads y los no asignados de su sucursal. Administradores y gerencia comercial tienen alcance ampliado. Auditoría conserva lectura y exportación. Marketing obtiene analítica agregada, no gestión de contactos.

## Rutas principales

### Públicas

- `/leads/request/`
- `/leads/request/vehicle/<id>/`
- `/vehicles/`

### CRM interno

- `/dashboard/leads/`
- `/dashboard/leads/pipeline/`
- `/dashboard/leads/new/`
- `/dashboard/leads/<id>/`

### Analítica y perfiles

- `/dashboard/analytics/`
- `/dashboard/analytics/export/`
- `/dashboard/customers/<id>/profile/`
- `/dashboard/users/<id>/profile/`

### API

- `/api/leads/`
- `/api/lead-activities/`
- `/api/test-drives/`
- `/api/vehicle-interactions/`
- `/api/commercial-analytics/summary/`
- `/api/commercial-analytics/leads-dataset/`

## Aplicación local con Docker

Copia y reemplaza los archivos dentro de tu proyecto principal, conservando `.env`, `media/`, `private/` y los datos locales.

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose up
```

Opcional para datos de demostración:

```bash
docker compose run --rm web python manage.py seed_demo_leads
```

No uses `docker compose down -v`, porque elimina la base y los volúmenes.

## Verificación

```bash
docker compose run --rm web python manage.py check
docker compose run --rm web python manage.py makemigrations --check --dry-run
docker compose run --rm web pytest -q
docker compose run --rm web python manage.py verify_audit_integrity
```

## Validación realizada

- `python manage.py check`: correcto.
- `makemigrations --check --dry-run`: sin cambios pendientes.
- Suite completa: `85 passed`.
- Formulario público, pipeline, asignación, cambio de estado, test drive, conversión a cliente, cotización, perfiles, exportación y API probados.
- Migración desde v0.16 comprobada sin pérdida de vehículos, usuarios ni auditorías existentes.

Queda pendiente la prueba visual y operativa en Docker Desktop/Windows del usuario.

## Commit sugerido

```bash
git add .
git commit -m "feat(crm): agregar leads pipeline y analitica comercial v0.17"
```
