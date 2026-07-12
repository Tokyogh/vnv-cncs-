# Release notes — Vinova Pro v0.23.0

Fecha: 12 de julio de 2026.

## Tipo de entrega

Estabilización previa al release. Compatible con la base funcional y de datos de v0.22; no incorpora un módulo empresarial nuevo y no corresponde todavía a v1.0.

## Correcciones destacadas

- CSP de scripts endurecida y eliminación de scripts/eventos inline en plantillas.
- Sustitución del uso puntual de Alpine por JavaScript propio.
- Modal de vehículo accesible y galería consistente con recursos mixtos.
- Menos consultas en API de usuarios y propiedades de multimedia vehicular.
- Verificación automática de rutas, Celery, Docker/Nginx, archivos de entrega, versiones y storage privado.
- Scripts de validación multiplataforma y empaquetado limpio con SHA-256.
- Limpieza estática segura y documentación de actualización/rollback.

## Base de datos

No hay migraciones nuevas. Se conservan todas las migraciones acumuladas de v0.22.

## Configuración

No se requieren variables nuevas. Los archivos de ejemplo cambian solo para reflejar v0.23 y remarcar que `VINOVA_API_TOKEN_PEPPER` debe ser independiente de `SECRET_KEY`.

## Compatibilidad

- Python de imagen: 3.12.
- Django: 5.2.x.
- PostgreSQL: 16.
- Redis: 7 o compatible.
- Celery: 5.4 o superior dentro del rango instalado.

## Pendientes antes de v1.0

- prueba visual y responsive completa;
- ejecución operativa en Docker Desktop/WSL del usuario;
- prueba con PostgreSQL/Redis/Celery/Nginx reales y datos representativos;
- validación de backup y restauración aislada;
- prueba piloto empresarial;
- autorización explícita para crear v1.0.
