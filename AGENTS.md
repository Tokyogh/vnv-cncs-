# AGENTS.md — VINOVA PRO

## 01. Identidad y alcance

- VINOVA PRO es una plataforma empresarial de gestión automotriz, monocompañía y multisucursal. No es SaaS ni multi-tenant.
- Preservar las capacidades verificadas de F22, Release Readiness y posteriores correcciones.
- RCT autoriza exclusivamente refinamiento comercial, GA4, rendimiento, multimedia, Open Graph, facturación centralizada, distintivos de verificación, UX, documentación y certificación técnica.
- Fuera de RCT, el alcance funcional permanece congelado.
- Reutilizar implementaciones existentes antes de crear modelos, servicios, componentes o dependencias.
- SRI, GA4 y proveedores opcionales permanecerán desactivados por defecto.
- No añadir pagos bancarios web, biometría, Registro Civil, importaciones históricas LITE ni recordatorios automáticos de mantenimiento sin autorización expresa.
- No generar datos demostrativos persistentes sin autorización.

## 02. Repositorios y entorno

- Desarrollo oficial: `C:\Users\elias\OneDrive\Escritorio\vinova-cns+`.
- Remoto: `https://github.com/Tokyogh/vnv-cncs-.git`.
- Rama autorizada: `integration/lite-pro`.
- `C:\VINOVA-COMERCIAL` es independiente. No modificarlo ni sincronizarlo automáticamente.
- `web_carros/` contiene VINOVA LITE como referencia visual y funcional de solo lectura.
- Nunca modificar, incluir en commits ni publicar `web_carros/`.
- Verificar directorio efectivo, workspace, raíz Git, rama, HEAD y remoto antes de actuar.
- No recrear copias redundantes del proyecto ni trabajar desde Downloads.
- Preservar respaldos indispensables y modificaciones del propietario.

## 03. Autonomía y continuidad

- Trabajar autónomamente dentro del alcance autorizado.
- Dividir misiones extensas en bloques verificables con commits independientes.
- Mantener un checkpoint compacto: bloque, estado, avances, pruebas, commit, bloqueos y próxima acción.
- Actualizar el checkpoint antes de completar cada bloque.
- Reanudar desde Git, código y evidencia existente; no reiniciar misiones ni repetir auditorías innecesarias.
- Priorizar lecturas selectivas y resultados resumidos para ahorrar contexto.
- No solicitar aprobación para decisiones técnicas ordinarias.
- Detener únicamente acciones destructivas no autorizadas, decisiones empresariales, fiscales, jurídicas, costes externos o riesgos relevantes.
- Continuar los bloques independientes cuando exista un bloqueo externo.
- Nunca inventar resultados, evidencias, aprobaciones ni funcionalidades.

## 04. Stack y arquitectura

- Preservar Python, Django, PostgreSQL 16, Redis, Celery, Django Templates, HTML5, CSS3, JavaScript, Docker, Nginx y la base Linux soportada.
- No introducir frameworks, backends o bases de datos paralelos sin autorización.
- Mantener separación entre modelos, servicios, selectores, vistas, formularios, serializers, permisos, API y presentación.
- Validar y autorizar siempre en backend.
- Mantener RBAC, ownership, alcance por sucursal, feature flags, transacciones, idempotencia y auditoría.
- Verificar flujos completos: usuario → interfaz → validación → autorización → servicio → persistencia → resultado.
- Evitar duplicaciones, abstracciones innecesarias y acoplamiento excesivo.
- Preservar compatibilidad de migraciones y datos existentes.
- Utilizar Decimal para operaciones monetarias.

## 05. Modularidad y comentarios

