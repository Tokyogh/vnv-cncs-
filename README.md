# VINOVA PRO

Plataforma empresarial para administrar la operación comercial y operativa de
una empresa automotriz con múltiples sucursales. VINOVA PRO integra portal
público, portal cliente, CRM, vehículos, inventario, ventas, facturación
interna, documentos, analítica, privacidad, auditoría e integraciones sobre una
arquitectura Django modular.

> **Estado:** candidato apto para beta controlada según la evidencia local F16
> a F21. No está declarado `PRODUCTION READY`; staging, TLS, proveedores,
> restauración real, revisión jurídica y beta humana siguen siendo gates
> externos.

## Identidad del repositorio

| Elemento | Valor |
|---|---|
| Producto | VINOVA PRO `2.0.0` |
| Modelo operativo | Monocompañía con alcance por sucursal |
| Repositorio | Desarrollo e integración |
| Rama activa | [`integration/lite-pro`](https://github.com/Tokyogh/vnv-cncs-/tree/integration/lite-pro) |
| Rama de presentación | `main` |
| Remoto | [`Tokyogh/vnv-cncs-`](https://github.com/Tokyogh/vnv-cncs-) |
| Estado funcional | Implementado y probado localmente; beta humana pendiente |

La implementación vigente vive en `integration/lite-pro`. `main` funciona como
superficie de presentación y no debe interpretarse como evidencia de que los
gates de producción fueron aprobados.

VINOVA PRO evolucionó desde VINOVA LITE. En este repositorio, `web_carros/`
conserva LITE únicamente como referencia funcional y visual de solo lectura;
no forma parte de nuevos commits ni publicaciones. PRO reutiliza la experiencia
válida donde corresponde, pero aplica modelos, servicios, permisos, ownership,
transacciones y controles propios.

## Estado verificable

Inventario del runtime de la rama activa al 4 de noviembre de 2026:

| Métrica | Resultado |
|---|---:|
| Apps de producto | 29 |
| Modelos propios cargados por Django | 101 |
| Patrones URL resueltos | 1.444 |
| Roles canónicos | 13 |
| Permisos sembrados | 75 |
| Migraciones numeradas | 72 |

Los documentos anteriores a F17 pueden conservar cifras menores. El inventario
de esta página fue recalculado contra el runtime actual; no representa una
certificación externa.

## Capacidades principales

| Dominio | Capacidades implementadas | Condición o límite |
|---|---|---|
| Cuentas | Login por usuario/correo, recuperación, perfil, avatar, sesiones, 2FA/TOTP y verificación de correo/teléfono | 2FA no se fuerza globalmente; entrega real exige proveedores configurados |
| Empresa y sucursales | Perfil, branding, datos de contacto, sedes, horarios, servicios, foto, website, coordenadas y publicación | Multimedia y mapas dependen del storage/proveedor configurado |
| RBAC | Roles múltiples, permisos por código, alcance global o por sucursal, vigencia y revocación | El acceso efectivo combina cuenta, rol, permiso, vigencia y scope |
| Clientes y portal | Expediente, ownership, perfil, preferencias, garaje, documentos, facturas y notificaciones | Los recursos privados se filtran por `Customer.account` |
| Vehículos | Marcas/modelos, CRUD, publicación, galería, recursos, especificaciones, favoritos y códigos de vinculación | Identificadores sensibles requieren controles reforzados |
| Inventario | Categorías, artículos, stock por sede, mínimos, movimientos, transferencias y catálogo público acotado | El catálogo público no expone costos, cantidades ni movimientos |
| CRM | Captación limitada, pipeline, asignación, actividades, test drive, conversión y exportación | Formularios públicos mantienen rate limiting y validación backend |
| Agendamiento | Descubrimiento público, continuidad tras autenticación, disponibilidad, solicitud, contacto humano, confirmación y reprogramación | Solicitar no reserva capacidad; la confirmación Staff la revalida transaccionalmente |
| Ventas | Cotizaciones, reservas, ventas, líneas, pagos, estados, anulaciones y aprobaciones | Las reglas financieras ambiguas requieren decisión empresarial |
| Facturación y SRI | Documento comercial interno único por venta; SRI opcional separado con XML/XSD, firma, SOAP, estados, artefactos privados y RIDE en QA | Proveedores OFF y producción bloqueada; exige validación tributaria externa |
| Postventa | Órdenes, líneas, estados e historial | Módulo opcional, `OFF` por defecto |
| Documentos | Biblioteca, documentos privados, cuarentena opt-in, integridad, ClamAV loopback opcional y descargas auditadas | ClamAV real fue validado en QA aislado; CDR homologado sigue ausente y falla cerrado cuando se exige |
| Notificaciones | Bandeja, plantillas, preferencias, campañas y entregas externas idempotentes con callbacks HMAC | SMTP local fue aceptado por Mailpit; WhatsApp conserva contrato y simulador, sin proveedor real |
| Onboarding y finanzas | Checklist calculado por sucursal y simulador francés en `Decimal` enlazado al CRM | La simulación no persiste ni representa aprobación o una oferta contractual |
| Inteligencia de inventario | Antigüedad, baja rotación y margen potencial de repuestos desde datos registrados | No inventa coste vehicular ni consulta precios de mercado |
| Importaciones | CSV/XLSX, plantillas, prevalidación, revalidación y confirmación | No autoriza importaciones históricas de LITE |
| Reportes y BI | Reportes operativos, exportaciones y datasets comerciales versionados | Los datasets de clientes/leads omiten datos personales directos |
| Privacidad | Consentimiento granular, solicitudes, exportación, retención y anonimización | Textos legales son borradores pendientes de revisión jurídica |
| Auditoría | Eventos, redacción, filtros, exportación, alertas e integridad encadenada | Un sink externo e inmutable sigue recomendado |
| Aprobaciones críticas | Políticas, contenido íntegro, quorum independiente, caducidad, revalidación y ejecución idempotente | Staff Access global exige doble autorización; otras operaciones requieren política empresarial explícita |
| API e integraciones | OpenAPI, clientes técnicos, scopes, idempotencia, webhooks HMAC y logs | Proveedores, TLS y egreso deben validarse en infraestructura candidata |
| Continuidad y QA | Backups, verificación, restore drills, runner aislado y perfiles `quick/full/release` | Restore y capacidad reales siguen siendo gates externos |
| Ayuda | Artículos, checklists, contexto por ruta, publicación y versionado | La gestión requiere `help.manage`; `is_staff` no basta |

El inventario ampliado está en
[`docs/FUNCIONALIDADES.md`](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/FUNCIONALIDADES.md).

## Arquitectura

VINOVA PRO es un monolito modular Django. Las fronteras de dominio viven en
`apps/`; la seguridad no depende de ocultar botones ni de confiar en IDs
proporcionados por el cliente.

```mermaid
flowchart TB
    Public[Portal público] --> Edge[Nginx / TLS]
    Customer[Portal cliente] --> Edge
    Staff[Panel interno] --> Edge
    External[Sistemas externos] --> Edge

    Edge --> Django[Django + DRF]
    Django --> Auth[Autenticación, RBAC, sucursal y ownership]
    Auth --> Domain[Servicios y selectores de dominio]
    Domain --> PostgreSQL[(PostgreSQL 16)]
    Domain --> Redis[(Redis 7)]
    Redis --> Celery[Celery Worker / Beat]
    Domain --> Private[Storage privado local o S3-compatible]
    Domain --> Media[Media local o Cloudinary]
    Celery --> Providers[Correo, webhooks y observabilidad opcionales]
```

Flujo interno recomendado:

```text
URL / API / tarea
  → middleware y feature flags
  → autenticación + permiso + vigencia + sucursal/ownership
  → formulario o serializer
  → selector / servicio transaccional
  → modelos, constraints y persistencia
  → auditoría y efectos secundarios acotados
```

Responsabilidades por capa:

- `views.py` y `api/views.py`: frontera HTTP, método, autenticación y permiso;
- `forms.py` y serializers: tipos, formatos, relaciones y choices autorizadas;
- `selectors.py`: lecturas filtradas por sucursal, ownership y estado;
- `services.py`: mutaciones, transacciones, locks, idempotencia y auditoría;
- `models.py`: relaciones, constraints y estado persistente;
- `tasks.py`: trabajo asíncrono idempotente y acotado.

Detalles: [arquitectura](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/ARQUITECTURA.md)
y [base de datos](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/BASE_DATOS.md).

## Flujos funcionales

### Comercial

```text
Catálogo público → Lead → Actividad/Test drive → Cliente
                 → Cotización/Reserva → Venta → Pago/Factura interna
                 → Documento/Notificación → Analítica
```

### Vinculación de vehículos

El personal autorizado emite un código protegido y temporal. El cliente lo
canjea desde su portal; el servicio valida formato, vigencia, unicidad,
ownership e idempotencia antes de vincular el vehículo. El canje no solicita ni
inventa kilometraje.

### Inventario

Las existencias pertenecen a una sucursal. Entradas, salidas, ajustes y
transferencias se ejecutan mediante servicios; los catálogos públicos usan una
proyección separada y cualitativa.

### Ayuda administrable

Los artículos pueden crearse, previsualizarse, publicarse, despublicarse y
restaurarse desde versiones inmutables. La visibilidad se filtra por estado,
categoría, rol, permiso y ruta contextual.

### Citas y doble autorización

El cliente descubre horarios públicos y conserva un destino interno seguro al
registrarse o iniciar sesión. Correo y teléfono se verifican mediante retos de
un solo uso; luego la solicitud queda pendiente hasta que Staff comprueba
capacidad y la confirma. Las consultas del portal aplican ownership y la
operación Staff aplica permisos y alcance de sucursal.

Las operaciones empresariales registradas como críticas generan una solicitud
con contenido protegido por HMAC, quorum congelado y caducidad. Solicitante y
aprobadores son personas distintas; cada decisión exige permiso vigente, MFA y
reautenticación. Completar el quorum vuelve a validar el contexto y ejecuta una
sola vez. En F19 este motor protege el cambio global de Staff Access.

## Roles, sucursales y ownership

Los roles base son: `superadmin`, `admin_general`, `admin_sucursal`,
`gerente_comercial`, `jefe_inventario`, `vendedor`, `asesor_postventa`,
`facturacion`, `bodega`, `marketing`, `soporte_cliente`, `auditor` y `cliente`.

Una asignación puede ser global o pertenecer a una sucursal, y puede tener
inicio, vencimiento o revocación. `superadmin` como rol de negocio no equivale
automáticamente a `is_superuser` de Django. Los recursos del portal cliente
añaden ownership a través de su expediente.

Fuente y matriz: [roles y permisos](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/ROLES_PERMISOS.md)
y [matriz RBAC](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/auditoria-integral/04-matriz-rbac.md).

## API e integraciones

- contrato recomendado: `/api/v1/`;
- OpenAPI: `/api/v1/schema/`;
- Swagger UI: `/api/v1/docs/`;
- sesión Django para operación interna;
- Bearer tokens de un solo secreto visible para usuarios de servicio;
- scopes API, permisos funcionales, sucursal, vigencia, allowlist IP y rate limit;
- idempotencia para entradas de integración;
- webhooks firmados con HMAC-SHA256, reintentos y logs;
- datasets BI JSON/CSV sin datos personales directos de clientes o leads.

Los tokens técnicos nunca reemplazan los permisos de negocio. En producción,
la documentación API debe permanecer restringida salvo decisión explícita.

Contrato completo: [`docs/API.md`](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/API.md).

## Seguridad y privacidad

Controles implementados y cubiertos localmente:

- CSRF, autoescape y CSP con nonce;
- cookies productivas `__Host-`, `Secure`, `HttpOnly` y `SameSite` según uso;
- rotación/revocación de sesiones, política de contraseñas y 2FA;
- activación de correo y OTP telefónico con digest/hash, expiración, límites de intento, consumo único e invalidación al cambiar el contacto;
- RBAC, mínimo privilegio, alcance por sucursal y ownership;
- doble autorización para cambios globales de Staff Access, sin autoaprobación y con revalidación antes de ejecutar;
- rate limiting y protección de formularios públicos;
- validación contextual de texto, identificadores, importes, fechas y archivos;
- límites para ZIP/Office, CSV/XLSX y archivos de continuidad;
- cuarentena opt-in, huella de integridad y liberación cerrada para archivos
  sujetos a inspección, con ClamAV loopback opcional;
- descargas privadas autorizadas y auditadas;
- protección SSRF para webhooks mediante resolución y destino fijados;
- redacción de logs y auditoría encadenada;
- consentimiento previo para preferencias, analítica y contenido externo;
- acceso Staff adaptativo `off|monitor|enforce`, entregado en `off`.

La referencia de control es OWASP ASVS 5.0 con objetivo L2, complementada por
CIA/STRIDE, OWASP Top 10/API Security, NIST SSDF y OWASP SAMM. Esto expresa el
modelo de trabajo, no una certificación ni una garantía de seguridad absoluta.

Consulte el [estado de seguridad avanzada](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/seguridad-avanzada/ESTADO_ACTIVO.md)
y el [informe F16](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/seguridad-avanzada/16-informe-final.md).
La arquitectura y el análisis focal F19 están en
[`docs/f19-agendamiento-seguridad/`](https://github.com/Tokyogh/vnv-cncs-/tree/integration/lite-pro/docs/f19-agendamiento-seguridad).

## Tecnologías verificadas

| Capa | Tecnología |
|---|---|
| Runtime | Python 3.12, Django 5.2 |
| API | Django REST Framework 3.17.2, django-filter, drf-spectacular |
| Datos | PostgreSQL 16; SQLite solo para pruebas rápidas |
| Cache y colas | Redis 7, Celery 5 |
| Web | Gunicorn, Nginx, templates Django y HTMX 2.0.10 local |
| Archivos | Storage privado local o S3-compatible; media local o Cloudinary |
| Mapas | MapLibre/MapTiler opcionales y condicionados al consentimiento |
| QA | Pytest, pytest-django, Playwright, Ruff y runner propio |
| Operación | Docker Compose, healthchecks, backups, smoke y rollback documentado |

Las dependencias productivas se fijan con hashes en
`requirements/production.lock`; las imágenes externas se referencian por
digest. Las integraciones opcionales no se consideran verificadas contra
proveedores reales hasta ejecutar sus gates.

## Estructura del proyecto

```text
apps/          dominios Django, APIs, migraciones y pruebas
config/        settings por entorno, URLs, WSGI/ASGI y Celery
deployment/    contratos y automatización de despliegue
docker/        entrypoint, Nginx y runtime QA
docs/          documentación técnica, manuales y evidencia
requirements/ rangos de dependencias y lock productivo
scripts/       QA, seguridad, backups, release y operación
static/        CSS, JavaScript, imágenes y HTMX versionado
templates/     portal público, cliente y panel interno
tests/         regresiones transversales, seguridad y E2E
web_carros/    referencia LITE local de solo lectura; nunca publicar
```

## Puesta en marcha local

Requisitos: Docker Desktop con WSL2 en Windows, o Docker Engine con Compose.
Los puertos de desarrollo predeterminados son 8000, 5432, 6379, 8025 y 1025.

```bash
cp .env.example .env
# Configure secretos locales únicos antes de usar datos reales.
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose run --rm web python manage.py seed_help_center
docker compose run --rm web python manage.py createsuperuser
docker compose up -d --remove-orphans
docker compose ps
```

Accesos locales:

| Servicio | URL |
|---|---|
| Aplicación | `http://localhost:8000` |
| Swagger v1 | `http://localhost:8000/api/v1/docs/` |
| Mailpit | `http://localhost:8025` |

No ejecute comandos `seed_demo_*` sobre datos reales sin autorización.
Instrucciones completas: [instalación](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/INSTALACION.md).

## Configuración

Use `.env.example`, `.env.staging.example` o `.env.production.example` como
contratos sin valores reales. Los `.env` efectivos nunca se versionan.

Áreas principales:

- identidad, hosts, CSRF, proxy y HTTPS;
- PostgreSQL, Redis y Celery;
- correo, Sentry y niveles de log;
- storage público/privado;
- clientes API, webhooks e idempotencia;
- límites de uploads, ZIP, importaciones y archivos;
- consentimiento, mapas y catálogo público de repuestos;
- postventa, QA y backups mediante flags desactivados por defecto cuando aplica.

`SECRET_KEY` y `VINOVA_API_TOKEN_PEPPER` deben ser secretos distintos. La
política Staff se administra y audita dentro de la aplicación; no debe activarse
en `enforce` sin red confiable, 2FA, aprobadores y recuperación probados.

Referencia: [`docs/CONFIGURACION.md`](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/CONFIGURACION.md).

## Testing y evidencia

Suite local aislada:

```powershell
$env:DJANGO_SETTINGS_MODULE='config.settings.test'
$env:VINOVA_QA_IGNORE_PROJECT_ENV='1'
python manage.py check
python manage.py makemigrations --check --dry-run
python -m ruff check .
python scripts/audit_bilingual_documentation.py --strict
python -m pytest -q
```

Perfiles empresariales:

```powershell
.\scripts\vinova-qa.ps1 quick
.\scripts\vinova-qa.ps1 full
.\scripts\vinova-qa.ps1 release
```

| Evidencia | Resultado documentado | Alcance |
|---|---|---|
| F16, 17-oct-2026 | 2.602 pruebas Python aprobadas; 33 E2E Chromium aprobadas | Seguridad y consolidación local |
| F17, 19-oct-2026 | 2.669 pruebas PostgreSQL aprobadas; 34 E2E Chromium aprobadas | Correcciones funcionales e integridad |
| F17 focal | 2.079 pruebas de seguridad/RBAC/ownership aprobadas | Una omisión negativa intencional |
| F19, 3-nov-2026 | 2.743 pruebas Python locales; 25 de citas/aprobaciones PostgreSQL; 2 E2E PostgreSQL/Chromium | Agendamiento, contacto verificable, doble autorización y responsive |
| F20, 4-nov-2026 | 2.791 pruebas PostgreSQL y 37 E2E Chromium aprobadas; perfil `full` 9/9 | Comunicaciones QA, archivos, onboarding, finanzas, inventario, base SRI y responsive |
| F21, 5-nov-2026 | 2.801 pruebas PostgreSQL y 38 E2E Chromium aprobadas; perfil `full` 9/9 | SMTP local, WhatsApp contractual, ClamAV real, XSD SRI y biblioteca responsive; gates externos pendientes |
| Beta manual | 248 casos preparados | Pendientes de ejecución humana |
| Beta manual F19 | 19 casos preparados | Pendientes de ejecución humana |

Estos resultados son históricos y están vinculados a los candidatos descritos
en cada informe; no sustituyen una nueva ejecución sobre otro commit.

- [Informe F17](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/correcciones-f17/INFORME_FINAL.md)
- [Informe F19](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/f19-agendamiento-seguridad/INFORME_FINAL.md)
- [Estado F20](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/f20/ESTADO_ACTIVO.md)
- [Informe final F20](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/f20/INFORME_FINAL.md)
- [Informe final F21](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/f21-integraciones-responsive/INFORME_FINAL.md)
- [Biblioteca responsive F21](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/capturas-responsive/README.md)
- [Configurar la base SRI](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/CONFIGURAR-SRI-VINOVA.md)
- [Testing](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/TESTING.md)
- [Mapas funcionales](https://github.com/Tokyogh/vnv-cncs-/tree/integration/lite-pro/docs/mapas-funcionales)
- [Guías beta](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/testeo-beta/testeo-indice-maestro.md)

## Despliegue y continuidad

En producción, Nginx es el único servicio público. Django, PostgreSQL, Redis,
Celery Worker y Celery Beat permanecen en redes internas. `app_init` ejecuta
checks, migraciones y `collectstatic` una vez; los documentos privados no se
montan en Nginx.

Antes de desplegar se exige, como mínimo:

1. backup verificado y plan de rollback;
2. checks, migraciones y pruebas sobre el candidato;
3. SBOM y escaneo de dependencias/imágenes;
4. TLS, proxy, headers y DNS reales;
5. smoke de aplicación, worker, storage y proveedores;
6. restore medido sobre infraestructura candidata.

No use `docker compose down -v` durante una actualización normal.

- [Producción](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/PRODUCCION.md)
- [Backups](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/BACKUPS.md)
- [Recuperación](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/EMERGENCY_RECOVERY.md)
- [Operación](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/OPERACION.md)

## Límites y pendientes

- No es SaaS ni multi-tenant.
- SRI es opcional y cerrado: la firma, SOAP, estados y RIDE tienen cobertura
  contractual en QA con proveedores OFF; no equivalen a emisión productiva,
  autorización real ni certificación tributaria.
- No incluye recordatorios automáticos de mantenimiento.
- No autoriza migraciones históricas desde LITE.
- No crea datos demostrativos persistentes automáticamente.
- Postventa está deshabilitada por defecto.
- El daemon ClamAV fue probado en QA aislado; CDR homologado, egreso de red,
  vault/HSM y auditoría externa inmutable siguen como gates de infraestructura.
- Staging, DNS/TLS, proveedores reales, restore, capacidad, revisión legal,
  revisión visual y beta humana siguen pendientes.

## Documentación

El índice canónico está en
[`docs/README.md`](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/README.md).
Puntos de entrada recomendados:

- [estado actual](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/ESTADO_ACTUAL.md);
- [arquitectura](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/ARQUITECTURA.md);
- [funcionalidades](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/FUNCIONALIDADES.md);
- [API](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/API.md);
- [seguridad](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/SECURITY.md);
- [manuales](https://github.com/Tokyogh/vnv-cncs-/tree/integration/lite-pro/docs/manuals);
- [paridad LITE → PRO](https://github.com/Tokyogh/vnv-cncs-/blob/integration/lite-pro/docs/PARIDAD_LITE_PRO.md).

## Flujo de trabajo y publicación

- El desarrollo se integra en `integration/lite-pro` mediante commits pequeños
  y verificables.
- `main` es la rama de presentación; promover código requiere una decisión
  explícita y no se realiza automáticamente.
- `web_carros/`, `.env`, media, storage privado, backups, logs y evidencia local
  no deben incluirse en commits o publicaciones.
- No se usa force push ni se reescribe historial para ocultar hallazgos.

Este repositorio no contiene un archivo `LICENSE`; no debe asumirse una licencia
de software libre ni autorización de redistribución fuera de los permisos del
titular.
