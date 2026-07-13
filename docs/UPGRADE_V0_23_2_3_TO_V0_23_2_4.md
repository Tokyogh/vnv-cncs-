# Actualización de Vinova Pro v0.23.2.3 a v0.23.2.4

1. Conserva `.env`, PostgreSQL, `media/`, `private/`, certificados y volúmenes.
2. Copia el contenido de v0.23.2.4 sobre el proyecto.
3. Reconstruye obligatoriamente el runner QA sin caché:

```powershell
docker compose --project-name vinova-qa-cli -f docker-compose.qa-cli.yml build --no-cache qa_runner
```

4. Ejecuta:

```bat
scripts\vinova-qa.cmd full
```

No se agregan migraciones ni variables obligatorias. No uses `docker compose down -v`.
