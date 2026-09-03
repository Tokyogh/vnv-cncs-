# Cambios incluidos

- Se conservan íntegramente los módulos empresariales, incluidos SRI, BI, CRM, privacidad, auditoría y continuidad.
- HTMX pasa de CDN a archivo estático local, fijado en 2.0.10 y validado con SHA-384.
- El preflight comprueba que la dependencia frontend local exista y sea íntegra antes del build.
- `staticfiles` y `media` usan un grupo compartido con Nginx (GID 101), directorios `2750` y archivos `0640`; no se abren permisos globales.
- `app_init` normaliza permisos después de `collectstatic`.
- El helper HTTP del smoke aplica la política TLS también cuando una URL HTTP redirige a HTTPS.
- `smoke-staging-read.ps1` acepta `-EnvFile`, lee configuración repetible y limita `--insecure-local-tls` a localhost.
- Las tablas de inventario se convierten en tarjetas legibles en teléfonos, manteniendo tabla tradicional en tablet/escritorio.
- Se eliminan únicamente capas responsive recientes contradictorias; no se borra la interfaz ni funcionalidades.
- Se actualizan pruebas para validar comportamiento consolidado en lugar de nombres de hotfix históricos.
