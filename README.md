# Vinova Pro v0.23.2.6 — Estabilización E2E final y responsive

Vinova Pro es una plataforma empresarial modular para gestión automotriz. La versión `0.23.2.6` conserva la automatización E2E y el aislamiento del QA CLI, corrige los cuatro hallazgos restantes del perfil `full` de v0.23.2.5 y refuerza la visualización móvil de los filtros internos. No agrega módulos, no inicia Postventa y no avanza a v1.0.

## Versión actual

- Identificador: `v0.23.2.6_final_e2e_responsive_stabilization`.
- Base de actualización: `v0.23.2.5_e2e_expectation_stabilization`.
- Python objetivo: 3.12.
- Django: `>=5.2,<5.3`.
- Despliegue: Docker Compose, PostgreSQL 16, Redis 7, Celery, Gunicorn y Nginx.
- QA funcional: Playwright 1.60 con Chromium, Firefox y WebKit.

## Qué automatiza el QA Bot

- `quick`: Django check, Ruff, deriva de migraciones, rutas críticas y pruebas esenciales.
- `full`: añade OpenAPI, dependencias, Pytest completo y 10 recorridos E2E en Chromium.
- `release`: añade PostgreSQL temporal, seeds idempotentes, Nginx, JavaScript, ZIP/checksum y repite los recorridos en Firefox y WebKit.

La validación funcional cubre:

1. portada, catálogo y solicitudes públicas;
2. autenticación y navegación interna;
3. alta de vehículos;
4. alta de clientes;
5. artículos y movimientos de inventario;
6. CRM, cotización e inicio de facturación;
7. documentos, reportes, importaciones, integraciones y ayuda;
8. privacidad, seguridad, continuidad y auditoría;
9. límites por rol y permiso;
10. responsive, teclado y etiquetado básico de formularios.

Los reportes guardan una matriz por módulo. La evidencia E2E se entrega como ZIP privado con JUnit XML, capturas, trazas Playwright y videos cuando el perfil `release` lo solicita.

## Un solo comando

Windows recomendado, sin cambiar permanentemente la directiva de ejecución:

```bat
scripts\vinova-qa.cmd quick
scripts\vinova-qa.cmd full
scripts\vinova-qa.cmd release
```

También puedes usar PowerShell directamente. Si Windows bloquea scripts no firmados, habilítalo solo para la ventana actual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\vinova-qa.ps1 -Profile full
```

Linux o WSL:

```bash
./scripts/vinova-qa.sh quick
./scripts/vinova-qa.sh full
./scripts/vinova-qa.sh release
```

Los scripts:

- funcionan desde cualquier carpeta;
- comprueban Docker antes de iniciar;
- validan el Compose;
- construyen la imagen QA;
- levantan solo PostgreSQL y Redis temporales;
- no levantan `web`, Worker general ni Beat para una prueba de consola;
- no publican puertos QA en el host;
- muestran `docker compose ps` y logs reales si el arranque falla;
- no ejecutan `down -v` ni eliminan datos empresariales.

## Panel empresarial permanente

Para permitir ejecuciones desde `/dashboard/quality/`:

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.qa.yml \
  --profile qa \
  up -d qa_db qa_redis qa_worker web celery_worker celery_beat
```

Permisos:

- `quality.view`: consulta historial, matriz y evidencia.
- `quality.run`: inicia perfiles cerrados.

La API interna continúa disponible mediante sesión y CSRF:

```text
GET  /api/v1/quality/runs/
POST /api/v1/quality/runs/execute/
GET  /api/v1/quality/runs/<uuid>/
```

No acepta comandos personalizados, rutas ejecutables ni clientes API de servicio.

## Aislamiento

- `qa_db` y `qa_redis` usan una red Docker marcada como interna.
- No publican puertos.
- El runner se construye desde un contexto que excluye `.env` y datos locales.
- `VINOVA_QA_IGNORE_PROJECT_ENV=True` impide leer el `.env` del proyecto dentro del runner.
- El código se copia en la imagen y no se monta con escritura.
- No se monta `docker.sock`.
- Los procesos usan usuario no root, `no-new-privileges` y capacidades Linux eliminadas.
- La base PostgreSQL creada para cada ejecución se elimina al terminar.

## Actualización desde v0.23.2.5

Conserva `.env`, PostgreSQL, `media/`, `private/`, certificados y volúmenes:

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose run --rm web python manage.py seed_help_center
docker compose up -d --remove-orphans
docker compose ps
```

No uses `docker compose down -v`. v0.23.2.6 no añade migraciones ni modifica datos empresariales.

## Documentación relevante

- `docs/V0_23_2_6_FINAL_E2E_RESPONSIVE_STABILIZATION.md`
- `docs/UPGRADE_V0_23_2_5_TO_V0_23_2_6.md`
- `docs/RELEASE_NOTES_V0_23_2_6.md`
- `docs/VALIDATION_V0_23_2_6.md`
- `docs/V0_23_2_5_E2E_EXPECTATION_STABILIZATION.md`
- `docs/UPGRADE_V0_23_2_4_TO_V0_23_2_5.md`
- `docs/RELEASE_NOTES_V0_23_2_5.md`
- `docs/VALIDATION_V0_23_2_5.md`
- `docs/V0_23_2_4_PLAYWRIGHT_BROWSER_STORE_HOTFIX.md`
- `docs/UPGRADE_V0_23_2_3_TO_V0_23_2_4.md`
- `docs/RELEASE_NOTES_V0_23_2_4.md`
- `docs/VALIDATION_V0_23_2_4.md`
- `docs/V0_23_2_2_QA_CLI_ISOLATION_HOTFIX.md`
- `docs/V0_23_2_1_QA_RUNTIME_HOTFIX.md`
- `docs/V0_23_2_FUNCTIONAL_E2E.md`
- `docs/CHECKLIST_V0_23_2_FUNCTIONAL_E2E.md`
- `docs/UPGRADE_V0_23_1_TO_V0_23_2.md`
- `docs/RELEASE_NOTES_V0_23_2_2.md`
- `docs/VALIDATION_V0_23_2_2.md`
- `docs/RELEASE_NOTES_V0_23_2.md`
- `docs/VALIDATION_V0_23_2.md`
- `docs/manuals/manual-qa-bot-release.md`

## Límite honesto

El QA Bot reduce drásticamente la revisión manual, pero no sustituye la aceptación final de la empresa. Una persona todavía debe juzgar claridad visual, lenguaje comercial, comodidad del flujo y adecuación a la operación real.

v0.23.2.6 sigue siendo previa al release. El siguiente hito continúa siendo v1.0 únicamente cuando el usuario lo autorice.

## Commit sugerido

```bash
git add .
git commit -m "fix(qa): estabilizar E2E finales y responsive en v0.23.2.6"
```
