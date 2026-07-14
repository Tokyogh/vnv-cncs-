# Actualización de Vinova Pro v0.23.2.6 a v0.23.2.7

1. Conserva `.env`, PostgreSQL, volúmenes, `media`, `private`, certificados y backups externos.
2. Sustituye el código por el contenido completo de v0.23.2.7.
3. Reconstruye el runner QA sin caché:

```bat
docker compose --project-name vinova-qa-cli -f docker-compose.qa-cli.yml build --no-cache qa_runner
```

4. Ejecuta:

```bat
scripts\vinova-qa.cmd full
```

No hay migraciones nuevas. No uses `docker compose down -v`.
