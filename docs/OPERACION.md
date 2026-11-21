# Operación de Vinova Pro 2.0.0

> **Propósito.** Runbook diario, semanal y mensual para Operaciones. Incluye
> salud, capacidad, colas, seguridad y mantenimiento; debe adaptarse a la
> infraestructura aprobada y no autoriza producción por sí solo. **Estado:** vigente.

## Diario

- Revisar `/health/live/`, `/health/ready/` y `/health/dependencies/`.
- Revisar errores de aplicación, colas Celery, tareas fallidas, capacidad de disco y alertas de seguridad.
- Confirmar que web, PostgreSQL, Redis, worker y beat estén saludables.
- Revisar solicitudes Staff pendientes/expiradas y entregas webhook fallidas sin exponer IP, hashes ni secretos.

## Semanal

- Verificar backups, checksum, copia externa y crecimiento de PostgreSQL.
- Revisar cuentas inactivas, asignaciones temporales y certificados próximos a vencer.
- Revisar aprobaciones Staff temporales, cambios de CIDR, versiones de consentimiento y proveedores opcionales.
- Ejecutar el smoke de lectura en staging después de cambios operativos.

## Mensual

- Restaurar un backup en entorno aislado.
- Revisar privilegios globales, retención, capacidad y dependencias pendientes.
- Regenerar/auditar lock y SBOM cuando cambien dependencias; revisar digests y escaneo de imágenes.
- Ensayar restore aislado midiendo RPO/RTO; no automatizar purga local sin copia externa verificable.
- Aplicar actualizaciones primero en staging siguiendo [ACTUALIZACION.md](ACTUALIZACION.md).

## Migración de fotografías vehiculares heredadas

Después de aplicar la migración de base de datos, audite sin escribir:

```bash
python manage.py migrate_vehicle_images
```

Si el resultado indica originales públicos heredados, complete y verifique un
backup, confirme que el storage privado tiene capacidad y ejecute en staging:

```bash
python manage.py migrate_vehicle_images --apply --fail-on-error
```

El proceso es idempotente. Las fuentes válidas se copian a privado y reciben
derivados públicos acotados. Un archivo inválido no se borra: se conserva en
privado, se retira su URL pública y queda sin imagen visible hasta que personal
autorizado cargue una fotografía válida. Revise el resumen y repita primero en
modo auditoría; no aplique este procedimiento directamente en producción.

## Migración de integridad comercial RCT

La migración `invoices.0002` verifica antes de crear restricciones que no
existan dos documentos económicos activos para la misma venta ni un pago
comercial aplicado más de una vez. Si detecta registros históricos ambiguos,
se detiene sin borrar ni elegir automáticamente un registro. Concilie el caso
con responsables comerciales/tributarios, documente la decisión y reintente la
migración. No desactive la restricción para forzar el despliegue.

Los expedientes SRI se revisan en **Centro de facturación → Comprobantes SRI**
solo con permiso global `sri.manage` y el módulo habilitado. Las descargas de
XML, respuestas y RIDE son privadas y auditadas; no copie sus rutas internas a
enlaces públicos.

## Incidentes

1. Preservar logs y auditoría.
2. Contener el impacto sin borrar datos ni volúmenes.
3. Aplicar rollback lógico si corresponde.
4. Validar healthchecks y smoke.
5. Documentar causa, alcance, recuperación y prevención.

Para pérdida o corrupción de datos, siga [EMERGENCY_RECOVERY.md](EMERGENCY_RECOVERY.md).
Para desactivar una política Staff que bloquee la recuperación, use solo el
procedimiento auditado de [acceso Staff adaptativo](seguridad-avanzada/08-acceso-staff-adaptativo.md).
