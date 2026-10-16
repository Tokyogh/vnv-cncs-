# Testeo beta — módulo Empresa, sucursales y portal público

## Objetivo

Validar configuración empresarial, sedes/instituciones y publicación geográfica.

## Roles y permisos

`superadmin` o `admin_general`; lectura pública sin login. Permisos: `companies.manage`, `branches.manage`, `enterprise.manage`, `approvals.manage`.

## Requisitos previos

- Empresa sintética configurada, dos sucursales y clave pública de mapas sólo en entorno autorizado.
- Entorno y commit registrados en la plantilla individual.
- Datos sintéticos identificables y evidencia sin secretos.

## Casos

| ID | Módulo | Precondiciones | Pasos numerados | Resultado esperado observable | Resultado obtenido | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|---|---|
| ESP-001 | Perfil empresarial | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Editar nombre comercial, contacto y branding con valores sintéticos y recargar. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Los valores configurados aparecen donde corresponde sin reemplazar identidad de registros existentes. |  | pendiente |  |  |
| ESP-002 | Sitio público y legales | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Cambiar sólo campos públicos configurables y revisar portada/nosotros/contacto. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | La publicación usa configuración guardada y no expone campos internos. |  | pendiente |  |  |
| ESP-003 | Políticas de aprobación | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Crear/editar una política sintética y comprobar su activación. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | La política queda auditable y no autoriza operaciones fuera del servicio que la consume. |  | pendiente |  |  |
| ESP-004 | Crear sucursal | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Registrar código, nombre, contacto, horario, servicios, dirección y coordenadas válidas. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | La sede persiste una sola vez con todos los campos y evento de auditoría. |  | pendiente |  |  |
| ESP-005 | Editar ubicación | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Cambiar dirección/latitud/longitud y recargar gestión y mapa. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | El marcador y texto público reflejan la nueva ubicación sin caché obsoleta. |  | pendiente |  |  |
| ESP-006 | Publicación en directorio | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Activar una sede completa y abrir instituciones/portada sin login. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Sólo sedes activas/publicadas aparecen con contacto, horario y servicios disponibles. |  | pendiente |  |  |
| ESP-007 | Filtros y limpiar filtros | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Aplicar tipo/servicio/búsqueda, combinar opciones y usar la acción para limpiar. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Lista y marcadores coinciden; limpiar restaura todas las sedes sin parámetros residuales. |  | pendiente |  |  |
| ESP-008 | Desactivar sucursal | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Desactivar una sede sintética y volver al directorio/mapa. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Desaparece de superficies públicas sin eliminar historial ni recursos asociados. |  | pendiente |  |  |
| ESP-009 | Validaciones geográficas | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Enviar coordenadas fuera de rango, código duplicado y campos requeridos vacíos. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | El servidor rechaza cada entrada con mensaje comprensible y no crea cambios parciales. |  | pendiente |  |  |
| ESP-010 | Permisos y auditoría | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Intentar gestión con rol sin `branches.manage`; repetir con autorizado. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | El primer acceso se deniega; el segundo registra snapshots before/after correctos. |  | pendiente |  |  |

## Checklist

- [ ] `ESP-001` ejecutado.
- [ ] `ESP-002` ejecutado.
- [ ] `ESP-003` ejecutado.
- [ ] `ESP-004` ejecutado.
- [ ] `ESP-005` ejecutado.
- [ ] `ESP-006` ejecutado.
- [ ] `ESP-007` ejecutado.
- [ ] `ESP-008` ejecutado.
- [ ] `ESP-009` ejecutado.
- [ ] `ESP-010` ejecutado.
- [ ] Validaciones de servidor comprobadas, no sólo controles visuales.
- [ ] Alcance/ownership y URL directa comprobados cuando aplican.
- [ ] Responsive revisado en la pantalla principal.

## Integraciones, bloqueos y conformidad

Foto/website individual por sede siguen pendientes; no inventar datos empresariales.

- Incidencias:
- Bloqueos externos:
- Observaciones:
- Conformidad: `conforme` / `con reservas` / `no conforme`.

