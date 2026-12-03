# Testing y calidad

> **Propósito.** Describe capas, perfiles, entornos y límites de QA para
> desarrollo y release. Los resultados históricos pertenecen a su commit; una
> prueba focal no reemplaza una corrida integral fallida. **Estado:** vigente.

| Capa | Herramienta | Demuestra |
|---|---|---|
| checks | Django y migration drift | configuración/esquema coherentes |
| lint | Ruff | errores estáticos del contrato configurado |
| unit/integration | Pytest + pytest-django | reglas, servicios, vistas, API y persistencia |
| RBAC/seguridad | D5/D7 y matriz integral | permisos, ownership, CSRF, inputs y exposición |
| navegador | Playwright | recorridos, responsive, accesibilidad y perfiles |
| mapas funcionales | Playwright + capturas anotadas | trazabilidad visual de rutas, datos, permisos y estados vacíos |
| PostgreSQL | DB aislada | locks, concurrencia, idempotencia y constraints |
| release | perfiles `quick/full/release` | gates reproducibles y evidencia privada |
| documentación | auditoría bilingüe y enlaces | cabeceras ES→EN, bloques internos y referencias válidas |

## Suite local aislada

```powershell
$env:DJANGO_SETTINGS_MODULE='config.settings.test'
$env:VINOVA_QA_IGNORE_PROJECT_ENV='1'
python manage.py check
python manage.py makemigrations --check --dry-run
python -m ruff check .
python scripts/audit_bilingual_documentation.py --strict
python -m pytest -q
```

La variable `VINOVA_QA_IGNORE_PROJECT_ENV=1` evita que `.env` contamine las
pruebas. `config.settings.test` usa roots temporales, caché local y SQLite salvo
que se proporcione `TEST_DATABASE_URL`.

## Perfiles dedicados

```text
scripts/qa-full.cmd       suite completa y Chromium
scripts/qa-release.cmd    gates de release
scripts/vinova-qa.cmd     CLI del runner aislado
docker-compose.qa.yml     PostgreSQL/Redis QA efímeros
docker-compose.qa-cli.yml ejecución standalone aislada
```

Los E2E requieren `VINOVA_E2E_ACTIVE=1` o los scripts. Los reportes quedan en
storage privado/runtime ignorado y deben redactar secretos.

El escenario `maps` genera las 15 capturas controladas de
[`mapas-funcionales/`](mapas-funcionales/README.md):

```powershell
.\scripts\qa-e2e.cmd maps chromium
```

Usa exclusivamente la base temporal E2E. Las leyendas se inyectan para la
captura y no alteran la interfaz persistida.

El escenario `f21` genera la biblioteca responsive contra Chromium y escribe
capturas más `execution.json` en evidencia privada:

```powershell
.\scripts\qa-e2e.cmd f21
python scripts/f21_merge_responsive_results.py `
  private/qa_reports/<ejecucion>/chromium/responsive-f21/execution.json
```

La matriz distingue `PASS`, `FAIL`, `BLOCKED`, `NOT_APPLICABLE` y
`NOT_EXECUTED`. Las rutas dinámicas sin fixture no se cuentan como aprobadas y
el paquete completo de PNG no se incorpora a Git.

Las regresiones focales de seguridad cubren DNS/SSRF, 2FA, cookies/sesiones,
consentimiento, acceso Staff habitual/denegado/aprobado, límites de archivos,
RBAC, ownership y módulos OFF. Las pruebas de PostgreSQL y Chromium deben
ejecutarse en sus perfiles reales; no se cuentan como aprobadas por pasar SQLite.

Un gate solo se aprueba si se ejecutó sobre el commit candidato. Los skips se
clasifican; staging, TLS, proveedores y revisión humana son gates separados.

Resultados actuales: [informe F21](f21-integraciones-responsive/INFORME_FINAL.md).

## Selector temporal de perfiles R8

El login muestra perfiles sintéticos en instalaciones locales autorizadas
(`local`, `local-qa`, `development`, `dev`, `demo`, `test` y `portable`) con
`VINOVA_QA_PROFILE_LOGIN_ENABLED=True` y un mapa cerrado
`VINOVA_QA_PROFILE_ACCOUNTS=rol=qa-usuario`. `DEBUG` no es necesario: Portable
permanece con `DEBUG=False`. Cada cuenta debe usar un correo `.invalid`,
conservar exclusivamente el rol indicado y estar aprovisionada de antemano;
cliente requiere además un expediente sintético activo vinculado. El servidor
valida rol, permisos y cuenta, no publica usuarios ni contraseñas, no acepta
IDs y registra `qa.profile_login`. Staging, producción y cualquier entorno no
local rechazan la activación.

Después de declarar el mapa, la preparación es explícita y reversible:

```powershell
python manage.py provision_qa_profiles --branch-id <ID_SEDE_QA>
python manage.py provision_qa_profiles --branch-id <ID_SEDE_QA> --apply
```

La primera ejecución valida sin escribir. `--apply` crea únicamente usuarios
`qa-*` nuevos con contraseña inutilizable y un rol real cada uno; nunca corrige
ni reasigna una cuenta existente. El perfil cliente usa los servicios auditados
de asociación y exige un superadmin o administrador general sintético.

Antes de un release comercial:

1. mantener `VINOVA_QA_PROFILE_LOGIN_ENABLED=False` y vaciar el mapa;
2. eliminar la ruta `accounts:qa_profile_login`, su vista, bloque de login,
   estilos, `apps/accounts/qa_profile_login.py` y el comando
   `provision_qa_profiles`;
3. retirar sus pruebas y estas variables de las plantillas de entorno;
4. eliminar mediante un proceso explícito las cuentas `qa-*`, sus expedientes
   sintéticos y sesiones, conservando la auditoría según la política vigente.
