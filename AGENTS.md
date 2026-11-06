# AGENTS.md — VINOVA PRO

## 1. Identidad del proyecto

- VINOVA PRO es una plataforma empresarial de gestión automotriz, desarrollada principalmente con Django, PostgreSQL y servicios complementarios.
- Su arquitectura es monocompañía y multisucursal; no es SaaS ni multi-tenant.
- Conservar la funcionalidad existente en el portal público, portal cliente, Staff, administración, CRM, ventas, vehículos, inventario, postventa, documentos, reportes e integraciones.
- `web_carros/` contiene VINOVA LITE como referencia de solo lectura. Nunca modificarla, incluirla en commits ni publicarla.
- Preservar la experiencia útil de LITE, respetando la arquitectura y controles de seguridad de PRO.
- No implementar pagos web, importación histórica de LITE ni recordatorios automáticos de mantenimiento sin autorización expresa.
- La integración SRI sí está autorizada como módulo opcional, desactivado por defecto y sujeto a configuración empresarial.
- F22 constituye el cierre del desarrollo funcional planificado. Preservar las capacidades de F16–F22 y el alcance funcional congelado. A partir de F22, realizar únicamente correcciones, mantenimiento, seguridad, compatibilidad, activación de proveedores y validaciones necesarias para producción. No agregar funcionalidades empresariales sin autorización explícita.

## 2. Autonomía y continuidad

- Ejecutar las misiones autónomamente dentro del alcance autorizado.
- Investigar lo existente antes de crear componentes, modelos, permisos o servicios nuevos.
- Trabajar en bloques pequeños, verificables y con commits independientes.
- Mantener un checkpoint breve con avances, pruebas, bloqueos, commits y próxima acción.
- Reanudar desde Git y el checkpoint, evitando repetir auditorías completas.
- No pedir aprobación para decisiones técnicas ordinarias; detener únicamente acciones destructivas, legales, financieras, de proveedores o empresariales que requieran autorización.
- No inventar resultados, evidencias, certificaciones ni funciones implementadas.
- Preservar modificaciones ajenas y minimizar cambios fuera del alcance.

## 3. Arquitectura e integridad

- Separar responsabilidades entre modelos, servicios, selectores, vistas, formularios, serializers, APIs y componentes visuales.
- Validar y autorizar todas las operaciones en backend.
- Mantener RBAC, ownership, alcance por sucursal, feature flags, transacciones, idempotencia y auditoría.
- Verificar cada flujo completo: usuario → interfaz → validación → permisos → servicio → base de datos → resultado.
- Preservar integridad de ventas, reservas, pagos, facturas, documentos, vehículos y registros históricos.
- Utilizar `Decimal` y reglas monetarias adecuadas.
- No sobrescribir identificadores, ventas cerradas ni registros sensibles sin procedimientos autorizados y trazables.
- Mantener consistencia entre el catálogo, las operaciones internas y el portal cliente.

## 4. Validación y protección de datos

- Validar todas las entradas: formularios, APIs, URLs, búsquedas, importaciones, archivos y servicios.
- Aplicar reglas específicas por tipo, longitud, formato, rango y finalidad.
- Permitir caracteres legítimos en nombres, direcciones, contraseñas y textos.
- Validar teléfonos, WhatsApp, identificadores, placas, VIN, fechas, coordenadas, códigos y valores monetarios conforme al dominio.
- No utilizar sanitización universal destructiva.
- Definir campos obligatorios según el flujo, no indiscriminadamente.
- Aplicar normalización y escapado contextual.
- Probar valores válidos, inválidos, límites y persistencia.
- No borrar automáticamente registros heredados inválidos.
- No exponer datos personales innecesarios en respuestas, logs, errores o capturas.

## 5. Ciberseguridad

