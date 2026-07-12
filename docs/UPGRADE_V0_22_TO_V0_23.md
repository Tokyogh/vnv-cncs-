# Actualización de Vinova Pro v0.22 a v0.23

## 1. Preparación

1. Programe una ventana de mantenimiento.
2. Cree y verifique un backup completo.
3. Copie fuera de la carpeta del código el `.env`, certificados y cualquier configuración local.
4. Registre la imagen, carpeta o commit exacto de v0.22.
5. No cambie `SECRET_KEY` ni `VINOVA_API_TOKEN_PEPPER`.

Ejemplo de backup:

```bash
docker compose exec web python manage.py create_vinova_backup --type full
# Sustituya UUID por el identificador generado
docker compose exec web python manage.py verify_vinova_backup UUID
```

## 2. Reemplazo del código

Detenga sin borrar volúmenes:

```bash
docker compose down
```

Copie el contenido de la carpeta `vinova_pro_v0_23_release_stabilization` sobre la carpeta del proyecto. Conserve del entorno anterior:

- `.env`;
- `media/`;
- `private/`;
- certificados Nginx;
- volúmenes Docker;
- archivos externos de backup.

No copie `.env.example` como `.env` sin revisar. v0.23 no exige variables nuevas, pero actualiza ejemplos y comentarios.

## 3. Construcción y migración

```bash
docker compose build
docker compose run --rm web python manage.py check
docker compose run --rm web python manage.py makemigrations --check --dry-run
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose run --rm web python manage.py seed_help_center
```

v0.23 no agrega migraciones, pero `migrate` debe ejecutarse para confirmar que el historial acumulado está completo.

## 4. Arranque

```bash
docker compose up -d --remove-orphans
docker compose ps
docker compose logs --tail=200 web
docker compose logs --tail=200 celery_worker
docker compose logs --tail=200 celery_beat
```

## 5. Validación operativa

```bash
docker compose exec web python manage.py check_release_readiness --database --strict
docker compose exec celery_worker celery -A config inspect ping
docker compose exec celery_worker celery -A config inspect registered
docker compose exec celery_worker celery -A config inspect active_queues
docker compose exec web python manage.py check_celery
```

Confirme:

- `/health/live/` devuelve 200;
- `/health/ready/` devuelve 200;
- login y 2FA funcionan;
- sidebar y rutas visibles corresponden al rol;
- catálogo público y modal vehicular funcionan con teclado y ratón;
- Centro de ayuda y vistas imprimibles cargan;
- OpenAPI solo está accesible según la política configurada;
- documentos privados nunca se sirven desde Nginx;
- backups se publican en la cola `backups`.

## 6. Producción

```bash
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d --remove-orphans
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs app_init
docker compose -f docker-compose.prod.yml exec web python manage.py seed_roles
docker compose -f docker-compose.prod.yml exec web python manage.py seed_api_scopes
docker compose -f docker-compose.prod.yml exec web python manage.py seed_help_center
docker compose -f docker-compose.prod.yml exec web python manage.py check_release_readiness --database --strict
docker compose -f docker-compose.prod.yml exec web python manage.py check_celery
```

`app_init` debe terminar exitosamente antes de que Web, Worker y Beat inicien.

## 7. Rollback

No improvise una reversión destructiva. Si la validación falla:

1. capture logs y resultados;
2. detenga v0.23 sin borrar volúmenes;
3. restaure el código o imagen registrada de v0.22;
4. confirme compatibilidad del esquema, que no cambia en v0.23;
5. levante v0.22 y valide salud;
6. restaure el backup solo si hubo corrupción o una modificación de datos que deba revertirse, primero ensayando en un entorno aislado.

Nunca use como rollback normal:

```text
docker compose down -v
python manage.py migrate <app> zero
```
