# Escaneo de seguridad con Trivy

## Objetivo

Trivy es un gate previo a staging y a la entrega. No forma parte del runtime de Vinova Pro ni modifica automáticamente dependencias o imágenes.

Revisa:

- vulnerabilidades conocidas y corregibles;
- configuraciones inseguras de Docker e infraestructura;
- vulnerabilidades de imágenes;
- secretos expuestos únicamente cuando se activa esa opción.

## Base NGINX fijada para v2.0.0

La imagen NGINX de Vinova Pro usa una base oficial no privilegiada, estable y fijada por digest:

```text
ghcr.io/nginx/nginx-unprivileged:1.30.4-alpine3.24@sha256:dcea25a6593307a74b09e59a47f8695c4d56943750e45add532ae0bf8b24bfd6
```

Contrato esperado:

```text
usuario runtime: uid=101(nginx), gid=101(nginx)
usuario final Dockerfile: 101:101
HTTP interno: 8080
HTTPS interno: 8443
HTTP público: 80
HTTPS público: 443
```

El digest evita que una misma entrega cambie silenciosamente de contenido. Para adoptar una reconstrucción upstream posterior debe actualizarse intencionalmente el tag, el digest, el manifest y la evidencia Trivy. No se usa `apk upgrade` como parche genérico.

## Gate NGINX consolidado

Este flujo construye sin caché, confirma el UID, ejecuta Trivy de configuración y aplica el gate de vulnerabilidades corregibles de la imagen. Usa `aquasec/trivy:0.72.0` para que la validación sea reproducible.

### Windows

```powershell
.\scripts\validate-nginx-security.ps1
```

### Linux o WSL

```bash
./scripts/validate-nginx-security.sh
```

Resultado requerido antes del commit final:

```text
Docker build: aprobado
uid=101(nginx)
misconfig HIGH=0, CRITICAL=0
image vuln --ignore-unfixed HIGH=0, CRITICAL=0
exit_code=0
```

Los reportes JSON se escriben en `security-reports/` y no se incluyen en Git ni en el ZIP.

## Escaneo general del repositorio

### Windows

```powershell
.\scripts\security-scan-trivy.ps1 -Target filesystem -Strict
```

### Linux o WSL

```bash
./scripts/security-scan-trivy.sh filesystem --strict
```

## Escaneo de una imagen ya construida

### Windows

```powershell
.\scripts\security-scan-trivy.ps1 -Target image -Image "vinova-pro-nginx:2.0.0" -Strict
```

### Linux o WSL

```bash
./scripts/security-scan-trivy.sh image --image "vinova-pro-nginx:2.0.0" --strict
```

Por defecto se aplica `--ignore-unfixed`: el gate bloquea vulnerabilidades `HIGH` o `CRITICAL` que sí tienen corrección disponible. Para inventario adicional puede usarse `-IncludeUnfixed` o `--include-unfixed`, pero esos hallazgos deben evaluarse por exposición y no ocultarse mediante excepciones injustificadas.

## Estado de esta entrega

La actualización estática de Dockerfile, digest, UID esperado, puertos, Compose, templates, entrypoint, manifest y scripts está incorporada. En el entorno donde se preparó el ZIP no están disponibles Docker ni Trivy; por tanto, el build real, la comprobación runtime de UID y los dos gates Trivy posteriores al cambio permanecen marcados como pendientes.

No debe cambiarse ese estado a `passed` hasta conservar salida real o reportes JSON de la ejecución correspondiente.

## Política de entrega

- `security-reports/`, `trivy-reports/` y `.trivy-cache/` se excluyen del ZIP.
- `nd.txt` se conserva localmente y se excluye del ZIP, Docker, manifest y checksums.
- Trivy no autoriza por sí solo staging ni producción.
- Staging real exige DNS, TLS, servicios externos y smoke sobre el entorno desplegado.
- Producción continúa no autorizada hasta superar el gate de staging y recibir autorización expresa.
