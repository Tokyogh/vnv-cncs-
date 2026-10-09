# VINOVA PRO — AGENTS.md

> Constitución técnica, reglas permanentes, hoja de ruta y sistema de continuidad autónoma de VINOVA PRO.
>
> Este archivo debe permitir que cualquier agente continúe el desarrollo sin necesitar conversaciones anteriores.
>
> Las reglas permanentes nunca deben eliminarse. La hoja de ruta activa es consumible.

---

# 1. IDENTIDAD DEL PROYECTO

VINOVA PRO es una plataforma web empresarial para la gestión integral de concesionarias automotrices.

Debe ser:

- Corporativa.
- Profesional.
- Formal.
- Automotriz.
- Moderna.
- Minimalista.
- Modular.
- Configurable.
- Segura.
- Intuitiva.
- Escalable.

Principio:

VINOVA PRO debe adaptarse a las necesidades de cada concesionaria, no obligar a todas las organizaciones a trabajar de una única manera.

## Arquitectura principal

- Backend: Django.
- Base de datos: conservar la arquitectura existente.
- Frontend: HTML, CSS y JavaScript modularizados.
- Autenticación: sistema existente de VINOVA PRO.
- Roles y permisos: configurables.
- Sucursales: múltiples.
- Módulos: activables y desactivables.
- Arquitectura: SINGLE-TENANT.

UNA instalación corresponde a UNA organización.

Una instalación puede tener múltiples:

- Sucursales.
- Usuarios.
- Roles.
- Departamentos.
- Clientes.
- Vehículos.
- Servicios.
- Documentos.
- Configuraciones.

NO introducir multi-tenancy.

No crear tenant schemas, tenant routing, tenant databases o tenant middleware.

---

# 2. MISIÓN ACTUAL

## VINOVA PRO FUNCTIONAL REDESIGN

Programa de rediseño funcional R00–R16.

Objetivo:

Transformar VINOVA PRO en una solución empresarial automotriz completa, tomando como referencia funcional el proyecto original ubicado en:

`./web_carros/`

La prioridad central es la gestión del cliente, los vehículos y el servicio postventa.

También deben integrarse:

- Identificación de clientes mediante cédula/RUC.
- Expedientes de clientes.
- Búsquedas avanzadas para Staff.
- Fotografías de perfil.
- Avatares en las barras de navegación.
- Portal del cliente.
- Garaje digital.
- Fotografías de vehículos.
- Vinculación mediante códigos privados.
- Historial de mantenimientos.
- Servicios postventa.
- Documentos técnicos.
- Manuales.
- Facturación documental.
- Generación de PDF.
- Almacenamiento de facturas.
- Notificaciones.
- APIs de mapas.
- Almacenamiento externo de imágenes.
- Reorganización del sitio público.
- Integración con dashboards y módulos existentes.

NO limitarse a copiar pantallas.

Debe recuperarse toda la lógica útil del sistema original, adaptándola a Django y a la arquitectura actual.

---

# 3. REFERENCIA FUNCIONAL

La carpeta:

`web_carros/`

contiene el proyecto VINOVA original.

## Reglas obligatorias

1. Utilizarla como referencia de SOLO LECTURA.
2. No modificar sus archivos.
3. No ejecutar migraciones sobre su base de datos.
4. No instalar dependencias dentro de ella.
5. No hacer commits en ella.
6. No incorporarla a los commits de VINOVA PRO.
7. No copiar bases de datos ni información personal.
8. No copiar credenciales, secretos ni sesiones.
9. No importar automáticamente su código de otro framework.
10. No eliminarla ni moverla.

Debe analizarse exhaustivamente:

- Modelos.
- Controladores.
- Rutas.
- Servicios.
- Formularios.
- Validaciones.
- Plantillas.
- JavaScript.
- CSS.
- Autenticación.
- Permisos.
- Operaciones de clientes.
- Operaciones de trabajadores.
- Administración.
- Vehículos.
- Facturas.
- Mantenimientos.
- Manuales.
- Notificaciones.
- Integraciones externas.
- Casos especiales.
- Flujos completos.

## Paridad funcional

El objetivo es replicar el comportamiento útil, no copiar errores o vulnerabilidades.

Cuando un comportamiento original sea inseguro, implementar una alternativa equivalente y segura.

Cuando sea necesario reutilizar código literal, verificar previamente su licencia y condiciones.

---

# 4. ESTADO DE EJECUCIÓN

Este bloque es el checkpoint principal.

Debe mantenerse único, actualizado y sin duplicados.

CURRENT_INITIATIVE: VINOVA_PRO_FUNCTIONAL_REDESIGN

CURRENT_PHASE: R06

PHASE_STATUS: IN_PROGRESS

CURRENT_STEP: GARAGE_CODES

LAST_COMPLETED: R05_STAFF_SEARCH

