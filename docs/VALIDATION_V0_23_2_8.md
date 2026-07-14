# Evidencia de validación — Vinova Pro v0.23.2.8

## Ejecutado en el entorno disponible

- Ruff: aprobado.
- Django check: aprobado.
- `makemigrations --check --dry-run`: sin cambios.
- `check_release_readiness --strict`: 9 verificaciones aprobadas y 62 archivos requeridos presentes.
- OpenAPI v1: generado y validado.
- `check --deploy` con secretos efímeros de prueba: aprobado.
- Dependencias: sin requisitos rotos.
- JavaScript: sintaxis válida.
- Nginx HTTP y HTTPS: plantillas válidas.
- Pytest por grupos: 234 pruebas aprobadas.
- E2E fuera del runner: 10 omitidas según diseño.
- Regresiones específicas v0.23.2.8: aprobadas.
- Scripts Bash: sintaxis válida.
- Empaquetado limpio y checksum: verificados al generar la entrega.

## Validación Docker pendiente

El entorno de creación no dispone de Docker. La validación definitiva de Playwright debe ejecutarse en Docker Desktop:

```bat
scripts\vinova-e2e.cmd test_05,test_10
scripts\vinova-qa.cmd full
```

No se declarará `release_ready=true` sin evidencia de 10 E2E aprobados y 9 controles `full` aprobados.
