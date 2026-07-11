# Vinova Pro v0.16 — Auditoría avanzada, trazabilidad y ciberseguridad

Vinova Pro es una plataforma empresarial modular para gestión automotriz. Esta entrega incluye todos los módulos anteriores y agrega auditoría avanzada sin convertir el sistema en multi-tenant.

## Versión actual

`v0.16_auditoria_avanzada_trazabilidad_ciberseguridad`

Base utilizada: `v0.15.2_vehicle_import_flow_hotfix`.

## Corrección incorporada desde Vinova Lite

Vinova Lite genera una referencia de catálogo con formato `VIN-MARCA-MODELO-AÑO`. En Vinova Pro se implementó correctamente como **código interno Vinova**, separado del VIN real del fabricante:

- `internal_code` se genera automáticamente al crear o importar un vehículo.
- Ejemplo: `VIN-FOTON-TUNLAND-G7-2026`.
- Si se repite marca, modelo y año, se agrega un consecutivo: `...-02`, `...-03`.
- El código queda estable para trazabilidad.
- El VIN real/número de chasis es opcional, único cuando existe y nunca se inventa.
- La importación de vehículos ya no exige VIN.
- `codigo_interno` solo se utiliza para actualizar una unidad existente; para vehículos nuevos debe quedar vacío.
- Búsquedas, ventas, documentos, facturas, reportes y API incluyen el código interno.

## Módulo v0.16

### Registro avanzado

Cada evento puede registrar:

- usuario y nombre conservado al momento de la acción;
- roles activos y sucursal asociada;
- acción, categoría, severidad y resultado;
- modelo e ID del objeto afectado;
- datos anteriores y nuevos;
- cliente relacionado cuando aplica;
- IP, user agent, método HTTP y ruta;
- request ID único;
- metadatos operativos;
- indicador de información sensible;
- fecha exacta del evento.

### Integridad SHA-256

Los eventos forman una cadena criptográfica:

- cada registro guarda su propio hash;
- cada registro referencia el hash anterior;
- la pantalla y el comando de integridad detectan modificaciones o rupturas;
- las migraciones convierten los eventos históricos sin perderlos.

La cadena complementa los backups, permisos de PostgreSQL y monitoreo. No reemplaza esos controles.

### Alertas de seguridad

Se generan alertas para eventos como:

- accesos denegados;
- intentos de inicio de sesión fallidos;
- errores críticos internos;
- cambios administrativos de contraseña;
- activación o desactivación de usuarios.

Las alertas pueden quedar abiertas, en revisión, resueltas o marcadas como falso positivo. Solo usuarios con `audit.manage_alerts` pueden cerrarlas.

### Protección de información

- Contraseñas, tokens, secretos, claves privadas y campos equivalentes se redactan como `[REDACTADO]`.
- Las descargas de documentos privados quedan marcadas como eventos sensibles.
- La API de auditoría es de solo lectura.
- La administración Django no permite crear, editar ni eliminar eventos de auditoría.
- La IP de `X-Forwarded-For` solo se acepta cuando `VINOVA_TRUST_PROXY_HEADERS=True` y la infraestructura controla ese encabezado.

## Permisos

- `audit.view`: consultar auditoría y alertas.
- `audit.export`: exportar CSV/Excel.
- `audit.manage_alerts`: revisar y cerrar alertas.

El rol Auditor recibe lectura y exportación. El Administrador general y Superadmin reciben también gestión de alertas.

## Rutas nuevas

- `/dashboard/audit/` — registro, métricas y filtros.
- `/dashboard/audit/<event_uuid>/` — detalle completo.
- `/dashboard/audit/export/?format=csv` — exportación CSV.
- `/dashboard/audit/export/?format=xlsx` — exportación Excel.
- `/dashboard/audit/integrity/` — verificación criptográfica.
- `/dashboard/audit/alerts/` — alertas de seguridad.
- `/dashboard/audit/alerts/<alert_uuid>/` — revisión de alerta.

### API de solo lectura

- `/api/audit-logs/`
- `/api/audit-logs/<event_uuid>/`
- `/api/security-alerts/`
- `/api/security-alerts/<alert_uuid>/`

## Aplicación local con Docker

Copia y reemplaza los archivos dentro de tu proyecto principal, conservando tu `.env`, archivos privados y datos locales. Luego ejecuta:

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose up
```

No uses `docker compose down -v`, porque elimina la base y los volúmenes.

## Verificación

```bash
docker compose run --rm web python manage.py check
docker compose run --rm web python manage.py makemigrations --check --dry-run
docker compose run --rm web pytest -q
docker compose run --rm web python manage.py verify_audit_integrity
```

## Validación realizada en esta entrega

- `python manage.py check`: correcto.
- `makemigrations --check --dry-run`: sin cambios pendientes.
- Suite completa: `78 passed`.
- Migración simulada desde v0.15.2 con vehículos y auditorías existentes: correcta.
- Los vehículos históricos reciben códigos internos únicos.
- Los logs históricos conservan sus datos y reciben UUID, fecha e integridad SHA-256.

Queda pendiente la prueba visual y operativa en Docker Desktop/Windows del usuario.

## Commit sugerido

```bash
git add .
git commit -m "feat(audit): agregar auditoria avanzada trazabilidad y alertas v0.16"
```