RESUME: R00-R04 completadas (auditoría de la referencia, matriz 55 filas, diseño de brechas en data-model-map.md §A-§D, decisions.md n°1-36, cédula/RUC EC en R03, avatar/storage en R04). R05 COMPLETADA: búsqueda empresarial Staff sobre los listados internos — apps/common/search.py (mínimos/máximos de longitud anti-enumeración, placa con separadores tolerantes) + CustomerSearchForm/customer_list_queryset (identificación cédula/RUC exacta si EC válida o parcial ≥6 dígitos, nombre, apellidos, correo, teléfono, placa y VIN vía interests, estado, tipo, sucursal, orden) + VehicleSearchForm/internal_vehicle_queryset (VIN, placa, código interno, marca, modelo, estado, sucursal); plantillas con panel avanzado; permisos y scoping intactos; sin N+1 (CaptureQueriesContext) e índices existentes; contrato de accesibilidad actualizado. Tests: 26 nuevos (9 customer + 9 vehicle + 8 common helpers); apps{customers,vehicles,common} = 220 passed/1 skipped; suite completa 2262 passed/33 skipped/6 failed (5 preexistentes R00 + 1 bloqueo SQLite transitorio del e2e contract durante corrida completa, pasa solo); check/makemigrations/ruff OK; informe phase-reports/R05-staff-search.md; matriz F13 VALIDADO; decisions n°37-42. Fase activa R06 (garaje digital y códigos privados de vinculación, filas F18-F20/F21): modelo A1 VehicleLinkCode (VNV-XXXX… con secrets, 1 por vehículo, revocable, auditado), modelo A2 CustomerVehicle, canje transaccional con advisory lock (apps/common/db_locks.py), reversa con snapshot, permisos vehicles.link_codes, historial de propietarios y archivado. Después R07 (portal del cliente). No reimprimir archivos gigantes; usar búsquedas dirigidas.

NEXT_PHASE: R07

PUSH_AUTHORIZED: NO

VISUAL_APPROVED: NO

FINAL_HUMAN_REVIEW: PENDING

FUNCTIONAL_PARITY: NOT_FULLY_AUDITED

## Regla crítica

Estos valores representan un punto de reanudación conservador.

Antes de modificarlos, consultar el estado REAL del repositorio, los commits, la documentación y las pruebas.

Nunca retroceder una fase que ya haya sido completada y verificada.

No sobrescribir checkpoints más recientes.

---

# 5. AUTONOMÍA OBLIGATORIA

OpenCode tiene autorización para trabajar autónomamente.

Debe ejecutar:

INSPECCIONAR
→ PLANIFICAR
→ IMPLEMENTAR
→ PROBAR
→ CORREGIR
→ VALIDAR
→ DOCUMENTAR
→ ACTUALIZAR CHECKPOINT
→ COMMIT LOCAL
→ SIGUIENTE FASE

## Comportamiento esperado

No detenerse después de:

- Leer archivos.
- Crear documentos.
- Completar un componente.
- Ejecutar una prueba.
- Crear un commit.
- Terminar una subfase.
- Terminar una fase completa.

Después de completar una fase validada, continuar automáticamente con la siguiente.

No pedir autorización para decisiones técnicas ordinarias.

Puede autónomamente:

- Crear archivos.
- Crear aplicaciones Django.
- Crear modelos compatibles.
- Crear migraciones seguras.
- Modularizar CSS.
- Modularizar JavaScript.
- Reorganizar templates.
- Crear servicios.
- Crear formularios.
- Crear validadores.
- Implementar pruebas.
- Corregir errores.
- Refactorizar código relacionado.
- Actualizar documentación.
- Realizar commits locales.

## Excepciones

Solicitar intervención humana cuando:

- Se necesiten credenciales privadas.
- Se requiera contratar o pagar una API.
- Exista una operación destructiva.
- Exista riesgo significativo para datos reales.
- Se requiera una decisión legal o fiscal.
- Exista una contradicción de negocio que no pueda resolverse razonablemente.
- Se necesite autorizar un despliegue o push.

Si un bloqueo afecta solamente a una integración, documentarlo y continuar con las tareas independientes.

No simular que una integración funciona cuando faltan credenciales.

---

# 6. CONTINUIDAD Y TOKENS

Antes de agotar el contexto:

1. Terminar o detener de forma segura la operación actual.
2. Guardar el trabajo.
3. Actualizar CURRENT_PHASE.
4. Actualizar PHASE_STATUS.
5. Actualizar CURRENT_STEP.
6. Actualizar LAST_COMPLETED.
7. Actualizar RESUME.
8. Registrar pruebas realizadas.
9. Registrar bloqueos reales.
10. Indicar exactamente cómo continuar.

El siguiente agente debe poder reanudar sin repetir trabajos completados.

## RESUME

Debe ser concreto y accionable.

Incorrecto:

"Continuar rediseño."

Correcto:

"Continuar R01: rutas de cliente y facturación ya inventariadas. Falta auditar servicios de almacenamiento, mapas y plantillas administrativas. Completar matriz de paridad y comprobar cobertura antes de cerrar R01."

No introducir informes enormes dentro de AGENTS.md.

La documentación detallada debe conservarse en:

`docs/vinova-redesign/`

---

# 7. ROADMAP CONSUMIBLE

La hoja de ruta activa contiene solamente trabajo pendiente.

## Al terminar una fase

1. Verificar todos sus criterios de aceptación.
2. Ejecutar las pruebas correspondientes.
3. Corregir los errores.
4. Registrar la evidencia.
5. Eliminar sus tareas detalladas de ROADMAP ACTIVA.
6. Añadir una línea a HISTORIAL COMPACTO.
7. Actualizar LAST_COMPLETED.
8. Actualizar CURRENT_PHASE.
9. Actualizar CURRENT_STEP.
10. Actualizar RESUME.
11. Crear commit local selectivo.
12. Continuar automáticamente.

