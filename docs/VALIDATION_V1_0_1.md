# Evidencia de validación — Vinova Pro v1.0.1

## Alcance

Este documento separa la evidencia histórica previa al cambio de versión de las comprobaciones finales ejecutadas después de integrar la entrega staging-ready.

## Evidencia histórica previa al cambio nominal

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

Esta ejecución fue realizada antes del cambio nominal a v1.0.1 y se conserva como evidencia histórica.

## Validación final posterior a la integración de v1.0.1

### QA completo

`scripts\qa-full.cmd`: aprobado, confirmado por el usuario después de corregir Ruff en `scripts/check_master_delivery.py`.

### QA de release

`scripts\qa-release.cmd`: aprobado, confirmado por el usuario después de integrar los archivos staging-ready.

### Matriz local de roles

Aprobada en dos ejecuciones, confirmadas por el usuario.

### Smoke local de lectura v1.0.1

Run: `c6c98805adc9`

```text
passed=13
warning=3
failed=0
skipped=2
deployment_ready=true
exit_code=0
```

Advertencias aceptadas por ejecutarse mediante HTTP local:

- HSTS no activo.
- Cookies Secure no exigidas por `--allow-http-local`.
- Swagger/OpenAPI público en configuración local.

Omisiones aceptadas:

- Certificado TLS omitido por `--allow-http-local`.
- Descarga privada omitida porque no existían documentos privados visibles.

### Smoke demo con escritura y cleanup v1.0.1

Run: `38f9e4456e52`

```text
passed=20
warning=1
failed=0
skipped=1
deployment_ready=true
exit_code=0
resources_cleaned=7
```

Controles adicionales confirmados:

```text
negative_stock_blocked=true
duplicate_invoice_blocked=true
invalid_extension_blocked=true
```

Los siete recursos creados quedaron neutralizados:

- cliente: archivado;
- vehículo: archivado;
- artículo de inventario: archivado;
- lead: perdido;
- venta: cancelada;
- factura: anulada;
- documento: archivado.

La neutralización fue comprobada posteriormente mediante consulta directa a los modelos de Django.

## Estado de cierre funcional local

La validación funcional local de Vinova Pro v1.0.1 queda aprobada:

```text
qa-full: aprobado
qa-release: aprobado
matriz de roles: aprobada dos veces
smoke lectura: deployment_ready=true, exit_code=0
smoke demo: deployment_ready=true, exit_code=0
cleanup: 7/7 recursos neutralizados
```

Continúan pendientes:

- despliegue y validación sobre staging real con DNS y TLS públicos;
- validación de servicios externos reales;
- autorización y despliegue de producción.



## Validaciones de preparación ejecutadas sobre la candidata maestra

Resultados reales de esta revisión:

```text
Python py_compile: aprobado
Bash syntax: aprobado
Compose YAML parse (4 archivos): aprobado
Plantillas NGINX HTTP/HTTPS: aprobado con NGINX local 1.26.3
JavaScript syntax: aprobado
check_master_delivery.py: aprobado
check_release_package.py: aprobado
```

Resultados no ejecutables en el entorno actual:

```text
validate-nginx-security.sh: Docker no disponible, exit_code=2
security-scan-trivy.sh: Trivy no disponible, exit_code=2
qa-full.sh: Docker no disponible, exit_code=1
qa-release.sh: Docker no disponible, exit_code=1
```

Los dos últimos comandos conservan la evidencia histórica aprobada indicada anteriormente, pero la candidata modificada debe volver a ejecutar esos gates en el host Docker antes del commit final.

## Cierre de seguridad NGINX preparado el 16 de julio de 2026

La base anterior `nginxinc/nginx-unprivileged:1.27-alpine` resolvía la ejecución non-root, pero el reporte compartido identificó vulnerabilidades `HIGH` y `CRITICAL` corregibles en su Alpine 3.21.

Se actualizó a la base oficial estable NGINX 1.30.4 sobre Alpine 3.24, fijada por digest:

```text
ghcr.io/nginx/nginx-unprivileged:1.30.4-alpine3.24@sha256:dcea25a6593307a74b09e59a47f8695c4d56943750e45add532ae0bf8b24bfd6
```

Validaciones estáticas ejecutadas en esta revisión:

- `FROM` exacto y fijado por digest;
- `USER` final `101:101`;
- ausencia de `apk upgrade`;
- puertos internos `8080/8443`;
- publicación Compose `80:8080` y `443:8443`;
- healthcheck interno sobre `8080`;
- templates HTTP/HTTPS coherentes;
- entrypoint con generación de configuración, `nginx -t` y `exec`;
- exclusión de reportes Trivy y QA del ZIP;
- manifest con estado de seguridad explícito.

Pendiente en un host con Docker:

```text
build --no-cache
confirmación runtime uid=101(nginx)
Trivy misconfig HIGH=0 / CRITICAL=0
Trivy image --ignore-unfixed HIGH=0 / CRITICAL=0
Docker Compose config
smoke de lectura a través de NGINX si la ejecución real evidencia cambios de tráfico
```

La actualización de base reduce el riesgo conocido, pero no se declara el escaneo de imagen aprobado hasta ejecutar el gate y conservar su salida o reportes JSON.

> Validé con las herramientas disponibles y las pruebas realmente ejecutadas se indican de forma explícita. Cualquier comprobación no ejecutada queda marcada como pendiente para el entorno correspondiente.
