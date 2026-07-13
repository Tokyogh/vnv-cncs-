# Actualización de Vinova Pro v0.23.2.1 a v0.23.2.2

Esta actualización no añade migraciones ni modifica datos empresariales.

1. Copia el contenido de v0.23.2.2 sobre el proyecto, conservando `.env`, `media/`, `private/` y los volúmenes.
2. Reconstruye el runner QA:

```powershell
docker compose --project-name vinova-qa-cli -f docker-compose.qa-cli.yml build --no-cache qa_runner
```

3. Ejecuta la validación:

```bat
scripts\vinova-qa.cmd full
```

No ejecutes `docker compose down -v`. El script QA CLI no utiliza ni elimina los volúmenes empresariales.
