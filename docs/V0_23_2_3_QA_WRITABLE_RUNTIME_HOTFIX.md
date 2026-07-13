# Vinova Pro v0.23.2.3 — Hotfix de runtime escribible para QA

## Objetivo

Corregir los fallos detectados por el primer perfil `full` ejecutado correctamente en Docker Desktop después de v0.23.2.2.

El arranque aislado de PostgreSQL, Redis y el runner ya era correcto. Los controles fallaban porque el usuario no root del contenedor intentaba escribir cachés y evidencia dentro de `/app`, que se conserva como código de solo lectura, y porque `.dockerignore` excluía accidentalmente `.env.production.example` del contexto de construcción.

## Correcciones

- `.env.production.example` vuelve a formar parte del contexto Docker QA sin incluir `.env` real.
- Ruff usa una caché escribible bajo `/tmp/vinova-qa-cache/ruff`.
- Pytest usa una caché escribible bajo `/tmp/vinova-qa-cache/pytest`.
- OpenAPI se genera bajo `/tmp/vinova-qa-runtime/openapi.yaml`.
- Playwright y su evidencia temporal usan `/tmp/vinova-qa-runtime/e2e-*`.
- El recolector de evidencia E2E admite rutas fuera del árbol de código y las archiva con nombres seguros.
- El modo QA empresarial aplica la misma separación de código y runtime.
- El runner CLI continúa usando PostgreSQL y Redis temporales, sin acceder a la base empresarial.

## Seguridad

El cambio no vuelve escribible `/app`, no monta el socket Docker, no incluye `.env`, no publica puertos QA y no cambia los datos empresariales. Solo las carpetas temporales y el volumen privado de reportes son escribibles.

## Compatibilidad

- Base: v0.23.2.2.
- Sin migraciones nuevas.
- Sin variables obligatorias nuevas en `.env`.
- Compatible con los perfiles `quick`, `full` y `release`.
