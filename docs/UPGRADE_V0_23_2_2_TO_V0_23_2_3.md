# Actualización de Vinova Pro v0.23.2.2 a v0.23.2.3

1. Conserva `.env`, PostgreSQL, `media/`, `private/`, certificados y volúmenes.
2. Copia el contenido de v0.23.2.3 sobre el proyecto.
3. Reconstruye la imagen QA para aplicar el nuevo contexto y runtime:

```powershell
docker compose --project-name vinova-qa-cli -f docker-compose.qa-cli.yml build --no-cache qa_runner
```

4. Ejecuta la prueba completa:

```bat
scripts\vinova-qa.cmd full
```

5. Revisa el resumen y, si existe un fallo funcional real, abre el JSON o HTML generado en `private\qa_reports`.

No ejecutes `docker compose down -v`. Esta versión no requiere migraciones.
