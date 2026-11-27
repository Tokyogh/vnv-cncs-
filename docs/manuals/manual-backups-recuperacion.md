# Manual de backups y recuperación

> **Propósito y alcance.** Orienta continuidad desde la interfaz para personal
> autorizado. No permite sobrescribir el único respaldo ni sustituye una prueba
> de restore aislada. **Estado:** vigente.

Creación, verificación, descarga protegida y preparación de restauraciones.

- Tipo: `manual`
- Categoría: `continuidad`
- Permiso requerido: `continuity.view`
- Roles específicos: `según permisos`
- Ruta contextual: `continuity:dashboard`

Manual de backups y recuperación

Objetivo
Mantener copias verificables y preparar recuperaciones sin restaurar producción desde una pantalla web.

Procedimiento recomendado
1. Revisa que Redis, Worker y Beat estén saludables y confirma si
   `VINOVA_AUTOMATED_BACKUPS_ENABLED` está habilitado en el entorno.
2. Usa «Configurar política de respaldos» solo para frecuencia, componentes,
   retención y obligaciones soportadas. Guardar la política no activa Celery.
3. Crea el tipo de backup necesario: base, archivos o completo.
4. Confirma que pase por en cola, ejecutando y completado.
5. Verifica tamaño, manifiesto y SHA-256.
6. Conserva una copia externa protegida mediante el procedimiento de
   infraestructura aplicable.
7. Ejecuta simulacros de restauración en un entorno aislado.
8. Documenta resultado y acciones correctivas.

Controles importantes
• No incluyas private/backups dentro de sí mismo.
• No restaures producción automáticamente desde la web.
• No uses down -v en una actualización normal.
• El destino externo mostrado es declarativo: no transfiere archivos ni guarda
  credenciales.
• La frecuencia «cada 15 días» no está soportada. No reemplaces una política
  diaria o continua sin una decisión de RPO/RTO y sin evaluar WAL/PITR.
• Una política automática principal debe incluir la base de datos y conservar
  al menos siete días en la configuración local.

Antes de terminar
□ Último backup completado.
□ Hash verificado.
□ Copia externa vigente.
□ Simulacro programado.