- Mantener Python, HTML, CSS y JavaScript organizados por responsabilidad.
- Evitar archivos monolíticos y módulos con responsabilidades mezcladas.
- No fragmentar arbitrariamente archivos coherentes solo por contar líneas.
- Reutilizar componentes visuales, estilos, servicios y utilidades.
- Mantener un encabezado de propósito en cada archivo propio elegible.
- Documentar bloques complejos, reglas de negocio, seguridad, responsive y decisiones técnicas.
- Comentarios bilingües obligatorios: español primero, inglés después.
- No documentar líneas triviales ni repetir innecesariamente el código.
- Excluir binarios, dependencias externas, archivos generados, formatos incompatibles y migraciones históricas protegidas.
- Respetar shebang, DOCTYPE, encoding, sintaxis y delimitadores.
- Ejecutar el auditor bilingüe existente.

## 06. Rendimiento y optimización

- Medir antes y después de optimizar.
- Priorizar soluciones nativas, mantenibles y compatibles.
- Evaluar dependencias por beneficio real, seguridad, licencia, tamaño, coste y mantenimiento.
- Evitar optimización prematura y tecnologías añadidas únicamente por tendencia.
- Optimizar imágenes mediante variantes responsive, WebP/AVIF cuando proceda, miniaturas, lazy loading y Fetch Priority selectivo.
- No aplicar lazy loading indiscriminado a imágenes principales LCP.
- Evaluar compresión, caché, ETag, recursos críticos, WOFF2, minificación y carga diferida de JavaScript.
- Optimizar consultas Django, N+1, paginación, índices PostgreSQL y tareas Celery.
- Utilizar Redis cuando aporte beneficio medible y preserve invalidación, permisos y aislamiento.
- No cachear respuestas privadas de forma compartida ni almacenar datos financieros críticos en cachés inconsistentes.
- No sacrificar integridad, seguridad, accesibilidad o calidad visual por rendimiento.
- Medir consumo de almacenamiento y evitar variantes o artefactos ilimitados.

## 07. Diseño y experiencia de usuario

- Preservar la identidad visual de VINOVA y la paridad útil con LITE.
- Priorizar azul claro y celeste; reservar azul oscuro para contraste.
- Evitar rediseños generales no autorizados.
- Mantener coherencia entre portal público, portal cliente, Staff y administración.
- Aplicar mobile-first, HTML semántico y criterios pertinentes de WCAG 2.2 AA.
- Verificar anchos de 320, 360, 375, 390, 430, 768, 1024 y 1440 px.
- Cuidar navegación, modales, foco, formularios, controles táctiles y estados de carga.
- No introducir botones sin acción, enlaces rotos ni mensajes ambiguos.
- Mantener equivalencia funcional y accesibilidad entre dispositivos.
- Conservar fallback sin JavaScript cuando corresponda.
- No declarar compatibilidad con dispositivos físicos sin pruebas reales.

## 08. Validación y privacidad

- Validar entradas por tipo, longitud, formato, rango y finalidad.
- Aplicar normalización y escapado contextual, sin sanitización universal destructiva.
- Permitir caracteres legítimos en nombres, direcciones y textos.
- Validar identificadores, teléfonos, VIN, placas, códigos, fechas y cantidades según el dominio.
- No exponer datos personales en URLs, logs, errores, analítica ni capturas.
- Aplicar minimización, retención, ownership y autorización de descargas.
- No borrar automáticamente registros históricos inválidos.
- Verificar datos personales mediante procesos legítimos y auditables.

## 09. Ciberseguridad

- Utilizar OWASP ASVS, STRIDE, NIST SSDF y OWASP SAMM como referencias, sin atribuir certificaciones inexistentes.
- Mantener protección contra SQLi, XSS, CSRF, IDOR, SSRF, path traversal, mass assignment, open redirects y abuso de APIs.
- Preservar autenticación, MFA, sesiones, cookies, CSP, CORS, rate limiting y revocación de permisos.
- Mantener almacenamiento privado, validación de archivos, cuarentena, antivirus y CDR según políticas habilitadas.
- Proteger webhooks, APIs, integraciones y secretos.
- Mantener auditoría encadenada, registros trazables y redacción de información sensible.
- Mantener contenedores con privilegios mínimos, usuario no root y dependencias justificadas.
- No debilitar controles de seguridad para aprobar pruebas.
- Verificar lockfiles, SBOM, pip-audit, Trivy y Gitleaks.
- No ocultar CVE mediante filtros ni considerar ausencia de parche equivalente a ausencia de riesgo.
- No aceptar unilateralmente riesgos altos o críticos.
- No confundir pruebas locales, mocks o escaneos automatizados con certificaciones independientes.
- Pentesting únicamente sobre ámbitos expresamente autorizados. Evaluar herramientas, costes y transferencias de datos antes de utilizarlas.

