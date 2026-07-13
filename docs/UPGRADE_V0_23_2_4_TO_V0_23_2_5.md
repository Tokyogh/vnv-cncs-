# Actualización de Vinova Pro v0.23.2.4 a v0.23.2.5

1. Conserva `.env`, PostgreSQL, `media/`, `private/`, certificados, backups externos y volúmenes.
2. Copia el contenido de v0.23.2.5 sobre el proyecto actual.
3. No reemplaces `.env` con los archivos de ejemplo.
4. Reconstruye el runner QA para incorporar el código actualizado:

```powershell
docker compose --project-name vinova-qa-cli -f docker-compose.qa-cli.yml build --no-cache qa_runner
```

5. Ejecuta el perfil completo:

```bat
scripts\vinova-qa.cmd full
```

6. Cuando `full` termine con 9 controles aprobados y 0 fallidos, ejecuta:

```bat
scripts\vinova-qa.cmd release
```

No se agregan migraciones ni variables obligatorias. No uses `docker compose down -v`.

## Rollback

Si necesitas volver a v0.23.2.4:

1. detén los contenedores sin borrar volúmenes;
2. restaura el código de v0.23.2.4;
3. reconstruye las imágenes;
4. inicia nuevamente los servicios.

No hace falta revertir migraciones porque v0.23.2.5 no añade ninguna.
