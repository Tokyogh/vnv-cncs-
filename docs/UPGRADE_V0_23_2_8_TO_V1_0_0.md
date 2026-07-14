# Actualización de Vinova Pro v0.23.2.8 a v1.0.0

## Antes de actualizar

1. Realiza un backup verificado de PostgreSQL y de los archivos privados.
2. Conserva `.env`, `media/`, `private/`, certificados, claves SRI y configuraciones externas.
3. Anota la imagen o ZIP anterior para poder volver atrás.
4. Detén los servicios sin borrar volúmenes:

```bash
docker compose down --remove-orphans
```

No ejecutes `docker compose down -v`.

## Aplicación recomendada

1. Descomprime v1.0.0 en una carpeta nueva.
2. Copia desde la instalación anterior únicamente la configuración y los datos conservados.
3. No copies `.git`, caches, `staticfiles`, logs, bases SQLite, reportes QA históricos ni scripts de hotfix antiguos.
4. Revisa las variables nuevas o documentadas comparando `.env.example` y `.env.production.example` con tu `.env`.
5. Construye las imágenes y aplica migraciones:

```bash
docker compose build
docker compose run --rm web python manage.py migrate --noinput
docker compose run --rm web python manage.py collectstatic --noinput
docker compose up -d
```

Adapta el nombre del servicio `web` si tu Compose personalizado usa otro.

## Verificación

```bash
docker compose ps
docker compose logs --tail=200 web
```

Comprueba healthchecks, login, dashboard, documentos privados, colas Celery y backups. Para QA aislado en Windows:

```bat
scripts\qa-full.cmd
scripts\qa-release.cmd
```

## Secretos

No cambies `SECRET_KEY` ni `VINOVA_API_TOKEN_PEPPER` durante la actualización. Cambiarlos puede invalidar sesiones, TOTP, firmas, datos cifrados y tokens existentes.