## 10. Staff Access y operaciones críticas

- Preservar Staff Access adaptativo: `off`, `monitor`, `enforce`; OFF por defecto.
- Mantener políticas de riesgo, dispositivo y red sin confiar exclusivamente en geolocalización.
- Preservar MFA, reautenticación, separación de funciones y controles de recuperación.
- Mantener doble aprobación por dos responsables independientes como política predeterminada.
- Permitir reducción a un aprobador únicamente en operaciones expresamente reducibles y bajo las reglas existentes.
- Impedir autoaprobaciones y escaladas de privilegios.
- Auditar cambios de políticas, accesos y operaciones sensibles.
- No activar nuevas políticas sobre cuentas reales sin validación y autorización.

## 11. Integraciones y analítica

- Reutilizar configuración empresarial, feature flags y servicios existentes.
- Mantener GA4 configurable, OFF por defecto y limitado a superficies públicas permitidas.
- Bloquear etiquetas externas antes del consentimiento aplicable y respetar su revocación.
- No transmitir nombres, cédulas, correos, teléfonos, identificadores privados, información financiera ni contenido sensible a GA4.
- Excluir Staff, administración, CRM, expedientes, facturación y portal cliente privado.
- Mantener URLs, títulos y eventos libres de datos personales.
- No habilitar Google Tag Manager, Google Ads, Meta Pixel u otros rastreadores sin autorización.
- Mantener analítica externa separada del BI empresarial.
- Open Graph únicamente para contenidos públicos autorizados.
- Distinguir configuración local, simulación contractual y proveedor real verificado.
- No utilizar credenciales o servicios de pago sin autorización.

## 12. Facturación e integridad financiera

- Una venta representa una única operación económica.
- Centralizar documentos comerciales y comprobantes tributarios sin duplicar ingresos, pagos, saldos o impuestos.
- Diferenciar claramente PDF comercial, XML tributario, autorización SRI, RIDE y exportaciones administrativas XLSX/CSV.
- No emitir dos facturas tributarias independientes por una misma operación sin fundamento legal.
- Mantener SRI opcional y OFF por defecto.
- Cumplir requisitos oficiales vigentes de XML, XSD, firma, autorización, numeración, conservación y entrega al adquirente.
- No presentar documentos internos como comprobantes tributarios autorizados.
- Mantener el expediente tributario administrativo privado sin impedir al comprador acceder a los comprobantes que le correspondan.
- Proteger certificados, credenciales, registros SOAP y configuraciones.
- Mantener importes consistentes, integridad histórica, snapshots, concurrencia e idempotencia.
- No modificar comprobantes autorizados mediante edición ordinaria.
- No inventar procedimientos tributarios ni declarar cumplimiento legal definitivo.

## 13. Verificación de usuarios y citas

- Distinguir formato válido de cédula, correo confirmado, teléfono confirmado, identidad revisada e identidad oficialmente comprobada.
- No confundir validación matemática con comprobación oficial de identidad.
- Los distintivos de verificación deben derivarse de estados reales, auditables y revocables.
- Reutilizar un componente accesible con tooltip «Usuario verificado».
- Mostrarlo únicamente a usuarios y personal autorizados en contextos pertinentes.
- No utilizar la insignia como mecanismo de autorización.
- Mantener validaciones backend, alcance por sucursal y permisos de citas.
- Preservar la diferencia entre solicitud, reprogramación y cita confirmada.
- Mantener confirmación por personal autorizado, incluyendo atención telefónica y presencial.
- Impedir conflictos, doble asignación, abuso y confirmaciones concurrentes.
- Invalidar verificaciones cuando cambien los datos correspondientes según la política vigente.

