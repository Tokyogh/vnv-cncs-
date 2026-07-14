# Actualización de Vinova Pro v0.23.2.7 a v0.23.2.8

1. Conserva `.env`, PostgreSQL, `media`, `private`, certificados, backups y volúmenes.
2. Sustituye el código completo por v0.23.2.8.
3. No ejecutes `docker compose down -v`.
4. Reconstruye el runner QA sin caché:

```bat
docker compose --project-name vinova-qa-cli -f docker-compose.qa-cli.yml down --remove-orphans
docker compose --project-name vinova-qa-cli -f docker-compose.qa-cli.yml build --no-cache qa_runner
```

5. Ejecuta primero:

```bat
scripts\vinova-e2e.cmd test_05,test_10
```

6. Si ambos pasan:

```bat
scripts\vinova-qa.cmd full
```

7. Ejecuta `release` solo después de un `full` aprobado.

No hay migraciones nuevas. El rollback consiste en restaurar el código v0.23.2.7 y reconstruir imágenes, conservando base y volúmenes.