No borrar las reglas permanentes.

No eliminar fases incompletas.

No marcar como completada una fase que solo tiene código escrito pero no probado.

---

# 8. HISTORIAL COMPACTO

## Iniciativas anteriores

D0–D10 — COMPLETADA — Auditoría integral histórica cerrada.

N00–N08 — COMPLETADAS — Baseline, controles, navegación Staff, dashboard adaptativo, filtros, favoritos, búsqueda y VINOVA Assist.

N09–N10 — COMPLETADAS — Imágenes definitivas, integración Public/Auth, responsive y Light/Dark.

N11–N14 — COMPLETADAS — Compatibilidad, backup, transferencia, actualizaciones y Update Center.

N15 — COMPLETADA — QA integral histórica.

N16 — COMPLETADA — Cierre técnico de VINOVA NEXT.

POST-N16 — COMPLETADA TÉCNICAMENTE — Correcciones de navegación, marca, iconos y fotografía del hero.

## Rediseño actual

R00 — COMPLETADA — Baseline Django, protección de web_carros/, fusión y depuración de AGENTS.md, documentación inicial y matriz esqueleto.

R01 — COMPLETADA — Auditoría exhaustiva de web_carros/: inventario con referencias exactas, matriz de paridad de 55 filas, mapa de modelo de datos, registro de integraciones e informe de fase.

R02 — COMPLETADA — Diseño de arquitectura y brechas: modelos propuestos, permisos, migraciones previstas y alcance de fases R03–R14 documentado en data-model-map.md.

R03 — COMPLETADA — Identificación de clientes: validadores cédula/RUC EC, normalización, deduplicación exacta y difusa (aviso), auditoría de cambios de identificación y data migration no destructiva; filas F09/F10/F11/F15 IMPLEMENTADAS y con pruebas.

R04 — COMPLETADA — Fotografías de perfil: campo `User.avatar` + `avatar_provider`, adaptador de storage (local/Cloudinary con fallback), validación Pillow, subida/sustitución/borrado y render en navbar Staff/pública, perfil y ficha; filas F25/F44 IMPLEMENTADAS con pruebas.

R05 — COMPLETADA — Búsqueda empresarial Staff: `apps/common/search.py` con anti-enumeración, filtros avanzados de clientes (cédula/RUC, nombre, apellidos, correo, teléfono, placa, VIN, sucursal, estado) y vehículos (VIN, placa, código interno, marca, modelo), paginación, scoping por sucursal y permisos; 26 tests, sin N+1; fila F13 VALIDADA.

Las fases posteriores se añadirán aquí únicamente cuando estén verificadas.

El historial detallado de las iniciativas anteriores permanece en Git y en los documentos de cierre.

No reabrir VINOVA NEXT salvo regresiones concretas.

---

# 9. ROADMAP ACTIVA

## FASE ACTIVA: R06 — VEHÍCULOS Y GARAJE DIGITAL

Objetivo:

Vehículos vinculados a clientes, fotografías y fichas técnicas existentes, con códigos privados de vinculación (VNV-XXXX…), revocación, cambio de titular con historial y archivado.

Bloques de trabajo:

1. Modelo A1 `VehicleLinkCode`: código aleatorio `secrets.choice` (16 B, prefijo VNV-XXXX), único, invalidable, con vencimiento, generado bajo `vehicles.link_codes`. (F18)
2. Modelo A2 `CustomerVehicle`: vínculo seguro cliente↔vehículo con rol, fechas y estado; constraint de un propietario activo por vehículo. (F19)
3. Canje transaccional `redeem_link_code()` con advisory lock (`apps/common/db_locks.py`); reversa con snapshot previo. (F19/F20)
4. Historial de propietarios autorizado y archivado sin borrar nada. (F20/F21)
5. Reglas R06 (AGENTS §13): códigos aleatorios no predecibles, revocables, auditables; la cédula por sí sola no demuestra propiedad.
6. Tests: generación/unicidad/vencimiento/revocación, doble canje, cambios de titular, aislamiento entre clientes, permisos.
7. Vistas Staff (generar/revocar) y endpoint de canje del cliente (consumido al inicio de R07 portal).

Criterios de cierre:

- Códigos aleatorios, únicos, revocables y auditados; 1 por vehículo.
- Canje atómico (advisory lock) sin doble uso; reversa con snapshot.
- Historial de propietarios preserva el historial técnico del vehículo.
- `python manage.py check` + tests de garaje en verde.
- Commit local al cerrar la fase.

---

# 10. COLA DE FASES R01–R16

## R01 — AUDITORÍA EXHAUSTIVA DEL PROYECTO ORIGINAL

Investigar web_carros/ completamente.

Auditar:

- Estructura.
- Rutas.
- Modelos.
- Servicios.
- Formularios.
- Autenticación.
- Roles.
- Clientes.
- Staff.
- Administración.
- Vehículos.
- Postventa.
- Mantenimientos.
- Facturas.
- Manuales.
- Notificaciones.
- Mapas.
- Almacenamiento externo.
- Templates.
- JavaScript.
- Validaciones.
- Filtros.
- Seguridad.
- Casos especiales.

Crear un inventario con referencias exactas al código original.

No limitarse a nombres de archivos.

Identificar flujos completos y dependencias.

