# Vinova Pro v0.21 — API avanzada, integraciones y BI

## 1. Objetivo

v0.21 crea una frontera de integración empresarial estable sin convertir Vinova Pro en una plataforma multi-tenant. Cada instalación continúa perteneciendo a una sola empresa, con su propia base, dominio, credenciales, archivos y políticas.

La versión añade:

- API v1 explícita;
- credenciales técnicas revocables;
- alcances y permisos de usuario de servicio;
- idempotencia;
- webhooks firmados;
- reintentos y trazabilidad;
- exportación contable;
- datasets BI estables;
- documentación OpenAPI separada.

## 2. Compatibilidad

`/api/` continúa disponible para no romper consumidores internos anteriores. Las integraciones nuevas deben usar `/api/v1/`. Los modelos existentes no cambian de significado y la migración de v0.21 solo crea las tablas del módulo de integraciones.

## 3. Autenticación empresarial

Un `APIClient` representa una integración, no una persona. Cada cliente se vincula a:

- un usuario de servicio activo;
- uno o varios alcances;
- una sucursal opcional;
- una fecha de vencimiento opcional;
- IP/CIDR permitidas opcionales;
- un límite de solicitudes propio.

Formato del token:

```text
vnp_<public_id_sin_guiones>.<secreto_aleatorio>
```

El secreto se muestra una sola vez. La base guarda un digest HMAC-SHA-256 y los últimos cuatro caracteres para identificación operacional. Nunca se guarda el token completo.

La autorización requiere simultáneamente:

1. token válido, activo y no vencido;
2. IP autorizada cuando exista allowlist;
3. alcance técnico adecuado;
4. permiso funcional del usuario de servicio;
5. alcance de sucursal compatible.

Un alcance de escritura no concede por sí solo permisos de escritura al usuario asociado.

## 4. Alcances

Los alcances siguen el patrón `recurso:read` y `recurso:write`. Los más delicados están marcados para facilitar revisión visual. El alcance `*` debe reservarse para integraciones muy controladas y no reemplaza los permisos funcionales del usuario.

Inicialización:

```bash
python manage.py seed_api_scopes
```

## 5. Idempotencia

`POST /api/v1/integrations/leads/` exige:

```text
Idempotency-Key: identificador-unico-del-emisor
```

Reglas:

- repetir la misma clave con el mismo cuerpo devuelve la respuesta original;
- repetirla con un cuerpo diferente devuelve conflicto mientras la clave siga vigente;
- después del TTL la clave puede reutilizarse;
- el registro se aísla por cliente API;
- el TTL se configura con `VINOVA_IDEMPOTENCY_TTL_HOURS`;
- las claves se almacenan como hashes, no en texto claro.

La idempotencia evita leads duplicados cuando un sistema externo reintenta por timeout o pérdida de conexión.

## 6. Webhooks

Eventos implementados:

```text
lead.created
lead.updated
sale.created
sale.updated
invoice.created
invoice.updated
vehicle.created
vehicle.updated
integration.test
```

También puede suscribirse `*`. Cada evento crea una entrega por endpoint compatible y la publica en la cola Celery `webhooks`.

### Firma

Cabeceras principales:

```text
X-Vinova-Event
X-Vinova-Event-Id
X-Vinova-Timestamp
X-Vinova-Signature: v1=<hex_hmac_sha256>
```

Cadena firmada:

```text
<timestamp>.<cuerpo_json_exacto>
```

El receptor debe calcular HMAC-SHA-256 con el secreto compartido, comparar en tiempo constante y rechazar timestamps antiguos; se recomienda una tolerancia máxima de cinco minutos.

### Reintentos

- timeout por endpoint entre 2 y 30 segundos;
- máximo de reintentos configurable entre 1 y 10;
- backoff exponencial;
- estado pendiente, enviando, reintentando, entregado o fallido;
- respuesta truncada y error saneado;
- reintento manual desde el centro de integraciones.

### SSRF

Por defecto se bloquean:

- localhost;
- loopback;
- redes privadas;
- link-local;
- direcciones reservadas;
- URLs con credenciales;
- redirecciones HTTP;
- destinos que resuelvan a direcciones no públicas.

En producción mantenga `VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS=False`.

## 7. BI

Catálogo:

```text
GET /api/v1/bi/
```

Datasets:

```text
GET /api/v1/bi/sales/
GET /api/v1/bi/invoices/
GET /api/v1/bi/inventory/
GET /api/v1/bi/customers/
GET /api/v1/bi/leads/
GET /api/v1/bi/vehicles/
```

Parámetros comunes:

```text
start_date=YYYY-MM-DD
end_date=YYYY-MM-DD
updated_since=<ISO-8601>
branch=<id>
limit=1..5000
offset=0..
output=json|csv
```

Las credenciales ligadas a sucursal ignoran cualquier intento de ampliar el alcance. Los datasets `customers` y `leads` omiten datos de contacto, documentos personales, mensajes y notas internas.

### Power BI

Se puede utilizar el conector Web de Power BI con el endpoint JSON, agregando la cabecera `Authorization: Bearer ...`. Para actualización incremental use `updated_since`, `limit` y `offset`. No incruste el token en la URL ni en un archivo compartido.

Vinova Pro queda preparado para BI, pero no depende de Power BI.

## 8. Exportación contable

```text
GET /api/v1/integrations/accounting/export/?output=csv
```

Admite los mismos filtros de ventana y paginación. Puede incluir documento tributario, autorización y clave de acceso; por ello exige alcance específico y permisos de facturación/reportes. No equivale a una integración oficial completa con el SRI.

## 9. Logs

`IntegrationLog` registra:

- dirección;
- categoría y acción;
- cliente, usuario y sucursal;
- request ID;
- endpoint y método;
- estado HTTP y duración;
- hash del payload;
- hash de clave idempotente;
- error saneado y metadatos mínimos.

No guarda tokens, secretos, cookies ni cuerpos completos de solicitudes.

## 10. Celery

El Worker debe consumir:

```text
default,backups,webhooks
```

Diagnóstico:

```bash
docker compose exec celery_worker celery -A config inspect ping
docker compose exec celery_worker celery -A config inspect registered
docker compose exec web python manage.py check_celery
```

v0.21 corrige la lectura de tareas anotadas por Celery 5.6, por ejemplo:

```text
apps.continuity.tasks.run_backup_task [rate_limit=2/h]
```

La anotación ya no produce un falso “tarea ausente”.

## 11. Migración y arranque local

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose up -d --remove-orphans
docker compose ps
```

No use `docker compose down -v` en una actualización normal.
