# Escaneo de seguridad con Trivy

> **Propósito.** Define actualización, escaneo y lectura de resultados Trivy
> para Seguridad y release. No permite ocultar vulnerabilidades sin parche ni
> reutilizar una base obsoleta como evidencia vigente. **Estado:** procedimiento
> vigente; R11 actualizó las bases, pines y evidencia de imágenes.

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
ghcr.io/nginx/nginx-unprivileged:1.30.8-alpine3.24@sha256:637c35e46af7bc0dd3d3bcf7162e004e13ab3b370fde7cd416e2ac410b5a985a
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

El digest evita que una misma entrega cambie silenciosamente de contenido. Para adoptar una reconstrucción upstream posterior debe actualizarse intencionalmente el tag, el digest, el manifest y la evidencia Trivy. No se usa `apk upgrade` como parche genérico: las revisiones Alpine necesarias se instalan con nombre y versión exactos.

## Gate NGINX consolidado

Este flujo construye sin caché, confirma el UID, ejecuta Trivy de configuración y aplica el gate de vulnerabilidades corregibles de la imagen. La evidencia R11 usa `aquasec/trivy:0.76.2` fijado por digest `sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb`. El escaneo de configuración se limita al contexto Nginx y evita recorrer datos locales ajenos al artefacto.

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

La actualización estática de Dockerfile, digest, UID esperado, puertos, Compose, templates, entrypoint, manifest y scripts está incorporada. En F11 se renovó intencionalmente la base al digest `sha256:adf5042a...` del mismo tag `1.30.4-alpine3.24`. El primer gate actualizado detectó diez HIGH corregibles; el rebuild upstream resolvió siete de `util-linux/libuuid` y se fijaron revisiones corregidas. En RCT-04 se renovaron los pines disponibles a `libexpat=2.10.0-r0`, `pcre2=10.49-r0`, `tiff=4.7.2-r0` y `zlib=1.4-r0`: las revisiones anteriores de `libexpat` y `zlib` ya no estaban publicadas en el repositorio Alpine 3.24 y rompían la reconstrucción.

En R7 se comprobó nuevamente la reconstrucción y se actualizó la base no privilegiada a `1.30.7-alpine3.24` con digest OCI fijado. Trivy 0.76.2 detectó vulnerabilidades HIGH corregibles en 1.30.4 y señaló 1.30.6/1.30.7 como versiones corregidas. Alpine 3.24 también retiró `libexpat=2.10.0-r0` de su índice y publica `2.11.0-r0`; además se fijó `libxml2=2.13.9-r3` para corregir el hallazgo vigente en la base 1.30.7. Los cambios se incorporaron sin relajar el gate. Los resultados históricos anteriores se conservan como evidencia de su fecha y la validación vigente se registra en el checkpoint R7.

En R11 se adoptó la base oficial no privilegiada `1.30.8-alpine3.24` y se
fijaron `libcrypto3=3.5.9-r1`, `libssl3=3.5.9-r1`,
`libxml2=2.13.9-r5` y `zlib=1.4-r0`. La imagen exacta
`sha256:1ae0a7ef3aa361e64fb8d39c351b57d34e687e498f79472e8a3868af7567555c`
reportó cero vulnerabilidades Critical, High, Medium, Low o Unknown con Trivy
0.76.2. El SBOM y el reporte detallado permanecen en evidencia privada; el
estado completo está en `docs/release-readiness/ESTADO_R11.md`.

Estado histórico (2026-10-16, Trivy 0.76.0): **passed** con evidencia real reproducida vía `scripts\validate-nginx-security.ps1`:

```text
Docker build: aprobado
uid=101(nginx)
misconfig HIGH=0, CRITICAL=0
image vuln --ignore-unfixed HIGH=0, CRITICAL=0
exit_code=0
```

Reportes JSON conservados en `security-reports/trivy-nginx-config.json` y `security-reports/trivy-nginx-image.json` (excluidos de Git y del ZIP según política de entrega).

## Política de entrega

- `security-reports/`, `trivy-reports/` y `.trivy-cache/` se excluyen del ZIP.
- `nd.txt` se conserva localmente y se excluye del ZIP, Docker, manifest y checksums.
- Trivy no autoriza por sí solo staging ni producción.
- Staging real exige DNS, TLS, servicios externos y smoke sobre el entorno desplegado.
- Producción continúa no autorizada hasta superar el gate de staging y recibir autorización expresa.
