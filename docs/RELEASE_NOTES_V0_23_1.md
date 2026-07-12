# Release notes — Vinova Pro v0.23.1

## Añadido

- QA Bot con perfiles `quick`, `full` y `release`.
- Historial de ejecuciones y controles.
- Panel `/dashboard/quality/`.
- API interna de sesión `/api/v1/quality/`.
- Cola Celery exclusiva `qa`.
- Worker QA aislado y concurrencia 1.
- PostgreSQL y Redis temporales para pruebas.
- Reportes JSON y HTML privados.
- Validación automática de seeds, Nginx, JavaScript y ZIP.
- Scripts de un comando para PowerShell, Linux y WSL.
- Permisos `quality.view` y `quality.run`.
- Manual y checklist en el Centro de ayuda.
- Cierre automático de ejecuciones abandonadas.
- Retención configurable de evidencia privada, conservando el historial resumido.

## Seguridad

- No se aceptan comandos arbitrarios.
- `subprocess` se ejecuta sin shell.
- Perfiles y pasos están definidos en código.
- API de ejecución solo por sesión y CSRF.
- Clientes API de servicio bloqueados.
- Host PostgreSQL QA limitado por allowlist.
- Bases temporales con nombre validado y eliminación automática.
- Código montado en solo lectura dentro del runner/worker.
- Reportes en almacenamiento privado, salida saneada y descargas auditadas con CSP restrictiva.

## Compatibilidad

- Actualización directa desde v0.23.
- Una migración nueva para las tablas QA.
- Sin cambios destructivos en modelos empresariales.
- Sin cambios en `SECRET_KEY` ni `VINOVA_API_TOKEN_PEPPER`.
- Sin nuevo módulo empresarial y sin avance a v1.0.
