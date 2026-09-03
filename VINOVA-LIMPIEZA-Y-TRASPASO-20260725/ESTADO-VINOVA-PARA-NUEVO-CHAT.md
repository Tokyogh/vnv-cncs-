# Vinova Pro — estado para continuar en un chat nuevo

Fecha del traspaso: 25 de julio de 2026.

## Estado actual

- Producto: Vinova Pro Enterprise.
- Versión base actual: v1.0.1.
- Avance general estimado: 60%.
- Prioridad actual: funcionamiento y lógica empresarial; los estilos completos quedan para la última fase antes de v2.0.0.
- Staging local con Docker fue estabilizado y el smoke automático terminó con todos los controles aprobados.
- Servicios validados: PostgreSQL, Redis, app_init, web, Celery Worker, Celery Beat y Nginx.
- HTTPS local, HTMX local, recursos estáticos, permisos, navegación, roles, escritura y limpieza del smoke están aprobados.
- Existe una cuenta administrativa permanente con usuario `elias`. No incluir ni compartir la contraseña en el chat.

## Decisiones que deben mantenerse

- Conservar SRI, BI, CRM, auditoría, continuidad, privacidad e integraciones. Son parte necesaria del enfoque empresarial.
- No recortar módulos para simplificar artificialmente el producto.
- No afirmar que está listo para producción todavía.
- No usar servicios externos obligatorios durante desarrollo local.
- HTMX debe mantenerse local, no depender de CDN.
- No usar `docker compose down -v` porque borraría datos.
- No eliminar `nd.txt`; contiene anotaciones personales.
- Durante las fases funcionales solo hacer ajustes visuales cuando sean necesarios para usabilidad, responsive o accesibilidad.
- La entrega final de estilos debe consolidar CSS, identidad visual, UX, accesibilidad y experiencia por rol.

## Próxima versión

### Vinova Pro v1.1.0 — flujo comercial integral

Objetivo principal:

Lead → cliente → cotización → reserva → venta → pagos → facturación → SRI → documentos → entrega → postventa.

La primera revisión debe inspeccionar el flujo existente de leads, clientes, cotizaciones, reservas y ventas para:

- evitar repetir datos;
- conectar módulos mediante servicios claros;
- bloquear reservas o ventas duplicadas;
- mostrar el siguiente paso del proceso;
- mantener permisos y trazabilidad;
- añadir pruebas end-to-end del flujo completo.

## Roadmap resumida

1. v1.1.0: flujo comercial integral.
2. v1.2.0: vehículos e inventario operativo.
3. v1.3.0: facturación y SRI.
4. v1.4.0: entrega y postventa.
5. v1.5.0: BI y reportes.
6. v1.6.0: experiencia funcional por roles.
7. v1.7.0: seguridad, auditoría y continuidad.
8. v1.8.0: integraciones empresariales.
9. v1.9.0: piloto y correcciones operativas.
10. v2.0.0: estilos finales, documentación, validación comercial y preparación de producción.

## Forma de trabajo esperada

- Trabajar directamente sobre el ZIP limpio actual.
- No generar cadenas de hotfixes sin revisar el estado consolidado.
- Entregar un ZIP coherente por versión o bloque funcional.
- Incluir BAT/PowerShell para aplicar cambios automáticamente cuando sea necesario mover o reemplazar archivos.
- Ejecutar compilación, Ruff, Django check, migraciones y pytest antes de entregar.
- Pedir una sola comprobación Docker cuando sea imprescindible.
- Mantener la evidencia del último smoke aprobado.

## Inicio sugerido del chat nuevo

“Continuemos Vinova Pro desde la base v1.0.1 estable. Adjunto el ZIP limpio actual y el archivo ESTADO-VINOVA-PARA-NUEVO-CHAT.md. Empecemos v1.1.0 revisando y consolidando el flujo comercial integral, con prioridad exclusiva en funcionamiento.”
