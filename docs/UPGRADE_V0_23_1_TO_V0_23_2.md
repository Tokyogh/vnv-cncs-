# Actualización de v0.23.1 a v0.23.2

1. Conserva `.env`, base PostgreSQL, `media`, `private`, certificados y volúmenes.
2. Copia el contenido completo de v0.23.2 sobre la carpeta del proyecto.
3. Ejecuta:

```bash
docker compose down
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_roles
docker compose run --rm web python manage.py seed_api_scopes
docker compose run --rm web python manage.py seed_help_center
docker compose up -d --remove-orphans
```

4. Prueba primero:

```powershell
.\scripts\vinova-qa.ps1 -Profile full
```

No uses `docker compose down -v`. No hay migraciones de negocio nuevas.

## Rollback

Detén servicios, restaura el código v0.23.1 y reconstruye imágenes. No es necesario revertir datos porque v0.23.2 no modifica el esquema empresarial.
