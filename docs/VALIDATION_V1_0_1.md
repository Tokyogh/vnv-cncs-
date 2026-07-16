# Evidencia de validación — Vinova Pro v1.0.1

## Alcance

Este documento separa la evidencia ejecutada antes de cambiar el identificador de versión de las comprobaciones que deben repetirse después de aplicar v1.0.1.

## Evidencia previa al cambio nominal

### QA interno

El usuario confirmó que `scripts\qa-full.cmd` y `scripts\qa-release.cmd` terminaron correctamente después de la corrección responsive. Los reportes finales aprobados no fueron adjuntados a esta preparación; su estado se registra como confirmación del usuario y no como evidencia inspeccionada.

### Smoke local de lectura

Run: `8893838969ce`

```text
passed=13
warning=3
failed=0
skipped=2
deployment_ready=true
exit_code=0
```

Se validaron liveness, readiness, PostgreSQL, Redis, almacenamiento, navegación privada, seguridad y accesibilidad responsive.

### Smoke demo con escritura y cleanup

Run: `5a4f2b3a3efd`

```text
passed=20
warning=1
failed=0
skipped=1
deployment_ready=true
exit_code=0
resources_cleaned=7
```

Se crearon y neutralizaron cliente, vehículo, artículo de inventario, lead, venta, factura y documento identificados con `SMOKE-5a4f2b3a3efd`.

## Validación obligatoria posterior a la actualización

Las siguientes comprobaciones ya fueron confirmadas por el usuario bajo v1.0.1: `qa-full`, `qa-release` y dos ejecuciones de la matriz local de roles. Deben repetirse si los archivos incorporados en esta entrega se integran en el repositorio y alteran el entorno de ejecución.

Después ejecutar nuevamente el smoke local completo de lectura y el modo demo con escritura y cleanup.

## Criterio de cierre

La versión puede cerrarse únicamente con:

```text
qa-full: failed=0, exit_code=0
qa-release: failed=0, exit_code=0
matriz de roles: aprobada dos veces
smoke lectura: deployment_ready=true, exit_code=0
smoke demo: deployment_ready=true, exit_code=0
cleanup: completo
```

> Validé con las herramientas disponibles y las pruebas realmente ejecutadas se indican de forma explícita. Cualquier comprobación no ejecutada queda marcada como pendiente para el entorno correspondiente.