- Mantener confidencialidad, integridad y disponibilidad como objetivos.
- Utilizar OWASP ASVS 5.0, STRIDE, NIST SSDF y OWASP SAMM como referencias de ingeniería, sin atribuir certificaciones inexistentes.
- Mantener controles contra SQLi, XSS, CSRF, IDOR, SSRF, path traversal, mass assignment, open redirects y abuso de APIs.
- Proteger autenticación, 2FA, sesiones, cookies, CSP, CORS, archivos, webhooks, documentos privados y almacenamiento.
- Mantener controles de red, rate limiting, vigencia y revocación de permisos.
- Auditar operaciones sensibles sin almacenar secretos.
- Verificar dependencias, lockfiles, SBOM y vulnerabilidades según el alcance.
- No debilitar seguridad para aprobar pruebas ni confundir simulaciones con controles activos.

## 6. Staff Access y autorizaciones críticas

- Conservar Staff Access adaptativo con estados `off`, `monitor` y `enforce`; mantener `off` por defecto.
- Mantener políticas de riesgo, dispositivo y red sin confiar exclusivamente en geolocalización.
- Utilizar un mecanismo central de autorización múltiple en operaciones críticas.
- Exigir dos aprobadores independientes por defecto.
- El Owner general puede reducir el quórum a uno únicamente cuando la política lo permita, con reautenticación reforzada, justificación, auditoría y notificación.
- Impedir autoaprobación, doble contabilización de la misma persona, reutilización de aprobaciones y escalada de privilegios.
- Vincular las aprobaciones al contenido, alcance, vigencia y versión de la operación.
- Revalidar permisos y condiciones antes de ejecutar, protegiendo concurrencia e idempotencia.
- Mantener operaciones prohibidas incluso con múltiples aprobaciones.
- Conservar procedimientos seguros de recuperación administrativa.
- No activar políticas restrictivas sobre cuentas reales sin aprobación y pruebas.

## 7. Agendamiento y verificación de contacto

- Mantener citas comerciales independientes del módulo opcional de postventa.
- Permitir que invitados descubran la función y se registren o inicien sesión para solicitar citas.
- Conservar el contexto de navegación de manera segura.
- Diferenciar solicitud pendiente, contacto registrado, aprobación, rechazo, cancelación y reprogramación.
- Las citas ordinarias requieren confirmación humana por Staff autorizado antes de quedar definitivamente agendadas.
- Mantener disponibilidad por sucursal, prevención de doble reserva, concurrencia, antiabuso e historial.
- Verificar correo mediante mecanismos temporales y seguros.
- Diferenciar número válido, teléfono confirmado e identidad oficial comprobada.
- No exigir por defecto fotografías de cédula, OCR, reconocimiento facial ni integración con Registro Civil.
- No marcar contacto como verificado sin evidencia real del mecanismo correspondiente.
- Respetar minimización de datos y privacidad.

## 8. Vehículos, clientes y administración

- Mantener edición autorizada de atributos ordinarios de vehículos, multimedia y especificaciones.
- Aplicar restricciones reforzadas a VIN/chasis, propiedad y datos vinculados a operaciones históricas.
- Respetar el código de vinculación real `VNV-XXXX-XXXX-XXXX-XXXX`: prefijo `VNV` seguido de cuatro bloques alfanuméricos.
- No solicitar kilometraje al cliente durante el canje; utilizar registros técnicos autorizados.
- Conservar protección de códigos, caducidad, ownership, uso único y concurrencia.
- Mantener perfiles, avatares, contacto y preferencias con validación completa.
- Mantener ayuda contextual editable, versionada y auditada únicamente mediante permisos apropiados.

## 9. Comunicaciones e integraciones

