# Actualización y mantenimiento técnico

> **Propósito.** Define upgrade, migraciones, validación y rollback para
> Operaciones y desarrollo. Aplica a instalaciones existentes; no sustituye un
> backup verificado ni autoriza saltar staging. **Estado:** vigente.

El contrato normativo de versiones, migraciones, upgrade y rollback está en `docs/LIFECYCLE.md`. Consulte el estado
real de la instalación con `python manage.py show_vinova_lifecycle --json`; no infiera el schema de base de datos a
partir de `VINOVA_PRODUCT_VERSION` ni trate el formato de backup/transfer como versión del producto.
La separación de privilegios, el manifest firmado y el flujo del agente externo están en
`docs/UPDATE_ARCHITECTURE.md`.

## Antes de actualizar

1. Probar el release en staging.
2. Crear y verificar un backup de base de datos y archivos privados.
3. Registrar la versión y la imagen actualmente desplegadas.
4. Revisar migraciones con `python manage.py migrate --plan`.
5. Confirmar que el release declara compatibilidad y una ruta de migración desde la versión instalada.
6. Verificar `requirements/production.lock` con `pip-audit`, construir con hashes y escanear las imágenes por digest.

## Actualización

```bash
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml run --rm web python manage.py migrate --noinput
docker compose -f docker-compose.prod.yml run --rm web python manage.py seed_roles
docker compose -f docker-compose.prod.yml run --rm web python manage.py seed_api_scopes
docker compose -f docker-compose.prod.yml run --rm web python manage.py seed_help_center
docker compose -f docker-compose.prod.yml up -d
```

No use `docker compose down -v`. Conserve `.env`, media, private, certificados, backups y volúmenes.

## Verificación

```bash
docker compose -f docker-compose.prod.yml exec web python manage.py migrate --check
docker compose -f docker-compose.prod.yml exec web python manage.py check
docker compose -f docker-compose.prod.yml exec web python manage.py check_celery
```

Ejecute después el smoke de lectura. Si falla una migración, no altere manualmente la tabla ni marque la migración como aplicada: preserve logs y restaure primero en un entorno aislado.

El downgrade no está garantizado. El rollback soportado consiste en restaurar un backup verificado del conjunto
compatible de código, base y archivos; no en revertir migraciones a ciegas.

## Mantenimiento

- Actualice dependencias e imágenes de forma selectiva, con revisión de changelog, CVE, CISA KEV, EPSS, lock/hash, SBOM y regresión.
- Pruebe migraciones desde una base limpia y desde una copia restaurada.
- Rote credenciales mediante el procedimiento siguiente; no cambie `SECRET_KEY` o `VINOVA_API_TOKEN_PEPPER` accidentalmente.

## Rotación por exposición histórica / Historical exposure rotation

Este procedimiento es obligatorio cuando una credencial real pudo quedar en
un archivo, commit, respaldo, captura, chat o sistema externo. Borrar el valor
o aprobar Gitleaks no revoca el secreto. Si no existe evidencia legítima de
rotación, el gate D-010 permanece `BLOCKED EXTERNAL`.

1. El Owner u Operaciones crea un incidente privado y un inventario redactado:
   tipo de secreto, proveedor, entorno, alcance, fecha de exposición y
   responsable. Nunca copie el valor al ticket o al repositorio.
2. Contenga primero: desactive la credencial anterior, revoque sesiones o
   tokens derivados y restrinja temporalmente el acceso afectado. Preserve
   logs y evidencia; no reescriba el historial como sustituto de la revocación.
3. Genere el reemplazo en el proveedor o almacén de secretos autorizado con
   mínimo privilegio. Para base de datos, SMTP, Meta/WhatsApp, S3/Cloudinary,
   SRI, webhooks y API, pruebe el reemplazo en staging antes de retirar el
   anterior cuando el proveedor permita solapamiento seguro.
4. Trate `SECRET_KEY` como una rotación disruptiva: invalida firmas y sesiones;
   programe ventana, cierre sesiones y verifique cookies, enlaces y tokens.
   Rotar `VINOVA_API_TOKEN_PEPPER` invalida tokens API; emita credenciales
   nuevas y confirme la revocación de las antiguas.
5. Actualice sólo el gestor de secretos o configuración del entorno. Reinicie
   los servicios mínimos, ejecute `check --deploy`, smoke autenticado y pruebas
   de cada integración sin registrar cabeceras, cuerpos ni valores sensibles.
6. Adjunte al incidente evidencia redactada del proveedor: identificador no
   secreto, fecha, actor, estado revocado/rotado y resultado del smoke. Un
   responsable distinto valida que la credencial anterior ya no autentica.
7. Cierre D-010 únicamente cuando todas las entradas del inventario tengan
   evidencia o estén demostrablemente catalogadas como sintéticas/no secretas.

**EN.** For every potentially real historical credential, revoke the old
value, issue a least-privilege replacement through the authorized secret
store, validate it in staging, prove that the old value no longer authenticates,
and retain redacted provider evidence. Repository cleanup and a clean scanner
result do not constitute rotation evidence.