## R02 — ARQUITECTURA Y BRECHAS FUNCIONALES

Comparar cada función original con VINOVA PRO.

Definir:

- Entidades.
- Relaciones.
- Arquitectura Django.
- Modelos reutilizables.
- Modelos faltantes.
- Permisos.
- Sucursales.
- Ownership.
- Módulos.
- Migraciones.
- Servicios.
- Integraciones.
- Pruebas.

Crear la matriz de paridad funcional.

## R03 — CLIENTES E IDENTIFICACIÓN

Implementar:

- Expedientes.
- Cédula ecuatoriana.
- RUC.
- Validaciones.
- Normalización.
- Deduplicación.
- Asociación con cuentas.
- Auditoría de modificaciones.
- Protección de datos.

No usar cédula como clave primaria.

## R04 — FOTOGRAFÍAS DE PERFIL

Implementar:

- Avatar predeterminado.
- Subida.
- Edición.
- Sustitución.
- Eliminación.
- Validación de imágenes.
- Almacenamiento seguro.
- Menú de perfil.
- Avatar en navbar pública autenticada.
- Avatar en portal cliente.
- Avatar en Staff.

## R05 — BÚSQUEDA EMPRESARIAL STAFF — COMPLETADA (ver historial R05 y phase-reports/R05-staff-search.md)

Implementar búsqueda por:

- Cédula.
- RUC.
- Nombre.
- Apellidos.
- Correo.
- Teléfono.
- Placa.
- VIN.
- Sucursal.
- Estado.

Con:

- Filtros avanzados.
- Paginación.
- Índices.
- Permisos.
- Protección contra consultas masivas.
- Acceso al expediente autorizado.

## R06 — VEHÍCULOS Y GARAJE DIGITAL

Implementar:

- Vehículos vinculados.
- Fotografías.
- Fichas técnicas.
- Identidad VIN.
- Placa.
- Marca.
- Modelo.
- Año.
- Versión.
- Códigos de activación.
- Vinculación segura.
- Revocación.
- Cambios de titular.
- Historial de propietarios autorizado.
- Archivado.

## R07 — PORTAL DEL CLIENTE

Implementar:

- Dashboard del cliente.
- Mi garaje.
- Detalle de vehículos.
- Actividad reciente.
- Documentación.
- Historial.
- Próximos servicios.
- Perfil.
- Navegación.
- Acceso móvil.

## R08 — POSTVENTA OPERATIVA

Implementar:

- Recepción.
- Identificación de cliente.
- Identificación de vehículo.
- Orden de servicio.
- Diagnóstico.
- Observaciones.
- Kilometraje.
- Trabajos.
- Repuestos cuando correspondan.
- Responsables.
- Sucursal.
- Estados.
- Cierre.
- Historial.

## R09 — POSTVENTA DEL CLIENTE

Implementar:

- Consulta de mantenimientos.
- Historial autorizado.
- Próximas intervenciones documentadas.
- Manuales.
- Adjuntos.
- Documentación técnica.
- Control de publicación.
- Descargas autorizadas.

## R10 — FACTURACIÓN DOCUMENTAL

Implementar:

- Generación de facturas.
- Plantillas corporativas.
- Detalle de conceptos.
- Cantidades.
- Precios.
- Descuentos.
- Impuestos configurables.
- Totales precisos.
- Numeración interna.
- Generación PDF.
- Almacenamiento.
- Descarga.
- Filtros Staff.
- Consulta del cliente.
- Estados.
- Anulaciones.
- Auditoría.

No implementar SRI en esta fase.

## R11 — NOTIFICACIONES

Implementar:

- Bandeja.
- Contador de no leídas.
- Marcar leída.
- Marcar todas.
- Ocultar.
- Archivar.
- Preferencias.
- Eventos reales.
- Integración con navbar.
- Aislamiento por destinatario.

## R12 — INTEGRACIONES EXTERNAS

Investigar y adaptar:

- API original de almacenamiento.
- API original de mapas.
- Proveedor real.
- Configuración.
- Credenciales externas.
- Restricciones.
- Errores.
- Cuotas.
- Fallback.
- Pruebas.

No inventar proveedores.

## R13 — SITIO PÚBLICO MODULAR

Reorganizar:

- Inicio.
- Vehículos.
- Servicios y postventa.
- Nosotros.
- Contacto.
- Ubicaciones.

Conservar la navbar actual.

Conservar el hero actual sin rediseñarlo.

Reducir la extensión del index.

Crear páginas independientes.

## R14 — INTEGRACIÓN GENERAL

Integrar las nuevas funciones con:

- Staff.
- Dashboards.
- Menús.
- Permisos.
- Módulos.
- Filtros.
- Búsqueda universal.
- VINOVA Assist.
- Sucursales.
- Preferencias.
- Light/Dark.

## R15 — QA INTEGRAL

Verificar:

- Funcionalidad.
- Seguridad.
- Permisos.
- Migraciones.
- Datos.
- Documentos.
- Facturación.
- Búsquedas.
- Postventa.
- APIs.
- Responsive.
- Accesibilidad.
- Regresiones.
- Paridad funcional.

## R16 — CIERRE TÉCNICO

Crear:

- Informe final.
- Matriz de paridad final.
- Evidencias.
- Capturas.
- Pruebas.
- Manual de configuración.
- Instrucciones de despliegue.
- Pendientes reales.
- Checklist de aprobación humana.

