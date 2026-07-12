# Evidencia de validación — Vinova Pro v0.23.1

Fecha de validación: 12 de julio de 2026.

## Entorno disponible

- Python de validación local: 3.13.5.
- Django: 5.2.16.
- Pytest: 9.1.1.
- Ruff: 0.15.21.
- Node.js: 22.16.0.
- Nginx: 1.26.3.
- Docker Engine: no disponible en el entorno de construcción.
- PowerShell: no disponible en el entorno de construcción.

El objetivo de producción continúa siendo Python 3.12 mediante `Dockerfile` y `docker/qa/Dockerfile`. La imagen real debe construirse y ejecutarse en Docker Desktop/WSL antes de declarar el release empresarial.

## Resultados ejecutados

### Código, Django y API

- Ruff completo: 0 incidencias.
- `manage.py check`: sin incidencias.
- `manage.py check --deploy`: sin advertencias.
- `makemigrations --check --dry-run`: sin cambios pendientes.
- Pytest completo: 178 pruebas aprobadas.
- OpenAPI v1: generado y validado sin advertencias ni errores.
- `pip check`: sin dependencias rotas.

### Preparación de release

`check_release_readiness --strict` confirmó:

- 34 rutas críticas reversibles y resolubles;
- 429 referencias URL literales válidas en plantillas;
- ausencia de scripts y eventos HTML inline;
- scripts externos versionados;
- versión 0.23.1 coherente;
- tareas, colas y Beat coherentes;
- Compose, Dockerfiles y Nginx con controles requeridos;
- 29 archivos esenciales de entrega presentes;
- almacenamiento privado separado de rutas públicas.

### QA Bot

- Perfil `quick` real mediante un solo comando: 5 controles aprobados, 0 advertencias y 0 fallos.
- Perfil `release --allow-sqlite` de diagnóstico: 15 controles aprobados, 0 advertencias y 0 fallos en 50.649 segundos.
- El diagnóstico SQLite quedó correctamente marcado con `release_ready=false`.
- Los reportes JSON y HTML se generaron con rutas relativas dentro de `private/qa_reports`.
- La prueba de PostgreSQL aislado queda pendiente de Docker; sin ella el sistema no declara un release apto.

### Migración desde v0.23 y seeds

Se creó una base temporal con el código limpio de v0.23, se insertó un usuario centinela y luego se aplicó v0.23.1:

- usuario centinela conservado: 1;
- roles: 13;
- permisos: 56;
- scopes API: 44;
- categorías de ayuda: 9;
- artículos: 17;
- checklists: 9;
- ejecuciones QA iniciales: 0.

`seed_roles`, `seed_api_scopes` y `seed_help_center` se ejecutaron dos veces sin duplicados.

### Infraestructura y empaquetado

- Compose local, producción y QA: YAML válido; 7 servicios definidos en cada archivo.
- QA contiene `qa_db`, `qa_redis`, `qa_runner` y `qa_worker`.
- Código QA montado como solo lectura.
- Sin montaje de `/var/run/docker.sock`.
- `no-new-privileges`, eliminación de capacidades y concurrencia uno verificadas estáticamente.
- PostgreSQL QA y Redis QA configurados con almacenamiento efímero.
- Plantillas Nginx HTTP y HTTPS: `nginx -t` correcto.
- JavaScript: sintaxis válida con Node.
- Scripts Bash: sintaxis válida.
- ZIP temporal: construido, reabierto y auditado; 786 entradas limpias y checksum SHA-256 válido.

## Limitaciones y pendientes reales

No se ejecutaron contenedores porque Docker Engine no estaba disponible. Queda pendiente confirmar en Docker Desktop/WSL:

- construcción de las imágenes Python 3.12;
- PostgreSQL 16 y Redis 7 reales;
- creación y eliminación de la base PostgreSQL QA temporal;
- Worker QA y cola `qa`;
- Beat y retención programada;
- healthchecks y redes Compose;
- persistencia del historial en la base empresarial;
- ejecución de los scripts PowerShell;
- revisión visual final del panel.

Validé a nivel Django/Pytest y, cuando fue posible, con herramientas equivalentes disponibles en este entorno. Queda pendiente la prueba visual y operativa en Docker Desktop/Windows.
