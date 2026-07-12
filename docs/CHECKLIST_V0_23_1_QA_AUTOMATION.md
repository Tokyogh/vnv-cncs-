# Checklist v0.23.1 — Automatización QA

## Instalación

- [ ] Conservar `.env`, PostgreSQL, `media`, `private` y certificados.
- [ ] Copiar el proyecto completo de v0.23.1.
- [ ] Construir imágenes.
- [ ] Aplicar migraciones.
- [ ] Ejecutar `seed_roles`.
- [ ] Ejecutar `seed_api_scopes`.
- [ ] Ejecutar `seed_help_center`.

## Infraestructura QA

- [ ] Validar `docker-compose.qa.yml`.
- [ ] Confirmar servicios `qa_db`, `qa_redis`, `qa_runner` y `qa_worker`.
- [ ] Confirmar cola `qa` y Worker con concurrencia 1.
- [ ] Confirmar que los reportes usan almacenamiento privado.
- [ ] Confirmar que Nginx no monta ni sirve `/private/`.

## Permisos

- [ ] Auditor puede ver y no ejecutar.
- [ ] Administrador general puede ver y ejecutar.
- [ ] Usuario sin permisos recibe 403.
- [ ] Cliente no ve la navegación QA.
- [ ] API de servicio no puede iniciar ejecuciones.

## Perfiles

- [ ] `quick` termina y genera JSON/HTML.
- [ ] `full` ejecuta OpenAPI y Pytest completo.
- [ ] `release` crea y elimina PostgreSQL temporal.
- [ ] Los seeds son idempotentes.
- [ ] Nginx HTTP/HTTPS valida.
- [ ] JavaScript valida con Node.
- [ ] ZIP temporal es limpio y tiene SHA-256.

## Evidencia

- [ ] Historial visible en `/dashboard/quality/`.
- [ ] Detalle muestra controles y duración.
- [ ] Reportes descargables solo con permiso.
- [ ] Salida sensible saneada.
- [ ] Auditoría registra inicio y finalización.
