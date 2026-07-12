# Checklist v0.23 — Estabilización previa al release

## Antes de actualizar

- [ ] Crear un backup completo y verificar su SHA-256.
- [ ] Registrar la versión o commit de v0.22 para rollback.
- [ ] Conservar `.env`, `media/`, `private/`, certificados y volúmenes.
- [ ] Confirmar que `SECRET_KEY` y `VINOVA_API_TOKEN_PEPPER` no cambian.
- [ ] No usar `docker compose down -v`.

## Código y base de datos

- [ ] Ejecutar `python manage.py check`.
- [ ] Ejecutar `python manage.py makemigrations --check --dry-run`.
- [ ] Ejecutar `python manage.py migrate`.
- [ ] Ejecutar `seed_roles` dos veces sin duplicados ni errores.
- [ ] Ejecutar `seed_api_scopes` dos veces sin duplicados ni errores.
- [ ] Ejecutar `seed_help_center` dos veces sin pérdida de progreso.
- [ ] Confirmar que usuarios, empresa, sucursales, vehículos y datos existentes permanecen.

## Validación automática

- [ ] Ejecutar Ruff sobre el proyecto.
- [ ] Ejecutar pytest completo.
- [ ] Generar y validar OpenAPI v1.
- [ ] Ejecutar `check_release_readiness --strict`.
- [ ] Ejecutar `check_release_readiness --database --strict` en una base migrada.
- [ ] Ejecutar `check_celery` con Redis y Worker reales.
- [ ] Validar Compose y Nginx en Docker Desktop/WSL.

## Navegación y permisos

- [ ] Revisar sitio público, login, perfil y salida.
- [ ] Revisar sidebar y breadcrumbs por cada rol base.
- [ ] Confirmar que clientes no entran al área interna ni al Centro de ayuda.
- [ ] Confirmar alcance por sucursal con usuarios de uno y varios roles.
- [ ] Probar exportaciones, documentos privados, backups, privacidad e integraciones con permisos permitidos y denegados.
- [ ] Confirmar que enlaces no autorizados no aparecen y el backend sigue respondiendo 403/404 según diseño.

## Accesibilidad y UX

- [ ] Navegar cabecera, sidebar, formularios y modal solo con teclado.
- [ ] Confirmar foco visible y enlace “Saltar al contenido”.
- [ ] Abrir y cerrar modal vehicular con Enter, Escape y clic exterior.
- [ ] Cambiar pestañas del modal con flechas, Inicio y Fin.
- [ ] Revisar textos alternativos de imágenes cargadas por la empresa.
- [ ] Revisar formularios con errores, estados vacíos, alertas, tablas y paginación.
- [ ] Probar vistas imprimibles de ayuda, facturas y reportes.
- [ ] Probar viewport móvil y escritorio.

## Seguridad

- [ ] Confirmar CSP sin errores funcionales en la consola del navegador.
- [ ] Confirmar que `/private/` responde 404 desde Nginx.
- [ ] Confirmar CSRF en formularios y acciones HTMX.
- [ ] Probar 2FA, recuperación, cambio de contraseña y revocación de sesiones.
- [ ] Confirmar que OpenAPI no es pública en producción salvo decisión explícita.
- [ ] Probar bloqueo SSRF de webhooks a localhost y redes privadas.
- [ ] Revisar que logs no contengan tokens, contraseñas, certificados ni payloads sensibles.

## Docker, Celery y continuidad

- [ ] `db`, `redis`, `web`, `celery_worker`, `celery_beat` y `nginx` saludables según el entorno.
- [ ] Solo una instancia de Celery Beat.
- [ ] Worker consume `default`, `backups` y `webhooks`.
- [ ] Las cuatro tareas críticas aparecen registradas.
- [ ] Crear un backup de prueba y confirmar task ID, modo asíncrono, manifiesto y SHA-256.
- [ ] Verificar el backup y ensayar restauración en un entorno aislado.
- [ ] Confirmar que el backup no se incluye a sí mismo.

## Cierre

- [ ] Extraer el ZIP final en una carpeta limpia.
- [ ] Verificar el checksum del ZIP.
- [ ] Confirmar que no contiene `.env`, Git, SQLite, logs, backups, certificados ni archivos privados.
- [ ] Registrar resultados, pendientes y responsable de la prueba piloto.
- [ ] No etiquetar v1.0 hasta autorización expresa.
