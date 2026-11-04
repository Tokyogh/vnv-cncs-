# F20 — Estado activo

## Estado inicial

- **Fase:** F20.0–F20.2 cerradas; comunicaciones F20.3 implementadas y verificadas; seguridad de archivos en curso.
- **Rama:** `integration/lite-pro`.
- **HEAD inicial:** `7e8c779f491f4dd917d371a1dda66a0091b57dea`.
- **Upstream inicial:** siete commits por detrás del HEAD local y cero commits exclusivos remotos.
- **Cambios locales preexistentes:** `.gitignore`, `AGENTS.md` y eliminación de `docs/ui/reference-v2.png`.
- **Exclusiones:** `web_carros/`, comercial, instalador F18, main, merge y despliegue.

## Avances

- Leído el encargo F20 completo y verificados rama, remotos, upstream y estado.
- Auditado el rango pendiente: siete commits, sin cambios nuevos en
  `web_carros/` ni `nd.txt`, sin secretos detectados por Gitleaks y sin blobs
  ejecutables gigantes.
- Detectado que `nd.txt` ya estaba rastreado tanto en el HEAD local como en el
  remoto histórico. Se retiró solo del índice actual, conservando el archivo
  local ignorado y sin reescribir historial.
- Creado respaldo local ignorado del `AGENTS.md` previo a F20.
- Consolidada la versión compacta del propietario con SRI opcional, formato VNV
  real, línea base F16–F19 y rotación de credenciales históricas.
- Publicación fast-forward completada en `origin/integration/lite-pro`; local y
  remoto quedaron sincronizados en `a4e179f1743dc9be726828a8d5e1fd3362f0a9c0`.
- Clasificadas comunicaciones, citas, WhatsApp, archivos, onboarding, finanzas,
  inventario, SRI, responsive y Strix en `01-inventario-capacidades.md`.
- Revisada Strix 1.7.0 (Apache-2.0): no se ejecuta sin credencial LLM QA,
  proveedor aprobado y política explícita de transferencia de datos.
- Extendidas las notificaciones con vista previa, entregas externas idempotentes,
  preferencias de correo/WhatsApp, consentimiento promocional, reintentos
  acotados, recuperación por Celery y callbacks HMAC anti-replay.
- Correo y WhatsApp permanecen desactivados por defecto. QA utiliza únicamente
  el adaptador en memoria; no se contactaron destinatarios ni proveedores reales.
- Verificación focalizada: 27 pruebas aprobadas y una omitida por condición de
  entorno; `manage.py check`, migraciones y Ruff sin errores.

## Bloqueos y límites

- Las credenciales anotadas históricamente deben rotarse; un commit de borrado
  no elimina blobs de commits anteriores.
- La referencia visual móvil no está disponible como imagen independiente en
  el contexto actual; la comparación exacta queda pendiente si no aparece un
  recurso accesible durante el inventario.

## Próxima acción

Implementar la cuarentena e inspección modular de archivos sin reemplazar las
validaciones existentes ni liberar contenido pendiente o fallido.
