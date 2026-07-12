# Vinova Pro v0.23 — Estabilización previa al release

## Objetivo y límites

v0.23 revisa y estabiliza la base real de v0.22 antes de autorizar v1.0. No introduce un nuevo módulo empresarial, no cambia la arquitectura de una empresa por instalación y no desarrolla Postventa. Su prioridad es reducir riesgos sin un refactor masivo que comprometa datos o migraciones.

## Hallazgos corregidos

### Calidad y deuda técnica

- Se normalizaron imports y formato en archivos con construcciones comprimidas o imports no usados.
- Se eliminó una entrada duplicada de `NotificationPriorityEnum` en OpenAPI.
- Se declaró `PyYAML` de forma explícita porque las comprobaciones de Compose lo usan directamente.
- Los campos URL editables declaran `assume_scheme="https"` de forma explícita para evitar cambios implícitos al avanzar desde Django 5.2.
- No se agregaron migraciones ni se alteraron campos empresariales.

### Rutas y preparación del release

El nuevo comando:

```bash
python manage.py check_release_readiness --strict --settings=config.settings.test
```

comprueba:

- reverse y resolve de rutas públicas, internas, API, ayuda y healthchecks;
- nombres URL literales usados por plantillas;
- scripts inline y atributos `onclick`/`onsubmit`;
- fijación de versión de scripts externos;
- coherencia de versión entre Django, OpenAPI, assets, Sentry y Compose;
- importación y colas de tareas Celery críticas;
- servicios mínimos de Compose;
- controles de Nginx sobre `/private/`;
- archivos obligatorios del release;
- separación de `PRIVATE_STORAGE_ROOT` respecto de media y staticfiles.

Opciones:

- `--database`: exige que la base no tenga migraciones pendientes.
- `--with-celery`: ejecuta también la comprobación real del broker y Workers.
- `--json`: produce salida integrable en CI.
- `--strict`: trata advertencias como fallo.

### Seguridad del frontend

- Se retiró Alpine de las plantillas base. La versión previa lo cargaba desde CDN y podía necesitar evaluación dinámica incompatible con una CSP estricta.
- Se eliminaron scripts inline y handlers HTML inline en las plantillas revisadas.
- La CSP ya no incluye `script-src 'unsafe-inline'`.
- HTMX y `model-viewer` se cargan desde URLs con versión fija.
- Se agregaron `Cross-Origin-Resource-Policy: same-site` y `X-Permitted-Cross-Domain-Policies: none`.
- Se mantienen estilos inline autorizados porque el producto todavía usa variables y estilos empresariales dinámicos; retirarlos requeriría un refactor visual más amplio.
- No se modifican las reglas existentes de CSRF, sesiones, 2FA, tokens API, webhooks ni archivos privados.

### Accesibilidad y UX

- Enlace visible al foco para saltar al contenido principal.
- `main` enfocable para navegación de teclado.
- Foco visible reforzado y respeto a `prefers-reduced-motion`.
- Modal vehicular con `role=dialog`, nombre accesible, cierre por Escape, trampa de foco y restauración al control que lo abrió.
- Pestañas con roles ARIA y navegación por flechas, Inicio y Fin.
- Mensajes y contenedor de modal con regiones vivas apropiadas.
- Formularios de confirmación e impresión ya no dependen de eventos inline.

### Rendimiento

- La API de usuarios precarga roles activos, rol y sucursal en una sola estrategia de consulta, evitando una consulta por usuario durante la serialización.
- `Vehicle.hero_media` y `Vehicle.active_model_3d` reutilizan el contenido precargado por los selectores, sin volver a consultar la relación por cada propiedad.
- Se corrigió la numeración de imágenes de la galería: documentos, videos o modelos 3D ya no crean huecos en los índices de imágenes.
- La comprobación Redis de salud evita una lectura redundante.

## Compatibilidad de datos

- No hay migraciones nuevas en v0.23.
- La actualización usa las migraciones acumuladas de v0.22.
- No se renombra ni elimina ningún modelo, tabla o campo.
- Los seeds `seed_roles`, `seed_api_scopes` y `seed_help_center` siguen siendo la vía de actualización de contenido base.
- `SECRET_KEY` y `VINOVA_API_TOKEN_PEPPER` deben conservarse. Cambiarlos sin procedimiento invalida, respectivamente, elementos firmados/2FA o tokens API.

## Docker, Celery y backups

Se conservan:

- Python 3.12 en la imagen;
- cliente PostgreSQL 16 para `pg_dump`;
- ejecución no root;
- servicios `app_init`, Web, Worker, Beat y Nginx;
- colas `default`, `backups` y `webhooks`;
- fallback de backup desactivado en producción;
- volumen privado solo en componentes de aplicación, nunca en Nginx;
- healthchecks y dependencias por salud.

La comprobación estática no sustituye una ejecución real de Docker. `--with-celery` solo debe usarse cuando Redis y los Workers estén levantados.

## Scripts de validación

Bash:

```bash
PYTHON_BIN=.venv/bin/python ./scripts/validate_release.sh
```

PowerShell:

```powershell
.\scripts\validate_release.ps1 -PythonBin python
```

Ambos ejecutan Ruff, Django check, verificación de migraciones, preparación del release, OpenAPI v1 y pytest.

## Empaquetado limpio

```bash
python scripts/build_release_zip.py
```

El constructor:

1. recorre la fuente sin seguir enlaces simbólicos;
2. excluye `.env`, Git, entornos, cachés, bases locales, logs, backups, certificados y datos reales de storage;
3. genera una única carpeta raíz versionada;
4. rechaza rutas absolutas o con `..`;
5. reabre y lee todas las entradas;
6. produce un checksum SHA-256.

## Deuda técnica inventariada y no refactorizada

La revisión de tamaño y responsabilidades identificó deuda que no conviene resolver con un cambio masivo inmediatamente antes del release:

- `apps/imports/services.py` supera 1.200 líneas y concentra múltiples flujos de importación; debe separarse por tipo de importación después de asegurar una matriz de pruebas de conservación de datos.
- `apps/help_center/content.py` es extenso porque contiene el contenido semilla versionado; no mezcla acceso a datos ni permisos y puede migrarse a archivos de contenido en una fase posterior.
- `apps/accounts/models.py` mantiene muchas propiedades de conveniencia de permisos; una consolidación futura debe conservar compatibilidad con plantillas, servicios y tests.
- algunos tests históricos son extensos, pero se mantienen para no perder cobertura funcional antes de v1.0.
- la disponibilidad de HTMX y `model-viewer` depende actualmente de un CDN versionado; una instalación sin salida a Internet debe servir copias locales aprobadas.

No se encontraron marcadores TODO/FIXME/HACK activos en código de negocio. Esta deuda queda explícita para no confundir estabilización con reescritura.

## Riesgos y pendientes reales

- Falta validación visual completa en navegadores de escritorio y móvil del entorno del usuario.
- Falta ejecutar Docker Desktop/WSL con PostgreSQL 16, Redis, Worker, Beat, Nginx, Mailpit y volúmenes reales.
- Falta validar SMTP, TLS, storage externo y Sentry con credenciales de cada instalación.
- La integración SRI sigue preparada, no certificada ni declarada oficial.
- v1.0 requiere autorización explícita y una última validación piloto.
