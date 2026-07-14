# Rollback de Vinova Pro v1.0.0

## Cuándo usarlo

Utiliza rollback si la instalación productiva no supera healthchecks, migraciones, acceso a datos o validaciones operativas después de actualizar.

## Procedimiento

1. Detén v1.0.0 sin borrar volúmenes:

```bash
docker compose down --remove-orphans
```

2. Restaura el código o imagen anterior de v0.23.2.8.
3. Conserva exactamente los mismos secretos y credenciales.
4. Si se aplicaron migraciones incompatibles y existe una migración inversa probada, ejecútala de forma explícita. En caso contrario, restaura PostgreSQL desde el backup verificado previo a la actualización.
5. Restaura los archivos privados solo cuando sea necesario y desde una copia consistente con la base restaurada.
6. Inicia la versión anterior y valida healthchecks, login, tareas Celery, documentos y backups.

## Prohibiciones

- No uses `docker compose down -v`.
- No elimines la base productiva para “empezar de nuevo”.
- No cambies `SECRET_KEY` ni `VINOVA_API_TOKEN_PEPPER`.
- No mezcles código v0.23.2.8 con migraciones o assets de v1.0.0 sin una validación controlada.
