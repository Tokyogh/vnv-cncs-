# Certificación activa VINOVA PRO

- Estado general: cierre técnico local aprobado; no certificado para producción por gates externos.
- Rama: `integration/lite-pro`.
- Commit técnico verificado: `581949aee6e08055192e0a7b1e01c1e8d8a305dd`.
- Alcance excluido y preservado: R15, rediseño UX/UI, `web_carros/`, SRI y proveedores adicionales.
- Bloqueos externos: Brevo rechazó la autenticación con SMTP `525`; falta una clave SMTP activa y el origen HTTPS público definitivo. También permanecen pendientes el ciclo Cloudinary real y la aceptación visual/empresarial humana.
- Siguiente acción externa: sustituir la clave Brevo revocada o inválida, definir `VINOVA_PUBLIC_BASE_URL=https://...` y repetir aceptación SMTP, recepción efectiva, activación y recuperación desde una red externa.

## Evidencia vigente — 10 de diciembre de 2026

- Pytest integral sobre PostgreSQL aislado: `3060 passed, 57 skipped`, sin fallos. Los skips corresponden a E2E ejecutados por runner dedicado y cuatro condiciones externas/no aplicables auditadas.
- Playwright Chromium: el recorrido completo detectó dos regresiones; después de corregirlas, ambos escenarios afectados aprobaron. Resultado acumulado del conjunto: 53 escenarios verdes, sin caso pendiente conocido.
- Migraciones PostgreSQL limpias; readiness estricto `10/10`; seeds idempotentes.
- Ruff, Django check, `makemigrations --check --dry-run`, sintaxis JavaScript, Compose y plantillas Nginx: aprobados.
- Dependencias: `pip check` aprobado y `pip-audit` sin vulnerabilidades conocidas.
- Trivy Nginx: 0 vulnerabilidades HIGH/CRITICAL y 0 misconfiguraciones HIGH/CRITICAL; ejecución no privilegiada UID 101.
- Gitleaks: diff actual y archivos nuevos sin secretos; el escaneo histórico terminó sin hallazgos y emitió una advertencia de lectura sobre un PDF antiguo.
- Portable: 18 pruebas del instalador y 13 del modo repositorio/ZIP aprobadas.
- Paquete offline actualizado: 727 archivos verificados, cinco imágenes con ID y huella, TAR regenerado y commit fuente enlazado.
- Actualización real desde R14.3: preservó 117 tablas, 122 usuarios, 1.405 ventas, 806 vehículos y 1.503 leads. Los siete servicios quedaron sanos y `/health/ready/` respondió 200.
- BAT real: `verify`, `diagnose`, `install`, `stop`, `start` y `status` aprobados. WSL, Docker Linux/amd64 y Compose fueron detectados correctamente.

## Correo

- Mailpit permanece como perfil portable predeterminado e independiente.
- Django y Celery comparten la configuración SMTP y el registro idempotente; los enlaces externos dependen del origen HTTPS público y nunca deben usar localhost en Brevo.
- La negociación real con `smtp-relay.brevo.com:587` aprobó EHLO, STARTTLS y EHLO cifrado. La autenticación fue rechazada con `525`; por tanto no hubo aceptación SMTP ni entrega real y no se declara éxito de Brevo.

## Límite de la certificación

La evidencia valida el candidato técnico local y portable. No sustituye pruebas con proveedores reales, staging público, beta humana ni aceptación empresarial, y no autoriza por sí sola producción.
