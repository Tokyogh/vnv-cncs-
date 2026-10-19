# VINOVA PRO 2.0.0

VINOVA PRO es una plataforma monocompañía para la operación integral de una
empresa automotriz con múltiples sucursales. Conecta catálogo público, CRM,
clientes, vehículos, inventario, ventas, facturación, postventa, documentos,
notificaciones, analítica, privacidad, auditoría, integraciones y continuidad.

El portal cliente evolucionó desde VINOVA LITE. LITE permanece en
`web_carros/` como referencia funcional y visual de solo lectura; PRO conserva
su experiencia donde corresponde, pero usa modelos, servicios, permisos,
ownership y controles de seguridad empresariales propios.

## Estado

- Versión declarada: `2.0.0`.
- Arquitectura: Django monolítico modular, monocompañía y multisucursal.
- Roles canónicos: 13; permisos: 63.
- Apps de producto: 27; modelos propios inventariados: 85.
- Postventa: módulo opcional, deshabilitado por defecto.
- SRI, recordatorios automáticos de mantenimiento e importación histórica LITE:
  fuera del alcance actual.
- Estado de release: **no declarado production ready**. Faltan staging/TLS,
  proveedores reales, restore medido, antivirus/CDR, revisión legal y beta
  humana.

El estado demostrado y sus límites están en
[`docs/ESTADO_ACTUAL.md`](docs/ESTADO_ACTUAL.md).

## Capacidades

- autenticación por usuario/correo, recuperación, sesiones, 2FA y contraseñas;
- empresa, sucursales/instituciones públicas con foto/website, mapa consentido y configuración visual;
- RBAC global o por sucursal, vigencia temporal y auditoría;
- expediente cliente y portal privado con ownership;
- catálogo/gestión de vehículos, multimedia, códigos y garaje;
- inventario por sucursal, movimientos, transferencias, mínimos y catálogo público de repuestos;
- CRM/leads, cotizaciones, reservas, ventas, pagos y facturación interna;
- postventa manual bajo feature flag;
- documentos privados, manuales, notificaciones y campañas;
- reportes, BI, privacidad, continuidad, QA e integraciones API/webhook.

El inventario completo está en
[`docs/FUNCIONALIDADES.md`](docs/FUNCIONALIDADES.md).

## Tecnologías verificadas

| Capa | Tecnología |
|---|---|
| runtime | Python 3.12, Django 5.2 |
| API | Django REST Framework 3.17.2, django-filter, drf-spectacular |
| datos | PostgreSQL 16; SQLite solo para pruebas rápidas |
| colas/cache | Redis 7 y Celery 5 |
| web | Gunicorn, Nginx, templates Django, HTMX/Alpine y assets locales |
| archivos | storage local privado, S3-compatible y Cloudinary opcionales |
| mapas | MapLibre con tiles MapTiler y fallback seguro |
| QA | Pytest, Playwright, Ruff y runner propio |
| operación | Docker Compose, healthchecks, backups y deployment smoke |

Los rangos mantenidos están en `requirements/*.txt`; el build productivo consume
`requirements/production.lock`, con versiones y hashes. Las imágenes externas se
fijan por digest en `Dockerfile` y `docker-compose*.yml`.

## Arquitectura

Las vistas autorizan y delegan; formularios/serializadores validan; selectores
aplican alcance; servicios concentran mutaciones transaccionales; modelos y
constraints preservan integridad. La API añade scopes, sucursal, vigencia,
allowlist IP y throttling sobre los permisos de un usuario de servicio.

```text
Navegador / API / tarea
        ↓
middleware + autenticación + feature flags
        ↓
permiso + vigencia + sucursal/ownership
        ↓
formulario/serializer → servicio → transacción/constraints
        ↓
auditoría + notificación/webhook cuando corresponde
```

Véase [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) y
[`docs/BASE_DATOS.md`](docs/BASE_DATOS.md).

## Organización

```text
apps/          dominios Django, APIs y pruebas
config/        settings, URLs, WSGI/ASGI y Gunicorn
templates/     interfaz pública, interna y portal
static/        CSS, JS e imágenes versionadas
requirements/ rangos base/local y lock productivo con hashes
scripts/       QA, backups, release, staging y operación
docker/        entrypoint, Nginx y runtime QA
docs/          documentación técnica, manuales e históricos
web_carros/    referencia VINOVA LITE de solo lectura
```

