# Checklist de validación — v0.17 CRM y analítica

## Instalación

- [ ] Ejecutar `docker compose down`.
- [ ] Copiar y reemplazar archivos conservando `.env`, `media/` y `private/`.
- [ ] Ejecutar `docker compose build`.
- [ ] Ejecutar `python manage.py migrate`.
- [ ] Ejecutar `python manage.py seed_roles`.
- [ ] Levantar con `docker compose up`.

## Captación pública

- [ ] Abrir `/vehicles/`.
- [ ] Pulsar “Solicitar información”.
- [ ] Confirmar que el vehículo aparece seleccionado.
- [ ] Enviar una solicitud con consentimiento.
- [ ] Confirmar pantalla de éxito y código del lead.
- [ ] Verificar que no se muestran datos internos.

## CRM

- [ ] Abrir `/dashboard/leads/`.
- [ ] Revisar filtros y métricas.
- [ ] Abrir `/dashboard/leads/pipeline/`.
- [ ] Asignar sucursal y asesor.
- [ ] Registrar una llamada o seguimiento.
- [ ] Cambiar de etapa.
- [ ] Comprobar que “Perdido” exige motivo.
- [ ] Agendar un test drive.
- [ ] Convertir el lead en cliente.
- [ ] Crear una cotización.
- [ ] Exportar Excel.

## Analítica

- [ ] Abrir `/dashboard/analytics/`.
- [ ] Probar fechas, sucursal, asesor y origen.
- [ ] Revisar embudo, ciudades, vehículos y asesores.
- [ ] Descargar dataset BI.
- [ ] Abrir perfil ejecutivo de cliente.
- [ ] Abrir perfil comercial de vendedor.

## Seguridad y permisos

- [ ] Cliente común no accede a `/dashboard/leads/`.
- [ ] Vendedor solo observa su alcance.
- [ ] Usuario sin `leads.assign` no reasigna.
- [ ] Usuario sin `leads.export` no exporta.
- [ ] Usuario sin `analytics.export` no descarga BI.
- [ ] Confirmar que IP y sesión públicas se guardan como hashes.

## Calidad

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
pytest -q
python manage.py verify_audit_integrity
```