No hacer push.

No marcar aprobación visual sin autorización.

---

# 11. DOCUMENTACIÓN OBLIGATORIA

Directorio:

`docs/vinova-redesign/`

Mantener:

## reference-inventory.md

Inventario exhaustivo del proyecto original.

## functional-parity-matrix.md

Cada funcionalidad debe contener:

- ID.
- Descripción.
- Archivo original.
- Ruta original.
- Actor.
- Condiciones.
- Validaciones.
- Permisos.
- Efectos.
- Dependencias.
- Equivalente VINOVA PRO.
- Adaptación necesaria.
- Estado.
- Pruebas.

Estados permitidos:

PENDIENTE
EN_PROGRESO
IMPLEMENTADO
VALIDADO
DESCARTADO_CON_MOTIVO

## data-model-map.md

Relaciones entre entidades originales y actuales.

## integrations-register.md

APIs y proveedores externos verificados.

## decisions.md

Decisiones de arquitectura y negocio.

## phase-reports/

Informes compactos por fase.

No declarar paridad completa hasta verificar todas las filas.

---

# 12. CLIENTES Y DATOS PERSONALES

Distinguir:

1. Cuenta de autenticación.
2. Expediente de cliente.
3. Vinculación con vehículos.

Un usuario puede representar a un cliente.

Un cliente puede tener varios vehículos.

Un vehículo puede tener distintos propietarios a lo largo del tiempo.

La cédula o RUC sirve para identificación y búsqueda, pero no concede acceso automáticamente.

## Seguridad

- Validar documentos.
- Normalizar identificaciones.
- Detectar duplicados.
- Evitar enumeración masiva.
- Aplicar permisos.
- Auditar cambios.
- No revelar datos innecesarios.
- Proteger búsquedas.
- Proteger expedientes.
- Conservar identidad interna estable.

No fusionar automáticamente expedientes que presenten conflictos históricos.

---

# 13. VEHÍCULOS Y TITULARIDAD

Preservar la identidad técnica de cada vehículo.

Distinguir:

- Vehículo de inventario.
- Vehículo vendido.
- Vehículo atendido en taller.
- Vehículo vinculado a cliente.

No crear duplicados innecesarios.

Conservar historial técnico al cambiar propietario.

No trasladar documentos privados del antiguo propietario al nuevo.

## Códigos privados

Deben ser:

- Aleatorios.
- No predecibles.
- Revocables.
- Auditables.
- Limitados.
- Seguros.

La cédula por sí sola no demuestra propiedad del vehículo.

---

# 14. POSTVENTA

La postventa es un componente central de VINOVA PRO cuando está activada.

Flujo:

CLIENTE
→ VEHÍCULO
→ RECEPCIÓN
→ ORDEN DE SERVICIO
→ DIAGNÓSTICO
→ TRABAJOS
→ CIERRE
→ HISTORIAL
→ FACTURA / DOCUMENTACIÓN
→ CONSULTA DEL CLIENTE

Cada operación debe tener:

- Fecha.
- Vehículo.
- Cliente.
- Sucursal.
- Responsable.
- Kilometraje.
- Estado.
- Descripción.
- Trabajos.
- Costos aplicables.
- Documentos.
- Auditoría.

Los clientes no pueden editar registros oficiales.

No modificar silenciosamente órdenes cerradas.

No imponer recordatorios universales por tiempo o kilometraje.

El módulo debe poder desactivarse sin romper el resto de VINOVA PRO.

---

# 15. FACTURACIÓN DOCUMENTAL

Auditar la facturación original y adaptarla a Django.

## Funciones

- Plantilla corporativa reutilizable.
- Datos de concesionaria.
- Datos de sucursal.
- Datos de cliente.
- Cédula/RUC.
- Vehículo relacionado.
- Orden relacionada.
- Fecha.
- Numeración.
- Conceptos.
- Cantidades.
- Valores.
- Descuentos.
- Impuestos configurables.
- Totales.
- PDF.
- Almacenamiento digital.
- Consulta.
- Descarga.
- Auditoría.
- Anulaciones.

## Reglas

Utilizar Decimal para importes monetarios.

Calcular totales de manera segura en backend.

No confiar en totales enviados por frontend.

Prevenir doble emisión y colisiones de numeración.

Conservar snapshots históricos de documentos emitidos.

No permitir modificaciones silenciosas.

El almacenamiento de documentos privados debe verificar autorización antes de permitir descargas.

## Límite fiscal

PDF documental no equivale a factura electrónica autorizada.

No implementar integración SRI sin una fase específica aprobada.

---

# 16. FOTOGRAFÍAS Y ALMACENAMIENTO

Avatar disponible en:

- Navbar pública con sesión.
- Portal cliente.
- Staff.
- Menús de usuario.

Validar:

- Formato real.
- Tamaño.
- Dimensiones.
- Procesamiento.
- Permisos.
- Sustitución.
- Eliminación.

No permitir archivos ejecutables disfrazados de imágenes.

Identificar el proveedor real utilizado en web_carros/.

Implementar un adaptador compatible con Django.

Separar imágenes públicas de documentos privados.

No almacenar secretos en código.

Si faltan credenciales, documentar configuración y continuar con una alternativa local segura para desarrollo.

---

# 17. NOTIFICACIONES

Implementar:

- Bandeja.
- Contador.
- Lectura individual.
- Lectura general.
- Archivado.
- Preferencias.
- Enlaces autorizados.
- Eventos de negocio.
- Aislamiento de usuarios.

Las notificaciones nunca deben filtrar datos privados de otros clientes.

No implementar WhatsApp ni chat interno.

---

# 18. MAPAS

Investigar la API utilizada en web_carros/.

Identificar:

- Proveedor.
- SDK.
- Endpoints.
- Credenciales.
- Mapas.
- Marcadores.
- Coordenadas.
- Ubicaciones.
- Navegación.
- Límites.
- Costos.
- Errores.

Integrar ubicaciones de sucursales.

No inventar coordenadas.

No exponer claves privadas.

Solicitar consentimiento si se usa geolocalización personal.

Incluir alternativa funcional cuando la API externa no esté disponible.

---

# 19. PERMISOS Y SEGURIDAD

El backend es autoritativo.

Los permisos dependen de:

ROL
+
CAPACIDADES
+
SUCURSAL
+
OWNERSHIP
+
MÓDULOS
+
FEATURE FLAGS
+
PREFERENCIAS SEGURAS

No basta con ocultar botones.

Proteger:

- Vistas.
- Servicios.
- APIs.
- Búsquedas.
- Descargas.
- Formularios.
- Acciones.
- Navegación.
- Dashboards.
- Notificaciones.

Prevenir:

- SQL injection.
- XSS.
- CSRF.
- IDOR.
- Escalación de privilegios.
- Filtración entre sucursales.
- Filtración entre clientes.
- Acceso a documentos ajenos.
- Bypass de módulos.
- Fuerza bruta.

Usar ORM y consultas parametrizadas.

No concatenar SQL con entrada de usuario.

Aplicar validaciones en backend.

---

# 20. MÓDULOS CONFIGURABLES

Los módulos deben poder activarse y desactivarse.

Un módulo OFF debe quedar protegido en:

- Navbar.
- Sidebar.
- Dashboard.
- Formularios.
- Búsquedas.
- VINOVA Assist.
- APIs.
- Vistas.
- Servicios.
- Notificaciones.
- URLs directas.

Postventa y mantenimiento son módulos opcionales.

3D también es opcional.

No resolver esta restricción únicamente con CSS.

---

# 21. DASHBOARDS Y NAVEGACIÓN

Conservar el sistema existente de dashboards adaptativos.

No crear dashboards completamente duplicados por cada rol.

Preferir:

DASHBOARD SHELL
+
WIDGET REGISTRY
+
PERMISSION RESOLVER
+
SCOPE RESOLVER
+
USER PREFERENCES

## Staff

Conservar:

- Sidebar agrupada.
- Favoritos.
- Recientes.
- Breadcrumbs.
- Ctrl+K.
- VINOVA Assist.
- Búsqueda universal.
- Quick Actions.
- Iconos semánticos.

El logo de Staff debe conservar el comportamiento vigente de enlace al Home público, con sesión mantenida.

No rediseñar el logo por iniciativa propia.

No modificar los iconos de acciones rápidas ya implementados.

---

# 22. SITIO PÚBLICO

La página principal debe ser breve y corporativa.

Separar contenido en:

- Inicio.
- Catálogo.
- Servicios.
- Postventa.
- Nosotros.
- Contacto.

Reutilizar rutas existentes cuando sea posible.

No duplicar páginas innecesariamente.

## Restricciones

Conservar la navbar pública actual.

No rediseñar el hero.

No volver a trabajar en su difuminado.

No modificar la imagen del hero.

No reabrir el problema visual anterior sin autorización expresa.

Conservar las fotografías integradas.

Aplicar CSS corporativo a las funciones recuperadas del proyecto original.

---

# 23. IDENTIDAD VISUAL

VINOVA PRO debe mantener un lenguaje visual:

- Formal.
- Minimalista.
- Corporativo.
- Ofimático.
- Automotriz.
- Premium.
- Ordenado.

## Prohibido

- Neón.
- Glow.
- Cyberpunk.
- Estética gamer.
- RGB.
- Colores fluorescentes.
- Efectos futuristas exagerados.

## Paleta

Primary: #006BC7
Primary Hover: #0057A8
Primary Dark: #004C96

Navy: #0B1F3A
Navy Dark: #07172B

Text: #0B1F3A
Text Secondary: #52647A
Text Muted: #718096

Background: #F7F9FC
Background Blue: #EEF6FD

Surface: #FFFFFF
Surface Soft: #F4F8FC
Border: #DCE6F0

Success: #18B67A
Info: #18A7D8
Violet: #7657E8
Warning: #F2A93B
Danger: #D94B5B

Dark Surface: #101D2E
Dark Surface 2: #16263A
Dark Border: #2A3B50
Dark Text: #F5F8FC
Dark Muted: #AAB8C8

No hardcodear colores repetidamente por página.

Utilizar tokens semánticos.

---

# 24. CSS Y JAVASCRIPT

No crear archivos monolíticos.

Distribución conceptual:

CSS/
- tokens/
- core/
- themes/
- components/
- layouts/
- pages/
- responsive/
- accessibility/

JS/
- core/
- components/
- pages/

Templates/
- base/
- components/
- partials/
- public/
- auth/
- staff/
- customer/
- modules/

Modularizar cuando exista valor real.