## Desarrollo local

Requisitos: Docker Desktop/Engine con Compose. Copie el ejemplo y configure
valores locales; nunca versione `.env`.

```bash
cp .env.example .env
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose run --rm web python manage.py seed_help_center
docker compose run --rm web python manage.py createsuperuser
docker compose up -d
```

Aplicación: `http://localhost:8000`. Mailpit local: `http://localhost:8025`.
Detalle en [`docs/INSTALACION.md`](docs/INSTALACION.md).

## Variables de entorno

Los contratos sin valores reales están en `.env.example`,
`.env.staging.example` y `.env.production.example`. Cubren identidad/hosts,
datos/colas, correo/observabilidad, archivos, integraciones, mapas, módulos y QA.

`SECRET_KEY` y `VINOVA_API_TOKEN_PEPPER` deben ser secretos distintos. No use
valores de ejemplo en staging o producción. Véase
[`docs/CONFIGURACION.md`](docs/CONFIGURACION.md).

## Roles y sucursales

`seed_roles` crea 13 roles y 63 permisos. Una asignación puede ser global o de
sucursal y tener inicio, expiración o revocación. El acceso requiere permiso y
scope; el portal añade ownership por `Customer.account`.

Consulte [`docs/ROLES_PERMISOS.md`](docs/ROLES_PERMISOS.md) y la
[matriz auditada](docs/auditoria-integral/04-matriz-rbac.md).

## Seguridad

PRO aplica CSRF, autoescape, CSP con nonce, cookies `__Host-`, rotación y
revocación de sesiones, rate limits, RBAC, ownership, acceso Staff adaptativo,
consentimiento previo, storage privado, límites ZIP/import/archive, protección
SSRF con destino DNS fijado, transacciones, logs redactados y auditoría
encadenada. La política Staff se entrega en modo `off` y no debe activarse en
`enforce` sin redes, aprobadores, 2FA y recuperación probados.

La trazabilidad ASVS 5.0, el modelo CIA/STRIDE, privacidad, cookies, cadena de
suministro y riesgos residuales están indexados en la
[documentación de seguridad avanzada](docs/seguridad-avanzada/ESTADO_ACTIVO.md).
Son controles probados localmente, no una afirmación de seguridad absoluta ni
de cumplimiento legal definitivo.

Hallazgos y riesgos: [auditoría B5](docs/auditoria-integral/05-ciberseguridad.md).

## Testing y calidad

```powershell
$env:DJANGO_SETTINGS_MODULE='config.settings.test'
$env:VINOVA_QA_IGNORE_PROJECT_ENV='1'
python manage.py check
python manage.py makemigrations --check --dry-run
python -m ruff check .
python scripts/audit_bilingual_documentation.py --strict
python -m pytest -q
```

Perfiles Docker/Playwright y gates PostgreSQL: [`docs/TESTING.md`](docs/TESTING.md).
Los resultados históricos no sustituyen una ejecución sobre el candidato.
Las pruebas humanas se preparan con el [índice maestro de testeo beta](docs/testeo-beta/testeo-indice-maestro.md); las guías no contienen resultados ficticios.
Las pantallas, datos derivados y controles F17 están trazados en los
[mapas funcionales](docs/mapas-funcionales/README.md), generados con Chromium y datos sintéticos.

## Despliegue, backups y recuperación

Producción publica únicamente Nginx; web, PostgreSQL, Redis, worker y beat
permanecen en red interna. El build usa el lock con hashes y las imágenes
externas fijadas por digest. Antes de desplegar se exige backup verificado,
migrations/checks, SBOM/escaneo del candidato, smoke, TLS real y rollback.

- [Producción](docs/PRODUCCION.md)
- [Backups](docs/BACKUPS.md)
- [Recuperación](docs/EMERGENCY_RECOVERY.md)
- [Operación](docs/OPERACION.md)

No ejecute `docker compose down -v` durante una actualización ni incluya
credenciales, certificados, media, storage privado o backups reales en Git.

## Documentación

El índice canónico está en [`docs/README.md`](docs/README.md) y la comparación
LITE→PRO en [`docs/PARIDAD_LITE_PRO.md`](docs/PARIDAD_LITE_PRO.md). Los
directorios `docs/integracion-lite-pro/` y `docs/vinova-redesign/` son
históricos necesarios y no representan el checkpoint actual.
