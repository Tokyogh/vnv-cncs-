# v0.16 — Auditoría avanzada, trazabilidad y ciberseguridad

## Objetivo

Responder con evidencia a preguntas como:

> ¿Quién cambió el precio de un vehículo, desde qué usuario y sucursal, a qué hora, desde qué IP y cuáles fueron los valores antes y después?

## Componentes

### `AuditLog`

Registro append-only a nivel de aplicación con:

- `event_id` UUID público;
- `occurred_at`;
- snapshot de usuario y roles;
- sucursal y cliente relacionados;
- categoría, severidad y resultado;
- contexto HTTP;
- before/after/metadata saneados;
- `previous_hash` y `entry_hash`.

### `SecurityAlert`

Gestión separada del evento original. Permite revisar y cerrar incidentes sin modificar el registro de auditoría.

### Contexto por request

`AuditRequestMiddleware` asigna un request ID y conserva IP, user agent, método, ruta y sucursal durante la petición. Los servicios existentes siguen usando `audit_log()` y reciben el contexto automáticamente.

### Autenticación

Se registran señales de:

- login correcto;
- login fallido;
- logout.

### Integridad

`verify_audit_chain()` recalcula el hash de cada evento. Para revisión global también valida el enlace continuo entre eventos.

Comando:

```bash
python manage.py verify_audit_integrity
```

El comando termina con error si encuentra inconsistencias, por lo que puede integrarse en monitoreo o tareas programadas.

## Alcance por sucursal

- Superadmin y roles con `audit.view` global ven todos los eventos.
- Un permiso de auditoría ligado únicamente a sucursales limita eventos y alertas a esas sucursales, más los eventos propios del usuario.
- El dashboard de auditor usa el mismo alcance.

## Exportaciones

CSV y XLSX hasta 10.000 filas por solicitud, aplicando los filtros activos y el alcance del usuario. La exportación también genera un evento de auditoría.

## Migraciones seguras

Las migraciones se dividen en etapas:

1. agregan campos nuevos como temporales/nullable;
2. generan códigos internos y hashes para registros históricos;
3. aplican restricciones únicas y no nulas.

Esto evita que varias filas antiguas reciban el mismo valor por defecto.

## Código interno de vehículos

El código automático inspirado en Vinova Lite es una referencia interna, no un VIN legal:

```text
VIN-MARCA-MODELO-AÑO
VIN-MARCA-MODELO-AÑO-02
```

El VIN real permanece opcional y único.

## Limitaciones conscientes

- La cadena SHA-256 no sustituye controles de acceso de base de datos, backups inmutables ni SIEM.
- La concurrencia extrema debe reforzarse en producción con controles de PostgreSQL y monitoreo.
- No se almacena el contenido de contraseñas, tokens o secretos.
- No se afirma cumplimiento legal automático; la empresa debe definir retención y acceso según sus políticas.