## 14. Documentación y comunicación

- Mantener documentación profesional, estética, precisa, navegable y sin redundancias.
- Cada documento propio vigente debe comenzar explicando propósito, alcance y audiencia.
- Incluir índice navegable cuando sea útil.
- Utilizar emojis moderados como orientación visual de carpetas, archivos y secciones.
- Centralizar el árbol descriptivo real en un único `INDICE.md`, enlazado desde README.
- Describir carpetas, subcarpetas y archivos propios relevantes con jerarquía y enlaces relativos.
- No crear README independientes innecesarios ni duplicar explicaciones.
- Excluir secretos, directorios internos de terceros, cachés y artefactos generados.
- Preservar evidencias históricas e informes inmutables.
- Revisar enlaces, instrucciones, versiones y afirmaciones obsoletas.
- Mantener mensajes de interfaz claros, consistentes y técnicamente correctos.
- Distinguir funciones disponibles, opcionales, condicionadas y no implementadas.
- No inventar precios, SLA, garantías, certificaciones o condiciones jurídicas.
- El pitch comercial definitivo requiere una misión posterior.

## 15. QA, pruebas y certificación

- Reproducir defectos antes de corregirlos y añadir regresiones pertinentes.
- Ejecutar pruebas proporcionales al riesgo durante cada bloque.
- Mantener suites unitarias, integración, PostgreSQL, concurrencia, RBAC, ownership, seguridad y E2E.
- Ejecutar suite release integral sobre el candidato definitivo.
- Verificar Chromium, Firefox y WebKit.
- No sustituir una corrida integral fallida por reintentos focalizados.
- No cambiar expectativas, saltar pruebas ni marcar manualmente gates para simular aprobación.
- Registrar skips, mocks, advertencias, bloqueos y evidencias.
- Mantener guías beta comprensibles para usuarios no técnicos.
- No inventar resultados humanos.
- Mantener evidencias privadas, evitando duplicaciones pesadas.

## 16. Release Readiness y producción

- Separar certificación local, staging, candidato de release y autorización productiva.
- Mantener actualizado el estado de D-025 y restantes riesgos.
- Utilizar bases de vulnerabilidades vigentes y escaneos completos.
- Verificar reproducibilidad, digest, versiones, SBOM e integridad del artefacto.
- No promover imágenes con riesgos bloqueantes.
- Verificar staging, DNS/TLS, monitorización, restauración, capacidad, proveedores, almacenamiento y seguridad.
- Los módulos opcionales desactivados requieren exclusión documentada y comprobación de aislamiento.
- Exigir validaciones externas aplicables, beta humana y aceptación empresarial/jurídica.
- No declarar `PRODUCTION READY` únicamente por aprobar QA local.
- No desplegar a producción sin autorización expresa.

## 17. Git, almacenamiento y distribución

- Verificar rama, remoto, HEAD, upstream, índice y cambios locales antes de publicar.
- Preservar cambios del propietario, especialmente `.gitignore` y recursos ajenos a la misión.
- No publicar `web_carros/`, `nd.txt`, `.env` reales, certificados, credenciales, datos personales o evidencias privadas.
- Las credenciales históricamente expuestas deben rotarse; borrarlas del árbol actual no revoca su exposición.
- Crear commits focalizados y publicar exclusivamente mediante fast-forward autorizado.
- No force push, reset destructivo, limpieza indiscriminada ni reescritura de historial.
- No eliminar volúmenes, respaldos únicos ni datos privados sin autorización.
- Mantener el instalador demostrativo Windows separado; no reconstruirlo automáticamente.
- No promover desarrollo a VINOVA-COMERCIAL sin una misión específica.

## 18. Cierre de misiones

Informar de manera compacta:

