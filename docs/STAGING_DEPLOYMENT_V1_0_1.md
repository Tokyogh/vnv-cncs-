# Despliegue de staging — Vinova Pro v1.0.1

## Alcance

Esta guía prepara un entorno de staging cercano a producción. No equivale a una aprobación de staging hasta ejecutar las comprobaciones sobre un dominio HTTPS real.

## Requisitos

- Docker Engine y Docker Compose v2.
- DNS del subdominio de staging apuntando al servidor.
- Certificado TLS válido en `docker/nginx/certs/fullchain.pem` y `privkey.pem`.
- Secretos exclusivos de staging.
- PostgreSQL 16 y Redis 7 locales mediante el perfil `local-db`, o servicios administrados mediante `DATABASE_URL` y `REDIS_URL`.

## Procedimiento

```bash
cp .env.staging.example .env.staging
# editar sin versionar
./scripts/staging-preflight.sh .env.staging https://staging.example.com
./scripts/deploy-staging.sh .env.staging
./scripts/validate-staging.sh https://staging.example.com .env.staging
```

PowerShell usa los scripts equivalentes `.ps1`.

## Controles obligatorios

1. `DEBUG=False` y documentación API privada.
2. Cookies Secure, redirección HTTPS y proxy headers.
3. HSTS corto en staging; sin subdominios ni preload.
4. Migraciones y `collectstatic` ejecutados por `app_init`.
5. PostgreSQL, Redis, web, worker, beat y Nginx saludables.
6. Smoke de lectura aprobado.
7. Smoke con escritura y cleanup aprobado dos veces antes del cierre.

No usar `docker compose down -v` durante actualizaciones o rollback.