- Reutilizar el sistema existente de notificaciones, campañas, consentimientos y proveedores.
- Distinguir comunicaciones internas, transaccionales, personalizadas y promocionales.
- Aplicar permisos, alcance por sucursal, preferencias, consentimiento y auditoría.
- Distinguir borrador, cola, envío aceptado, entrega confirmada y fallo según la evidencia real del proveedor.
- Mantener reintentos, idempotencia y controles contra duplicaciones.
- Preparar WhatsApp Business mediante adaptador opcional y proveedor configurable.
- No enviar mensajes reales ni utilizar servicios de pago durante QA sin autorización.
- Mantener integraciones externas desactivadas cuando falten credenciales o configuración.
- No afirmar comunicación bidireccional si solo existe envío unidireccional.

## 10. Facturación electrónica SRI

- Mantener facturación interna y facturación tributaria como responsabilidades diferenciadas.
- Incorporar SRI como módulo opcional y desactivado por defecto.
- Permitir configuración empresarial protegida: RUC, razón social, establecimientos, puntos de emisión, secuenciales y certificado digital.
- No exigir al comprador editar código cuando la configuración pueda realizarse mediante panel seguro.
- Utilizar únicamente esquemas, fichas técnicas y servicios oficiales vigentes.
- Implementar generación XML, validación, clave de acceso, firma electrónica, recepción, consulta de autorización, RIDE y conservación conforme al tipo de comprobante soportado.
- Distinguir `RECIBIDA` de `AUTORIZADA`; gestionar errores, devoluciones y reintentos sin duplicación.
- Proteger certificados y contraseñas mediante almacenamiento seguro y permisos mínimos.
- No publicar secretos, archivos de firma ni datos tributarios reales.
- No emitir comprobantes reales en pruebas automatizadas.
- No declarar operativa la integración productiva sin configuración, pruebas con SRI y aprobación tributaria correspondiente.

## 11. Experiencia visual y responsive

- Mantener diseño profesional, moderno, mobile-first y accesible.
- Priorizar blancos, azules claros y celestes; reservar azul oscuro para contraste y elementos específicos.
- Mantener CSS y JavaScript modularizados.
- Preservar funciones de escritorio en móviles mediante diseños adaptados.
- Garantizar navbar, logo, avatar, menús, formularios, tablas, calendarios, tarjetas y modales utilizables.
- El logo del portal cliente conserva su enlace al hub público.
- Probar anchos 320, 360, 375, 390, 430, 768, 1024 y 1440 px.
- Verificar foco, teclado, drawers, estados de error, overflow y contraste conforme a criterios pertinentes WCAG 2.2 AA.
- Utilizar referencias visuales del propietario sin copiar información ficticia como datos reales.
- No declarar compatibilidad con dispositivos físicos no probados.

## 12. Funciones comerciales y protección de archivos

- Preservar y estabilizar las capacidades existentes mediante componentes configurables y reutilizables. No introducir nuevos módulos, flujos comerciales o funcionalidades fuera del alcance congelado.
- El onboarding por sucursal debe reflejar configuraciones reales, permisos y estados verificables.
- El simulador financiero será orientativo, con cálculos `Decimal`, hipótesis visibles y sin afirmar preaprobación bancaria.
- La analítica de inventario utilizará datos propios verificables y protegerá costes y márgenes.
- No inventar promedios de mercado ni usar fuentes externas no autorizadas.
- Los archivos externos sujetos a análisis deben pasar por validación, cuarentena y controles antivirus/CDR según disponibilidad y política.
- Distinguir antivirus de CDR y no liberar archivos obligatoriamente inspeccionables cuando falle el control.

## 13. Pentesting autorizado

- Utilizar Strix u otras herramientas ofensivas solamente sobre instancias QA propias, aisladas y expresamente autorizadas.
- Definir alcance, límites, cuentas sintéticas, procedimiento de parada y prohibición de acceso a producción y terceros.
- Evaluar dependencias, licencia, costes y posibles transferencias de información antes de ejecutarlas.
- No proporcionar secretos reales a agentes o servicios externos.
- Verificar cada hallazgo mediante evidencia reproducible.
- Corregir vulnerabilidades confirmadas y añadir pruebas de regresión.
- No considerar el pentesting automatizado una certificación independiente.

