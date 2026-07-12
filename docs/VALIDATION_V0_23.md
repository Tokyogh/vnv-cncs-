# Evidencia de validación — Vinova Pro v0.23.0

Fecha de ejecución: 12 de julio de 2026.

## Base revisada

- ZIP de origen: `vinova_pro_v0_22_help_center_documentation(1).zip`.
- SHA-256 del ZIP de origen: `2f828f465911799f85fb0ab10e15adeafa2d9274fe2e30c9d422ba9772ec6320`.
- Archivos extraídos: 735 archivos en 934 entradas, sin `.env`, Git, SQLite, logs, caches ni backups dentro del paquete original.

## Entorno disponible

- Host de validación: Linux.
- Python del host: 3.13.5.
- Python objetivo del proyecto y de Dockerfile: 3.12.
- Django: 5.2.16.
- Django REST Framework: 3.16.1.
- Celery: 5.6.3.
- Redis client: 8.0.1.
- Nginx usado para prueba sintáctica: 1.26.3.
- Node usado para sintaxis JavaScript: 22.16.0.
- Docker/Compose: no disponible en el host de validación.
- PowerShell: no disponible en el host de validación.

Las versiones instaladas en el host sirvieron para la validación local. La imagen del proyecto continúa fijada a Python 3.12 y debe validarse en Docker Desktop/WSL antes del piloto.

## Resultados

| Comprobación | Resultado |
|---|---|
| Ruff sobre todo el proyecto | Correcto, 0 incidencias |
| `manage.py check` | Correcto, 0 incidencias |
| `makemigrations --check --dry-run` | Correcto, sin cambios |
| `check --deploy` con secretos de prueba seguros | Correcto, 0 advertencias |
| `check_release_readiness --strict` | 9 grupos correctos |
| Rutas críticas reverse/resolve | 32 correctas |
| Referencias URL literales en plantillas | 421 correctas |
| OpenAPI v1 con `--validate` | Correcto |
| pytest completo | 159 pruebas aprobadas |
| `pip check` | Sin dependencias rotas |
| `compileall` | Correcto |
| Sintaxis de `static/js/vinova.js` con Node | Correcta |
| Bash `bash -n` | Correcto |
| Compose local y producción con PyYAML | YAML válido, 7 servicios en cada archivo |
| Nginx HTTP generado | `nginx -t` correcto |
| Nginx HTTPS generado con certificado efímero | `nginx -t` correcto |
| Migración simulada desde v0.22 | Correcta, sin migraciones nuevas |
| Conservación de datos centinela | Correcta |
| Seeds ejecutados dos veces | Idempotentes |

## Conteos comprobados después de migrar y repetir seeds

- 13 roles.
- 54 permisos.
- 44 scopes API.
- 9 categorías de ayuda.
- 16 artículos de ayuda.
- 8 checklists.
- Los registros centinela de usuario, empresa, sucursal y vehículo creados en v0.22 permanecieron en v0.23.

## Verificación de preparación

El comando de v0.23 comprobó:

- 32 rutas críticas;
- 421 referencias URL de plantillas;
- ausencia de scripts y eventos inline en plantillas;
- versiones explícitas en scripts externos;
- coherencia de `0.23.0` en Django, OpenAPI, assets, Sentry y Compose;
- cuatro tareas Celery críticas, sus colas y Beat;
- servicios mínimos y bloqueo Nginx de `/private/`;
- archivos obligatorios del release;
- separación del almacenamiento privado.

## Límites de esta evidencia

No se ejecutaron contenedores reales porque Docker no estaba disponible. Por tanto, quedan pendientes en el equipo del usuario:

- build de imágenes con Python 3.12;
- arranque real de PostgreSQL 16, Redis, Web, Worker, Beat y Nginx;
- healthchecks y dependencias por salud;
- comprobación real de `check_celery` contra Workers activos;
- prueba de backup con `pg_dump` de PostgreSQL 16 y restauración aislada;
- prueba visual/responsive y de teclado en navegadores;
- ejecución del script PowerShell en Windows;
- SMTP, TLS, Sentry y storage externo con credenciales de la instalación.

Frase de cierre operativo:

> Validé a nivel Django/Pytest y, cuando fue posible, con herramientas equivalentes disponibles en este entorno. Queda pendiente la prueba visual y operativa en tu Docker Desktop/Windows.
