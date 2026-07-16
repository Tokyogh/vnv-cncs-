# Configuración de seguridad — Vinova Pro v1.0.1

- Generar `SECRET_KEY` y `VINOVA_API_TOKEN_PEPPER` independientes, aleatorios y exclusivos por entorno.
- No rotar el pepper en una instalación con tokens vigentes sin plan de invalidación.
- Mantener `VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS=False`.
- Exponer únicamente Nginx; PostgreSQL, Redis, web y Celery permanecen en la red interna.
- Mantener OpenAPI privado fuera del desarrollo local.
- Usar TLS válido, cookies Secure, CSRF trusted origins exactos y proxy headers solo detrás de un proxy controlado.
- No incluir `.env`, certificados, reportes, bases de datos, media, private, logs o backups en Git ni en el ZIP.
- Revisar periódicamente dependencias, imágenes de contenedor y secretos filtrados.