- Cambios implementados.
- Flujos y pruebas verificados.
- Resultados medidos.
- Vulnerabilidades y riesgos.
- Documentación actualizada.
- Estado del candidato.
- Commits, push y divergencia.
- Bloqueos externos.
- Próxima acción exacta.

La evidencia prevalece sobre cualquier afirmación. La seguridad, integridad y funcionalidad del producto prevalecen sobre la rapidez de ejecución.

## 19. Misión R7 y política de pruebas vigente

- R7 autoriza el refinamiento integral de VINOVA PRO en inteligencia empresarial, paneles, controles de visibilidad analítica, múltiples roles y RBAC, aislamiento por sucursal, navegación, UX, presentación documental y de facturación, claridad administrativa, preparación segura de Nginx/Docker/WAF y calidad modular del código.
- Mantener el orden de prioridad: P0 para integridad, seguridad, RBAC y aislamiento; P1 para BI, roles y navegación; P2 para refinamiento visual, UX y presentación de facturación; P3 para preparación de infraestructura y documentación.
- Preservar la arquitectura monocompañía y multisucursal, las garantías verificadas de etapas anteriores, los feature flags desactivados por defecto y todas las exclusiones y límites definidos en este archivo.
- R7 no autoriza SaaS, multitenencia, aplicaciones móviles nativas, pagos externos, biometría, verificaciones gubernamentales, importaciones históricas, módulos experimentales, cambios reales de firewall/DNS, despliegues productivos ni certificaciones externas.
- Mantener un único checkpoint R7 compacto y actualizado con bloque, estado, cambios, pruebas, resultados, riesgos, commit, bloqueos y siguiente acción. No repetir auditorías o certificaciones históricas únicamente para recrear evidencia ya válida.

### 19.1 Corrección obligatoria de la política de pruebas R7

- Esta subsección prevalece sobre cualquier instrucción anterior de R7 que difiera o prohíba pruebas automatizadas durante el desarrollo.
- Aplicar el ciclo: desarrollar → ejecutar pruebas automatizadas → detectar errores → corregir → repetir las pruebas afectadas → continuar.
- Ejecutar pruebas proporcionales a cada cambio: Pytest, unitarias, integración, regresión, migraciones, autenticación, autorización, RBAC, múltiples roles, aislamiento entre sucursales, seguridad, integridad financiera, Ruff y análisis estático.
- Ejecutar Playwright E2E e inspecciones visuales automatizadas sobre los flujos afectados, incluyendo Chromium, Firefox y WebKit cuando corresponda; comprobar además accesibilidad y responsive automatizados.
- Verificar dependencias y vulnerabilidades con la infraestructura existente y las bases vigentes, sin ocultar hallazgos ni rebajar controles.
- Después de cada cambio, ejecutar pruebas focalizadas; al cerrar bloques, regresiones del módulo; en puntos de control y al cierre, las suites integrales justificadas por R7. Evitar repeticiones integrales sin cambios que las justifiquen.
- Ante un fallo, reproducirlo, identificar la causa real y si es introducido por R7 o preexistente, corregir código o configuración, añadir o actualizar la regresión pertinente, repetir las pruebas afectadas, comprobar regresiones y registrar el resultado.
- No modificar expectativas únicamente para obtener resultados satisfactorios, debilitar seguridad, añadir excepciones, mocks o skips injustificados, ignorar fallos ni declararlos aceptables sin evidencia.
- No declarar aprobada una prueba no ejecutada ni declarar `PRODUCTION READY` como resultado de R7.

### 19.2 Validaciones reservadas para autorización final

- No iniciar sin autorización: revisión visual manual del propietario, pruebas humanas por roles, beta testers reales, aceptación empresarial, evaluación humana definitiva de UX y campañas intensivas de VINOVA LAB.
- VINOVA LAB incluye las campañas específicas de carga, estrés, caos y recuperación ante desastres; su aplazamiento no impide las comprobaciones automatizadas ordinarias de seguridad, rendimiento y estabilidad necesarias durante R7.
