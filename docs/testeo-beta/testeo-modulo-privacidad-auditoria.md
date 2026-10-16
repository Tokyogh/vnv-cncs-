# Testeo beta — módulo Privacidad y auditoría

## Objetivo

Validar consentimientos, solicitudes, export/anonimización y trazabilidad íntegra.

## Roles y permisos

`privacy.view/manage/export/anonymize`, `audit.view/export/manage_alerts` según rol y sede.

## Requisitos previos

- Clientes sintéticos, consentimientos, dos sedes y usuario autorizado separado para acciones críticas.
- Entorno y commit registrados en la plantilla individual.
- Datos sintéticos identificables y evidencia sin secretos.

## Casos

| ID | Módulo | Precondiciones | Pasos numerados | Resultado esperado observable | Resultado obtenido | Estado | Evidencia | Observaciones |
|---|---|---|---|---|---|---|---|---|
| PA-001 | Consentimiento | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Crear/retirar consentimiento con propósito y evidencia sintéticos. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Estado, versión, fecha y fuente quedan trazables. |  | pendiente |  |  |
| PA-002 | Solicitud pública | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Enviar solicitud con datos mínimos y abrir confirmación. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Se crea caso pendiente sin entregar datos automáticamente. |  | pendiente |  |  |
| PA-003 | Verificar identidad | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Registrar verificación por flujo autorizado. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Sólo rol permitido avanza y queda actor/fecha. |  | pendiente |  |  |
| PA-004 | Estados de solicitud | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Recorrer transiciones válidas y forzar una inválida. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Secuencia válida persiste; salto inválido se rechaza. |  | pendiente |  |  |
| PA-005 | Exportar datos | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Generar export para caso verificado con permiso. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Archivo contiene sólo sujeto/alcance y queda protegido/auditado. |  | pendiente |  |  |
| PA-006 | Anonimizar | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Ejecutar sobre cliente desechable con permiso y precondiciones. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Campos definidos se anonimizan sin romper integridad referencial; no se revierte silenciosamente. |  | pendiente |  |  |
| PA-007 | Retención | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Crear/editar política y evaluar registros elegibles. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Criterios/estado son visibles; no borra fuera del servicio autorizado. |  | pendiente |  |  |
| PA-008 | Scope privacidad | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Abrir caso/consentimiento de otra sede. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Se deniega y no se exporta información ajena. |  | pendiente |  |  |
| PA-009 | Evento de auditoría | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Realizar una mutación normal y buscar su evento. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Acción, actor, objeto, sede, request ID y snapshots esperados coinciden. |  | pendiente |  |  |
| PA-010 | Filtros y export de auditoría | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Filtrar por actor/acción/fecha/sede y exportar. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Pantalla/export coinciden y respetan `audit.export`. |  | pendiente |  |  |
| PA-011 | Integridad encadenada | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Ejecutar verificador antes y después de alterar sólo fixture de laboratorio. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Cadena limpia aprueba; manipulación se detecta sin reescribir historial. |  | pendiente |  |  |
| PA-012 | Fallo del sink | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Simular fallo del registro durante una denegación/error controlado. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Respuesta original se conserva y el fallo queda observable en logs. |  | pendiente |  |  |
| PA-013 | Redacción | Requisitos previos del módulo y permiso aplicable. | 1. Registrar estado inicial. 2. Provocar evento con campos sensibles sintéticos. 3. Recargar y contrastar persistencia/auditoría. 4. Guardar evidencia redactada. | Tokens, contraseñas, cookies y secretos aparecen redactados, no en claro. |  | pendiente |  |  |

## Checklist

- [ ] `PA-001` ejecutado.
- [ ] `PA-002` ejecutado.
- [ ] `PA-003` ejecutado.
- [ ] `PA-004` ejecutado.
- [ ] `PA-005` ejecutado.
- [ ] `PA-006` ejecutado.
- [ ] `PA-007` ejecutado.
- [ ] `PA-008` ejecutado.
- [ ] `PA-009` ejecutado.
- [ ] `PA-010` ejecutado.
- [ ] `PA-011` ejecutado.
- [ ] `PA-012` ejecutado.
- [ ] `PA-013` ejecutado.
- [ ] Validaciones de servidor comprobadas, no sólo controles visuales.
- [ ] Alcance/ownership y URL directa comprobados cuando aplican.
- [ ] Responsive revisado en la pantalla principal.

## Integraciones, bloqueos y conformidad

Anonimización sólo sobre datos desechables; revisión legal sigue siendo gate externo.

- Incidencias:
- Bloqueos externos:
- Observaciones:
- Conformidad: `conforme` / `con reservas` / `no conforme`.