No dividir archivos artificialmente.

Evitar código duplicado.

No crear un único styles.css gigante.

No crear un único script.js gigante.

Mantener responsabilidades separadas.

---

# 25. LIGHT / DARK

Ambos temas deben funcionar en:

- Público.
- Login.
- Staff.
- Portal cliente.
- Postventa.
- Facturación.
- Documentos.
- Notificaciones.

Conservar contraste y accesibilidad.

No duplicar templates completos únicamente para cambiar colores.

---

# 26. RESPONSIVE

Validar:

1440×900
1366×768
1024×768
768×1024
390×844

1366×768 es importante para Staff.

En móvil:

- Reorganizar contenido.
- Adaptar navegación.
- Mantener controles accesibles.
- Evitar overflow horizontal.
- Conservar jerarquía visual.
- Evitar texto cortado.

Responsive no significa solamente reducir tamaños.

---

# 27. SISTEMA GLOBAL DE CONTROLES

Utilizar componentes consistentes:

- Input.
- Textarea.
- Select.
- Checkbox.
- Radio.
- Switch.
- Search.
- Date.
- Datetime.
- File.
- Buttons.
- Input groups.

Estados:

- Default.
- Hover.
- Focus-visible.
- Active.
- Disabled.
- Readonly.
- Error.
- Success.

Mantener HTML semántico.

Preservar navegación por teclado.

No reemplazar controles nativos con soluciones JavaScript innecesariamente complejas.

---

# 28. BÚSQUEDA UNIVERSAL Y VINOVA ASSIST

Conservar las funcionalidades existentes.

Integrar las nuevas entidades con filtros y permisos reales.

La búsqueda universal puede incluir:

- Clientes.
- Vehículos.
- Ventas.
- Facturas.
- Documentos.
- Servicios.
- Cotizaciones.

Siempre:

AUTORIZAR
→ FILTRAR CONSULTA
→ DEVOLVER RESULTADO SEGURO

Nunca recuperar datos privados y ocultarlos solamente en frontend.

VINOVA Assist V1 continúa siendo determinista.

No incorporar dependencia obligatoria de LLM externo.

No permitir acciones destructivas sin autorización.

---

# 29. DATOS Y MIGRACIONES

Preservar los datos existentes.

No asumir una base vacía.

Usar migraciones Django hacia adelante.

No reinicializar IDs.

No borrar registros históricos.

No crear migraciones destructivas sin autorización.

Cuando corresponda:

- Schema migration.
- Data migration.
- Backfill.
- Constraints.
- Índices.
- Validación.
- Pruebas.

Un cambio de titularidad no debe destruir el historial técnico del vehículo.

Una actualización de identificación no debe romper relaciones.

---

# 30. BACKUP, TRANSFER Y ACTUALIZACIONES

Conservar la arquitectura existente.

Distinguir:

BACKUP
TRANSFER
UPDATE

No son equivalentes.

## Backup

Recuperación de datos e instalaciones.

## Transfer

Traslado de estado entre servidores.

## Update

Actualización del software.

No afirmar rollback seguro sin un procedimiento de restauración validado.

Django no debe recibir privilegios root o Docker para actualizar el servidor.

Mantener el updater privilegiado fuera del procesamiento web normal.

Update Center permanece como interfaz de estado y consulta según su implementación actual.

No crear botones de actualización falsos.

---

# 31. RENDIMIENTO

Evitar consultas N+1.

Utilizar apropiadamente:

- select_related.
- prefetch_related.
- aggregates.
- pagination.
- índices.
- límites de resultados.
- filtros del lado del servidor.

Aplicar especialmente a:

- Clientes.
- Vehículos.
- Búsqueda Staff.
- Mantenimientos.
- Facturas.
- Dashboards.
- Notificaciones.
- Búsqueda universal.

Pensar en bases de datos con miles de registros.

No enviar expedientes completos al navegador si no son necesarios.

---

# 32. ACCESIBILIDAD

Mantener:

- HTML semántico.
- Labels.
- Accessible names.
- Navegación por teclado.
- Focus-visible.
- Contraste.
- Escape en modales.
- Gestión de foco.
- Reduced motion.
- Estados accesibles.

Los componentes deben ser utilizables sin mouse cuando corresponda.

---

# 33. PRUEBAS

Antes de cerrar una fase ejecutar las pruebas pertinentes:

- Django check.
- Pruebas unitarias.
- Pruebas de integración.
- Pruebas de permisos.
- Pruebas de sucursales.
- Pruebas de clientes.
- Pruebas de propiedad de vehículos.
- Pruebas de búsqueda.
- Pruebas de facturación.
- Pruebas de PDF.
- Pruebas de almacenamiento.
- Pruebas de documentos privados.
- Pruebas de notificaciones.
- Pruebas de módulos OFF.
- Pruebas de migración.
- Linters.
- Playwright cuando aplique.

Verificar Light/Dark.

Verificar responsive.

No declarar PASS sin ejecutar realmente la prueba.

No presentar como funcional:

- Un botón falso.
- Un endpoint placeholder.
- Una factura inventada.
- Un cálculo hardcodeado.
- Una API sin conexión real.
- Una autorización simulada.

---

# 34. QA VISUAL

Distinguir:

TECHNICAL_UI_STATUS

de:

VISUAL_APPROVED

