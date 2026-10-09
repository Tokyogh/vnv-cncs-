# ROADMAP ACTIVO

## Estado

Fase actual: B5 — documentos y manuales privados.
Último bloque validado: B4.
Siguiente acción: auditar los modelos y descargas existentes de documentos, vincularlos al propietario activo y exponer una biblioteca privada sin servir artefactos sensibles mediante `MEDIA_URL`.
Bloqueos: ninguno.
Verificaciones externas pendientes: concurrencia real en PostgreSQL; ciclo Cloudinary y storage privado en staging con credenciales.

## Pendientes

- **B5 — Documentos y manuales.** Biblioteca y descarga autorizada con auditoría. Aceptación: documentos privados sin `MEDIA_URL`, manuales publicados del modelo correcto y transferencia segura.
- **B6 — Facturas.** Listado/detalle, PDF privado idempotente y vínculo documental. Aceptación: un artefacto reproducible por factura y descarga exclusiva del propietario/Staff, sin SRI.
- **B7 — Notificaciones.** Bandeja, contador, lectura, archivo, preferencias y eventos idempotentes. Aceptación: recipients por User/Customer aislados y sin duplicados.
- **B8 — Integración y UX.** Dashboard final, filtros, paginación, accesibilidad, responsive, rendimiento y gates. Aceptación: portal formal completo y módulos desactivados inaccesibles.
- **B9 — Storage.** Cloudinary operativo para avatar y backend privado S3-compatible opcional. Aceptación: configuración reproducible, fallos controlados, secretos protegidos y validación local; staging queda explícito si faltan credenciales.
- **B10 — Importación histórica LITE.** **OMITIDO POR DECISIÓN PENDIENTE.** No importar datos sin autorización adicional; continuar con B11.
- **B11 — Cierre.** Paridad secundaria, suite integral, seguridad horizontal, accesibilidad, rendimiento y documentación operativa. Aceptación: cero fugas horizontales, checks/migraciones limpios y pendientes externos claramente separados.

## Completados

- **B0:** base Customer/garaje/canje estabilizada; checks y migraciones limpias, `vehicles.0007` aplicada en PostgreSQL, 95 pruebas focales locales y 15 pruebas PostgreSQL superadas (incluida carrera de doble canje).
- **B1:** registro configurable, invitación/activación de un solo uso y recuperación anti-enumeración implementados; 94 pruebas de regresión locales y 7 flujos focales PostgreSQL superados; migraciones `accounts.0005` y `enterprise.0002` aplicadas.
- **B2:** `apps.portal` creado con ownership central, dashboard, perfil, avatar, seguridad y configuración responsive; 38 pruebas focales locales y 27 pruebas PostgreSQL superadas, sin migraciones pendientes.
- **B3:** garaje privado con búsqueda, detalle por vínculo activo, VIN enmascarado, multimedia pública autorizada y canje VNV reutilizado; 27 pruebas locales y 28 PostgreSQL superadas, incluida concurrencia y aislamiento.
- **B4:** historial de posventa aislado por propietario y vehículo activo, ampliación operativa de `ServiceOrder`, cancelación justificada y próxima atención manual; 20 pruebas focales locales y 6 pruebas PostgreSQL superadas, con `post_sales.0002` aplicada y sin recordatorios automáticos.
