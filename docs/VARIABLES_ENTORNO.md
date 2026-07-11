# Variables de entorno

Ver `.env.example`. Nunca subir `.env` real.

## v0.14 — Notas SRI y secretos

La configuración SRI base se administra visualmente desde `/dashboard/company/sri/`.

Recomendación para producción:

```env
SRI_CERTIFICATE_PASSWORD_SECRET_REF=
```

No guardar claves reales de certificados en el repositorio ni en texto plano. Usar gestor de secretos, variable de entorno segura o mecanismo aprobado por el equipo de infraestructura de la empresa.
