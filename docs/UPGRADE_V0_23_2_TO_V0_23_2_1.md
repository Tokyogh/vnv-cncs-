# Actualización de v0.23.2 a v0.23.2.1

1. Conserva `.env`, PostgreSQL, `media/`, `private/`, certificados y volúmenes.
2. Copia el contenido completo de v0.23.2.1 sobre el proyecto.
3. Reconstruye únicamente el runner QA sin caché:

```powershell
docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa build --no-cache qa_runner
```

4. Ejecuta en Windows:

```bat
scripts\vinova-qa.cmd full
```

No uses `docker compose down -v`. No hay migraciones nuevas.
