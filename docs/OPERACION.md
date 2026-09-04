# Operación de Vinova Pro 2.0.0

## Diario

- Revisar `/health/live/`, `/health/ready/` y `/health/dependencies/`.
- Revisar errores de aplicación, colas Celery, tareas fallidas, capacidad de disco y alertas de seguridad.
- Confirmar que web, PostgreSQL, Redis, worker y beat estén saludables.

## Semanal

- Verificar backups, checksum, copia externa y crecimiento de PostgreSQL.
- Revisar cuentas inactivas, asignaciones temporales y certificados próximos a vencer.
- Ejecutar el smoke de lectura en staging después de cambios operativos.

## Mensual

- Restaurar un backup en entorno aislado.
- Revisar privilegios globales, retención, capacidad y dependencias pendientes.
- Aplicar actualizaciones primero en staging siguiendo [ACTUALIZACION.md](ACTUALIZACION.md).

## Incidentes

1. Preservar logs y auditoría.
2. Contener el impacto sin borrar datos ni volúmenes.
3. Aplicar rollback lógico si corresponde.
4. Validar healthchecks y smoke.
5. Documentar causa, alcance, recuperación y prevención.

Para pérdida o corrupción de datos, siga [EMERGENCY_RECOVERY.md](EMERGENCY_RECOVERY.md).
