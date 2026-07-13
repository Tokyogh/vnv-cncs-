# Actualización de Vinova Pro v0.23.2.5 a v0.23.2.6

1. Conserva `.env`, PostgreSQL, `media/`, `private/`, certificados, backups externos y volúmenes.
2. Sustituye el código por el contenido completo de v0.23.2.6.
3. Reconstruye las imágenes para evitar reutilizar plantillas o assets anteriores:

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

4. Reconstruye expresamente el runner QA:

```bash
docker compose --project-name vinova-qa-cli -f docker-compose.qa-cli.yml build --no-cache qa_runner
```

5. Ejecuta:

```bat
scripts\vinova-qa.cmd full
```

Cuando `full` pase, ejecuta `release`.

## Rollback

No hay migraciones nuevas. Para volver a v0.23.2.5, restaura el código anterior y reconstruye las imágenes sin eliminar PostgreSQL ni volúmenes. No uses `docker compose down -v`.
