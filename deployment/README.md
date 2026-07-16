# Deployment de Vinova Pro v1.0.1

Esta carpeta documenta el uso de la entrega maestra. Los ejecutables se conservan en `scripts/` para evitar duplicar lógica.

## Flujo de staging

1. Copiar `.env.staging.example` como `.env.staging` y reemplazar marcadores.
2. Instalar el certificado en `docker/nginx/certs/fullchain.pem` y `privkey.pem` o generar uno temporal solo para simulación local.
3. Ejecutar `scripts/staging-preflight.sh .env.staging` o su equivalente PowerShell.
4. Ejecutar `scripts/deploy-staging.sh .env.staging`.
5. Ejecutar `scripts/validate-staging.sh https://staging.example.com .env.staging`.
6. Ejecutar primero smoke de lectura y, únicamente en staging, el smoke de escritura con cleanup.

No contiene dominio, credenciales, certificados, base de datos ni backups reales.
