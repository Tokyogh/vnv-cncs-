# Guía de vehículos y catálogo

> **Propósito y alcance.** Orienta publicación y multimedia para roles con el
> permiso indicado. Los originales permanecen privados y solo los derivados de
> recursos publicables pueden exponerse. **Estado:** vigente.

Creación, edición, publicación y control del estado comercial de vehículos.

- Tipo: `context`
- Categoría: `operacion-comercial`
- Permiso requerido: `vehicles.view`
- Roles específicos: `según permisos`
- Ruta contextual: `vehicles_internal:list`

Guía de vehículos y catálogo

Objetivo
Mantener fichas vehiculares confiables y publicar únicamente unidades disponibles.

Procedimiento recomendado
1. Busca primero por código interno, VIN real, marca o modelo para evitar duplicados.
2. Registra el VIN real solo cuando haya sido asignado por el fabricante.
3. Completa precio, sucursal, estado, descripción e imágenes.
4. Publica únicamente vehículos disponibles y autorizados para catálogo.
5. Actualiza el estado al reservar, vender, ocultar o archivar.

Controles importantes
• Nunca inventes un VIN legal.
• Una unidad reservada o vendida no debe mostrarse públicamente.

Consulta comercial multisucursal

- El permiso de consulta muestra unidades disponibles o reservadas de otras
  sucursales activas de la misma compañía.
- La fila identifica la sucursal y el estado comercial real. Una reserva nunca
  se presenta como disponibilidad inmediata.
- Los identificadores técnicos y la ficha operativa de otra sucursal permanecen
  restringidos. Consultar una unidad no concede permiso para editarla, cambiar
  su precio, publicarla, reservarla, venderla ni moverla.
- «Mis sucursales» y «Otras sucursales» separan la vista comercial sin modificar
  los roles ni el alcance del usuario.
- VINOVA no dispone actualmente de un flujo de traslado de vehículos entre
  sucursales. Las transferencias de inventario existentes corresponden a stock
  de artículos; la transferencia de garaje cambia la titularidad del vehículo.
  Para una unidad de otra sede se debe contactar a la sucursal responsable.

Antes de terminar
□ Código interno único.
□ Estado coherente.
□ Imágenes y datos comerciales revisados.
