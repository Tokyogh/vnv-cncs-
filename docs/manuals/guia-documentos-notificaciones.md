# Guía de documentos y notificaciones

> **Propósito y alcance.** Orienta el flujo operativo descrito abajo; está
> dirigida a los roles con el permiso indicado. Resume uso seguro de la
> interfaz, mientras las reglas de backend prevalecen. **Estado:** vigente.

Manejo seguro de archivos privados y comunicación interna.

- Tipo: `guide`
- Categoría: `primeros-pasos`
- Permiso requerido: `documents.view`
- Roles específicos: `según permisos`
- Ruta contextual: `documents_internal:list`

Guía de documentos y notificaciones

Objetivo
Guardar, consultar y comunicar información sin exponer documentos protegidos.

Procedimiento recomendado
1. Clasifica el archivo como público, reutilizable o privado según su contenido.
2. Vincula el documento con el objeto y sucursal correspondientes.
3. Descarga únicamente cuando sea necesario.
4. Usa notificaciones internas para avisos operativos y plantillas autorizadas.

Controles importantes
• Private nunca debe servirse directamente por Nginx.
• No adjuntes datos sensibles en mensajes sin necesidad.

Antes de terminar
□ Clasificación correcta.
□ Permiso de acceso confirmado.
□ Destinatarios revisados.
