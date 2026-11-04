# F20 — Onboarding por sucursal y financiamiento orientativo

## Onboarding

La ruta protegida `/dashboard/company/onboarding/` utiliza
`branches.manage` y limita el selector al alcance de sucursales del usuario.
No crea registros, no cambia estados y no marca tareas manualmente.

El porcentaje considera ocho señales requeridas:

1. datos de sede y contacto;
2. trabajadores asignados;
3. roles con permisos;
4. registros de inventario;
5. vehículos no archivados;
6. servicios configurados;
7. disponibilidad de citas;
8. plantillas de comunicación.

La configuración SRI se muestra como noveno paso opcional y no reduce el
porcentaje. Un conteo indica existencia verificable, no calidad ni aprobación
humana de la configuración.

## Simulador

Cada vehículo disponible, publicado y con precio ofrece una simulación basada
en:

- precio vigente del registro `Vehicle`;
- entrada introducida por la persona;
- tasa anual referencial introducida por la persona;
- plazo seleccionado de 6 a 84 meses;
- amortización francesa con cuotas mensuales iguales.

Todos los cálculos usan `Decimal` y `ROUND_HALF_UP`. El resultado presenta monto
financiado, cuota, intereses y total estimado. No incorpora por defecto seguros,
comisiones, impuestos ni una tasa inventada.

La simulación no se persiste. El CTA abre la solicitud pública existente con
tipo “financiamiento”; el lead solo se crea después de completar contacto,
consentimiento de tratamiento y las validaciones/rate limits del CRM.

No constituye preaprobación, aprobación bancaria ni oferta vinculante.

## Evidencia

- cálculo a tasa cero y distribución exacta del principal;
- redondeo estable con tasa referencial;
- rechazo de entrada mayor al precio;
- ausencia de base inventada cuando no existe precio;
- 404 para vehículo no publicado;
- simulación sin creación automática de leads;
- selección de sucursal fuera de alcance rechazada;
- acceso sin permiso denegado;
- 33 pruebas aprobadas y 3 omitidas en el bloque ampliado.
