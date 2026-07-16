# Preparación para producción — Vinova Pro v1.0.1

## Gate de entrada

Producción requiere staging aprobado, backup verificado, rollback ensayado, secretos rotados y aprobación explícita del responsable del despliegue.

## Checklist

- Infraestructura dimensionada y monitoreada.
- PostgreSQL con backups externos y restauración probada.
- Redis protegido y no expuesto públicamente.
- Almacenamiento privado externo o volumen persistente protegido.
- SMTP, Sentry y alertas operativas configurados.
- TLS público válido; HSTS elevado gradualmente después de verificar subdominios.
- `DEBUG=False`, OpenAPI privado, cookies Secure y proxy headers correctos.
- Cuenta técnica de smoke preexistente y con permisos mínimos.
- Runbook de incidente y contacto operativo definidos.

## Smoke permitido en producción

Solo lectura: público, TLS, health, auth, assets, navigation, security y accessibility. Se prohíben creaciones, inventario, ventas, facturas, documentos y cualquier POST destructivo.