Las pruebas automatizadas pueden acreditar un estado técnico.

Solamente el usuario puede aprobar visualmente.

No marcar VISUAL_APPROVED: YES sin autorización explícita.

---

# 35. SEGURIDAD GIT

Antes de modificar:

1. Identificar rama.
2. Identificar HEAD.
3. Revisar estado Git.
4. Revisar cambios existentes.
5. Preservar trabajo ajeno.

## Prohibido

git reset --hard
git clean
git push --force
git push --force-with-lease
docker compose down -v

No hacer push.

No ejecutar operaciones destructivas equivalentes.

No revertir trabajo ajeno sin autorización.

Crear commits locales coherentes.

Utilizar staging selectivo.

No ejecutar `git add .` indiscriminadamente.

No incorporar web_carros/ en commits.

---

# 36. ARCHIVOS PRIVADOS

No inspeccionar, modificar, mostrar ni versionar:

- Credenciales.
- Tokens.
- API keys.
- Contraseñas.
- Certificados.
- Sesiones.
- Bases de datos reales.
- Archivos privados de usuarios.
- Respaldos reales.
- Datos personales innecesarios.

Ignorar completamente el archivo personal protegido `nd.txt`.

No inspeccionarlo, modificarlo, moverlo, eliminarlo ni reportar su contenido.

No borrar ni modificar `tilin/` sin autorización.

No exponer valores de archivos .env.

No incluir secretos en documentación o logs.

---

# 37. REGLA DE HERRAMIENTAS

No permitir que Codex y OpenCode modifiquen simultáneamente el mismo repositorio.

Puede utilizarse una herramienta para inspección mientras otra ejecuta únicamente si no existe riesgo de cambios concurrentes, pero se debe preferir un único agente editor.

No ejecutar operaciones contradictorias sobre Git.

---

# 38. CRITERIOS DE CIERRE DE FASE

Una fase NO está completa únicamente porque:

- Se escribió código.
- Se creó una plantilla.
- Se creó una migración.
- Se ejecutó un test aislado.
- Se realizó un commit.

Debe existir:

IMPLEMENTACIÓN
+
VALIDACIÓN
+
SEGURIDAD
+
PRUEBAS
+
CORRECCIÓN
+
DOCUMENTACIÓN
+
CHECKPOINT

Solo entonces consumir la fase.

---

# 39. INFORME POR FASE

Al cerrar cada fase entregar un informe breve con:

1. Fase y estado.
2. Referencia original investigada.
3. Funcionalidades implementadas.
4. Diferencias justificadas.
5. Modelos o migraciones.
6. Seguridad y permisos.
7. Pruebas ejecutadas.
8. Fallos pendientes.
9. Commit local.
10. Próxima fase.
11. Punto exacto de reanudación.

No producir informes innecesariamente extensos.

La prioridad es continuar implementando.

---

# 40. APROBACIÓN FINAL

No declarar el rediseño terminado hasta verificar:

- Auditoría completa.
- Matriz funcional.
- Clientes y cédula/RUC.
- Búsqueda Staff.
- Fotos de perfil.
- Garaje digital.
- Vinculación segura.
- Portal del cliente.
- Postventa.
- Manuales.
- Facturación.
- PDFs.
- Documentos.
- Notificaciones.
- Mapas.
- Storage externo o bloqueos documentados.
- Sitio público reorganizado.
- Permisos.
- Módulos ON/OFF.
- Migraciones.
- Pruebas.
- Responsive.
- Light/Dark.
- Ausencia de regresiones críticas conocidas.

Mantener:

PUSH_AUTHORIZED: NO
VISUAL_APPROVED: NO
FINAL_HUMAN_REVIEW: PENDING

El usuario autoriza la revisión final.

---

# 41. ORDEN DE AUTORIDAD

En caso de contradicción:

1. Instrucción actual explícita del usuario.
2. Restricciones de seguridad.
3. Iniciativa activa.
4. Reglas permanentes.
5. Estado verificado del código.
6. Tests.
7. Documentación vigente.
8. Documentación histórica.

Una iniciativa cerrada no debe bloquear la nueva iniciativa.

Una fase histórica no debe repetirse sin justificación.

---

# 42. PRINCIPIO FINAL

VINOVA PRO debe ser más potente sin volverse más difícil de utilizar.

Cada funcionalidad debe tener:

- Una finalidad empresarial real.
- Un responsable.
- Datos persistentes.
- Relaciones coherentes.
- Permisos correctos.
- Trazabilidad.
- Pruebas.
- Una interfaz clara.

No construir una colección de pantallas aisladas.

Construir un sistema integrado para operaciones reales de una concesionaria automotriz.

## ORDEN PERMANENTE

TRABAJAR AUTÓNOMAMENTE.

CONTINUAR ENTRE FASES.

NO PEDIR CONFIRMACIONES TRIVIALES.

NO PERDER PROGRESO.

NO HACER PUSH.

NO MODIFICAR LA REFERENCIA web_carros/.

CONSERVAR LA ARQUITECTURA DJANGO.

IMPLEMENTAR CON SEGURIDAD.

PROBAR ANTES DE DECLARAR ÉXITO.

ACTUALIZAR AGENTS.md DESPUÉS DE CADA FASE.

CONTINUAR HASTA COMPLETAR LA HOJA DE RUTA O ENCONTRAR UN BLOQUEO REAL.