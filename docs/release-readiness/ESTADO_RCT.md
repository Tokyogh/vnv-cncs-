# RCT — Checkpoint activo / Active checkpoint

> **Propósito.** Punto único de reanudación de la misión RCT de refinamiento,
> optimización y certificación final. Está dirigido a desarrollo, QA, Seguridad
> y Operaciones; no sustituye evidencias históricas ni autoriza producción.

Actualizado: 2026-11-20. Rama: `integration/lite-pro`.

## Estado de bloques / Block status

| Bloque | Estado | Resultado o siguiente control |
|---|---|---|
| RCT-00 Inventario y medición | PASS | Inventario selectivo y línea base local registrados abajo |
| RCT-01 GA4 y privacidad | PASS | OFF por defecto, consentimiento, CSP/RBAC y E2E multibrowser verificados |
| RCT-02 Multimedia y Open Graph | IN_PROGRESS | Medir y reutilizar el pipeline y `ui_assets` existentes |
| RCT-03 Frontend y UX | PENDING | Comparar carga, accesibilidad y anchos solicitados |
| RCT-04 Backend e infraestructura | PENDING | Optimizar únicamente cuellos medidos |
| RCT-05 Facturación centralizada | PENDING | Consolidar la navegación y validar una sola operación económica |
| RCT-06 Usuarios verificados | PENDING | Derivar la insignia desde evidencia existente |
| RCT-07 Claridad | PENDING | Auditar terminología de flujos afectados |
| RCT-08 Documentación | PENDING | Crear el único `INDICE.md` y actualizar referencias vigentes |
| RCT-09 Seguridad | PENDING | Refrescar Trivy y reevaluar D-025; repetir gates de seguridad |
| RCT-10 Certificación | PENDING | Candidato, regresión integral, E2E y responsive |
| RCT-11 Cierre | PENDING | Matriz, publicación segura y veredicto condicionado |

## RCT-00 — Evidencia de partida

- Git: `f12d167023b3ad8442088f902324afba9365cbf3`, upstream
  `origin/integration/lite-pro`, divergencia `0/0`.
- Cambios del propietario preservados y excluidos de commits RCT:
  `.gitignore`, `AGENTS.md` y eliminación de `docs/ui/reference-v2.png`.
- `AGENTS.md` reemplazado por el propietario: revisado; contiene el alcance y
  los controles RCT aplicables, por lo que no se modificó.
- Servicios QA locales: PostgreSQL 16, Redis 7, Celery worker/beat y Mailpit
  activos y sanos. No se identificó staging remoto autorizado.
- `python manage.py check`: 0 incidencias. `makemigrations --check --dry-run`:
  sin cambios; el aviso de resolución `db` corresponde a ejecutar el chequeo
  del host fuera de la red Compose.
- Presupuesto SQL con PostgreSQL local: `1 passed`; 24 superficies Staff entre
  20 y 44 consultas. Máximo: analítica 44; inicio 35; reportes 31; clientes y
  facturación 23. Presupuesto vigente: 45 por superficie.
- Recursos fuente propios: 54 CSS / 279.257 bytes; 7 JS / 61.077 bytes;
  41 imágenes estáticas o locales / 3.220.871 bytes. Son tamaños en disco, no
  transferencia comprimida ni RUM.
- Imagen R5.2 histórica presente: 703.159.044 bytes, digest
  `sha256:d920a046b7c917a178adce64000dded6db2a496fed8438eb2fe380871eb2afd7`.
- Disco C: 17.401.802.752 bytes libres al inicio. Docker reportó 18,8 GB en
  imágenes y 12,5 GB de caché de build; no se eliminó evidencia ni volumen.
- LCP, CLS, TBT, transferencia y capturas por los ocho anchos: pendientes de
  una corrida comparable sobre el servidor candidato. No se reutilizan como
  medición RCT los valores históricos de otro commit.

## Inventario funcional resumido

- Privacidad: cookie firmada por versión con categorías separadas, rechazo y
  revocación; todavía no existía carga GA4.
- Empresa: configuración pública editable con permiso `enterprise.manage` y
  auditoría transaccional; es el punto de extensión autorizado para GA4.
- CSP: nonce por respuesta, sin `unsafe-inline` en scripts; dominios externos
  limitados. Debe ampliarse sólo en respuestas públicas con GA4 consentido.
- Catálogo/multimedia: selectores con `select_related`/`prefetch_related`, media
  pública explícita, `ui_assets`, `srcset` y prioridad LCP parcial. Falta un
  pipeline general de variantes para uploads empresariales.
- Facturación/SRI: modelos y servicios existentes para venta, comprobante,
  XML/XSD, firma, SOAP, autorización y RIDE; no crear un sistema paralelo.
- Verificación: evidencia real separada para correo y teléfono, con invalidez
  automática al cambiar el dato. No existe todavía una política central de
  «perfil verificado» ni su insignia accesible.

## Archivos activos

`apps/vehicles/`, `templates/vehicles/`, `templates/dashboard/public_home.html`,
`apps/common/templatetags/ui_assets.py`, pruebas focalizadas y este checkpoint.

## RCT-01 — Resultado

- Configuración empresarial auditada con permiso global, `OFF` por defecto,
  identificador `G-` validado y allowlist de eventos no extensible con scripts.
- El servidor exige simultáneamente visitante anónimo, namespace público,
  configuración válida y consentimiento `analytics`; las respuestas privadas
  no amplían CSP ni incluyen metadatos de GA4.
- URL de página sin query string, sin búsquedas libres ni parámetros de
  formularios; Ads, GTM, Meta Pixel y señales publicitarias permanecen fuera.
- La revocación impide nuevas cargas e intenta retirar cookies GA4 de primera
  parte conocidas. La versión del aviso cambió para invalidar decisiones
  anteriores de forma segura.
- QA focal: 44/44. Red E2E aislada: 3/3 en Chromium, Firefox y WebKit; el
  endpoint externo fue interceptado y abortado, y la página siguió operativa.
  No se usó una propiedad real ni se afirma recepción por Google.

## Bloqueos y próxima acción

- `BLOCKED_EXTERNAL`: staging, DNS/TLS, proveedores reales, revisión jurídica,
  beta humana y autorización productiva.
- Próxima acción exacta: medir el pipeline multimedia real, implementar sólo
  variantes públicas acotadas e idempotentes que reduzcan transferencia, y
  añadir Open Graph dinámico sin exponer originales o recursos privados.

**EN.** This is the sole active RCT resume point. Evidence remains local and
does not imply provider reception, legal approval, staging approval, or
production readiness.
