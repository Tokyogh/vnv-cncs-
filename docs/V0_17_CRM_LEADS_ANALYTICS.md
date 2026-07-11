# v0.17 — CRM, leads y analítica comercial

## Objetivo

Convertir la experiencia pública del catálogo en un flujo comercial real, trazable y medible. Una solicitud deja de ser un mensaje aislado y pasa a ser un lead con responsable, etapa, seguimiento, actividad y conversión.

## Modelos

### Lead

Conserva:

- código automático y UUID público;
- tipo de solicitud;
- estado y prioridad;
- origen y campaña;
- contacto y ubicación;
- vehículo o interés general;
- presupuesto y compra estimada;
- sucursal y asesor;
- cliente y operación comercial vinculados;
- puntaje automático;
- consentimiento;
- próximo seguimiento y cierre.

### LeadActivity

Registra llamadas, notas, correos, WhatsApp, visitas, asignaciones, cambios de estado, cotizaciones, test drives y conversiones.

### TestDrive

Registra vehículo, sucursal, asesor, inicio, fin, estado y resultado.

### VehicleInteraction

Registra eventos de ficha, clic comercial y solicitud. No guarda la IP original: utiliza hashes SHA-256 para análisis y prevención básica de duplicados sin exponer el dato directamente.

## Reglas de negocio

- Un lead necesita al menos correo, teléfono o WhatsApp.
- El motivo es obligatorio al marcar como perdido.
- El estado ganado o perdido cierra el lead y elimina seguimientos pendientes.
- Una cotización creada desde CRM convierte o reutiliza el cliente y vincula la operación.
- Un test drive actualiza el pipeline y programa el seguimiento.
- El alcance se filtra según rol, asesor y sucursal.
- La API no sustituye los servicios de negocio para cambios delicados.

## Analítica

El dashboard consolida:

- volumen por etapa;
- conversión y cierre;
- seguimientos vencidos;
- interés por vehículo;
- demanda geográfica;
- origen de leads;
- rendimiento por asesor;
- interacciones del catálogo.

El Excel BI evita campos sensibles innecesarios y usa nombres de columnas estables para facilitar Power BI u otras herramientas.

## Integraciones

- Catálogo público → Lead.
- Lead → Cliente.
- Lead → Interés vehicular.
- Lead → Test drive.
- Lead → Cotización/Venta.
- Lead y catálogo → Analítica.
- Acciones CRM → Auditoría.

## Rutas

```text
/leads/request/
/leads/request/vehicle/<id>/
/dashboard/leads/
/dashboard/leads/pipeline/
/dashboard/analytics/
/dashboard/customers/<id>/profile/
/dashboard/users/<id>/profile/
```

## Comando demo

```bash
python manage.py seed_demo_leads
```

Requiere que existan sucursales. Es recomendable ejecutar antes `seed_demo_organization` y `seed_demo_vehicles`.
