# Vinova Pro v0.23.1 — Automatización QA empresarial

## Objetivo

Automatizar las comprobaciones técnicas previas a una actualización o release, conservando evidencia, permisos y auditoría sin permitir la ejecución remota de comandos arbitrarios.

## Arquitectura

### Aplicación `apps.quality`

Registra ejecuciones y resultados mediante:

- `QualityRun`: perfil, estado, origen, solicitante, versión, commit, tiempos, conteos y rutas privadas de reportes.
- `QualityCheckResult`: control, categoría, estado, duración, comando saneado, mensaje y extracto de salida.

### Runner aislado

`apps.quality.runner` ejecuta una lista estática de controles con `subprocess.run(..., shell=False)`. Cada paso tiene código, categoría, perfil mínimo, timeout y herramientas requeridas.

No existe un parámetro web o API que permita indicar comandos, argumentos, rutas ejecutables o scripts externos.

### PostgreSQL temporal

Cuando se configura `VINOVA_QA_DATABASE_ADMIN_URL`, el runner:

1. valida que el esquema sea PostgreSQL;
2. verifica que el host esté en `VINOVA_QA_ALLOWED_DB_HOSTS`;
3. crea una base `vinova_qa_<id aleatorio>`;
4. ejecuta las comprobaciones con esa base;
5. termina conexiones y elimina la base.

El perfil `release` se niega a continuar si no dispone de PostgreSQL aislado, salvo el uso explícito de `--allow-sqlite` para diagnóstico local, que no debe considerarse evidencia final.

### Docker QA

`docker-compose.qa.yml` agrega:

- `qa_db`: PostgreSQL 16 temporal en `tmpfs`;
- `qa_redis`: Redis 7 temporal;
- `qa_runner`: ejecución de un perfil en primer plano;
- `qa_worker`: Worker Celery exclusivo de cola `qa`, concurrencia 1;
- volumen `qa_reports`: evidencia privada compartida con `web`;
- volumen `qa_runtime`: archivos temporales de OpenAPI.

La imagen `docker/qa/Dockerfile` contiene dependencias locales, PostgreSQL client 16, Nginx, OpenSSL y Node.js. Se ejecuta sin privilegios, con capacidades eliminadas y sin acceso de escritura al código fuente. Los servicios QA no publican puertos: comparten de forma controlada el espacio de red interno de Redis para funcionar tanto con PostgreSQL local como externo; PostgreSQL QA escucha en 5432 y Redis QA en 6380 dentro de ese espacio.

## Perfiles

### Quick

- Ruff;
- Django check;
- `makemigrations --check --dry-run`;
- `check_release_readiness --strict`;
- pruebas esenciales de estabilización y QA.

### Full

Incluye quick y además:

- OpenAPI v1 validado;
- Pytest completo;
- `pip check`.

### Release

Incluye full y además:

- Django `check --deploy` con valores QA no productivos;
- migración real sobre PostgreSQL temporal;
- `seed_roles`, `seed_api_scopes` y `seed_help_center` ejecutados dos veces;
- comprobación de migraciones aplicadas;
- sintaxis Nginx HTTP y HTTPS;
- sintaxis JavaScript;
- construcción y reapertura de ZIP limpio;
- SHA-256 temporal.

## Panel y API

Panel: `/dashboard/quality/`.

API interna de sesión:

- `GET /api/v1/quality/runs/`;
- `POST /api/v1/quality/runs/execute/`;
- `GET /api/v1/quality/runs/<uuid>/`.

La API de ejecución exige sesión, CSRF y `quality.run`. Los clientes API de servicio no pueden disparar pruebas.

## Auditoría

Se registran:

- encolado;
- fallo de publicación en broker;
- inicio;
- finalización;
- perfil, estado y conteos.

No se incluyen secretos ni salida completa en auditoría.

## Recuperación y retención

Las ejecuciones en cola o en proceso que exceden `VINOVA_QA_STALE_AFTER_MINUTES` se cierran como error para no bloquear permanentemente el runner. La tarea diaria `cleanup_quality_evidence_task` elimina archivos JSON/HTML y extractos de salida después de `VINOVA_QA_RETENTION_DAYS`, pero conserva el historial, los conteos y el estado final.

## Límites deliberados

- No se ejecutan pruebas visuales de Playwright todavía, porque requerirían mantener escenarios y datos de navegación adicionales antes de v1.0.
- El QA Bot no declara una integración SRI real.
- No sustituye una revisión humana final de UX, impresión, SMTP, certificados, DNS o infraestructura externa.
- No se expone como API pública ni se autoriza por tokens API.
