# Evidencia de validación — Vinova Pro v1.0.0

La autorización de v1.0.0 se basa en la ejecución final de release completada el 14 de julio de 2026 sobre el código consolidado de v0.23.2.8, antes del cambio exclusivamente nominal de versión.

## Resultado final

- Perfil: `release`.
- Estado: `passed`.
- `release_ready`: `true`.
- Controles: 17 aprobados, 0 advertencias, 0 fallos.
- E2E: 30 aprobados, 0 fallidos, 0 omitidos.
- Navegadores: Chromium, Firefox y WebKit.
- Pytest: 228 aprobados; 10 E2E omitidos intencionalmente dentro del Pytest general.
- PostgreSQL QA: aislado y no retenido.
- Migraciones: aprobadas.
- Seeds: idempotentes.
- OpenAPI: válido.
- Nginx HTTP/HTTPS: plantillas válidas.
- JavaScript: sintaxis válida.
- Empaquetado: limpio y con checksum.

## Identificador de evidencia

Run ID validado: `e51a60da5ad344cc820b444692702e2a`.

Los reportes privados de QA no se incluyen en el ZIP público de distribución. Deben conservarse aparte como evidencia interna.

## Alcance del cambio de versión

El paso de `0.23.2.8` a `1.0.0` actualiza identificadores de producto, OpenAPI, assets, imágenes Docker, Sentry y documentación. No introduce migraciones, modelos ni cambios funcionales posteriores a la ejecución release aprobada.