## 14. Documentación y pruebas

- Mantener README profesional, arquitectura, permisos, seguridad, instalación, integraciones y documentación temática actualizados.
- Crear mapas funcionales con capturas reales y trazabilidad de modelos, campos, servicios y permisos cuando corresponda.
- Mantener guías beta con pasos claros y resultados humanos inicialmente pendientes.
- Documentar encabezados y bloques internos importantes en español e inglés, primero ES y luego EN.
- Respetar formatos incompatibles, archivos generados, dependencias externas y migraciones históricas protegidas.
- Ejecutar checks, lint, migraciones, pruebas unitarias, integración, PostgreSQL, concurrencia, E2E y responsive según riesgo.
- No ocultar fallos ni modificar pruebas para conseguir resultados verdes.
- Distinguir mocks, proveedores reales y validaciones externas pendientes.

## 15. Git, distribución y cierre

- Desarrollo principal: `integration/lite-pro`; comercial: repositorio independiente.
- Verificar rama, HEAD, remoto, upstream, índice y cambios locales antes de cada commit o push.
- Preservar cambios ajenos, especialmente `AGENTS.md`, `.gitignore` y recursos no relacionados.
- No publicar `web_carros/`, `nd.txt`, `.env` reales, credenciales, datos personales ni artefactos temporales.
- Las credenciales que hayan aparecido en archivos históricos deben rotarse; eliminarlas del árbol actual no revoca su exposición previa.
- Evitar promocionar historiales con secretos conocidos a nuevas ramas.
- Publicar únicamente commits seguros en ramas autorizadas; no usar force push, merge destructivo ni reescritura de historial. Se permite preparar y desplegar entornos locales y staging aislados, exclusivamente dentro de una misión que los autorice y sin datos productivos. Todo despliegue en producción requiere aprobación explícita independiente.
- Mantener la distribución portátil Windows separada, con credenciales sintéticas y dependencias verificadas.
- No reconstruir instaladores ni sincronizar comercial automáticamente sin misión expresa.
- Al finalizar, informar cambios, pruebas, documentación, riesgos, commits, publicaciones y bloqueos.
- No declarar seguridad absoluta, cumplimiento legal definitivo ni `PRODUCTION READY` sin los gates correspondientes.

## 16. Release Readiness y estabilización

- F22 marca el cierre del desarrollo funcional; no iniciar nuevas fases de expansión sin autorización del propietario.
- Gestionar la preparación productiva mediante gates R0–R5: estabilización, staging, integraciones, seguridad, beta y liberación.
- Mantener una matriz de aceptación con evidencias y criterios PASS, FAIL, BLOCKED, SKIP y NOT APPLICABLE.
- No confundir pruebas focalizadas con regresión completa ni mocks con proveedores operativos.
- Resolver incompatibilidades de dependencias verificando requisitos y compatibilidad, sin reducir versiones mínimas para ocultar problemas.
- Construir y verificar un candidato reproducible a partir de un commit identificado.
- Utilizar entornos QA y staging aislados, con información sintética, secretos de prueba y servicios controlados.
- No utilizar datos, certificados, credenciales o proveedores productivos durante QA sin autorización.
- Exigir comprobaciones de despliegue, TLS, respaldos, restauración, monitorización, capacidad y seguridad antes de una promoción productiva.
- Diferenciar integraciones obligatorias para la configuración seleccionada de integraciones opcionales desactivadas.
- No bloquear la salida a producción por módulos opcionales deshabilitados si el sistema mantiene sus garantías de seguridad y su alcance contratado.
- Mantener evaluación jurídica, protección de datos y aceptación humana como gates separados de las pruebas técnicas.
- No declarar PRODUCTION READY sin superar los controles aplicables a la instalación concreta.
- Preparar rollback, guías operativas, inventario de configuración, hashes y evidencia de liberación.
- Preservar el alcance funcional congelado, las restricciones Git y los repositorios independientes.
