# Validación de staging — Vinova Pro v1.0.1

## Orden

1. Preflight de variables, Docker Compose, DNS y TLS.
2. Estado de contenedores y healthchecks.
3. Liveness y readiness por HTTPS.
4. Smoke de lectura.
5. Smoke de escritura con cleanup.
6. Repetición del smoke de escritura.
7. Revisión de que no existan recursos `SMOKE-*` activos.
8. Comprobación de OpenAPI privado, cookies Secure, HSTS y proxy headers.

## Criterio de aprobación

Cada ejecución aplicable debe registrar:

```text
failed=0
deployment_ready=true
exit_code=0
```

En las pruebas de escritura todos los recursos deben quedar con `cleaned=true`. Los reportes se guardan fuera del ZIP y no deben contener secretos.

## Estado actual

La preparación de staging está incluida. DNS, certificado público, correo real, S3 real, Sentry real, WAF y latencia externa quedan pendientes del entorno de staging.
