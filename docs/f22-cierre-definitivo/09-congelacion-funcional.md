# F22.10 — Congelación funcional

Fecha: 2026-11-05.

## Alcance congelado

La línea `integration/lite-pro` queda congelada para el cierre F22 con:

- portal público, portal cliente, Staff y administración;
- CRM, ventas, vehículos, inventario, postventa y documentos;
- reportes, auditoría, privacidad y seguridad;
- SRI opcional con firma, SOAP, estados y RIDE en QA, desactivado por defecto;
- comunicaciones con proveedores deshabilitados;
- archivos con antivirus opcional y CDR fail-closed;
- manuales y documentación F22.

## Excluido de la congelación

No forma parte de esta entrega:

- activación SRI productiva o emisión real;
- envío real de correo/WhatsApp o campañas;
- motor CDR;
- pentesting ejecutado o certificación de seguridad;
- despliegue, staging/TLS y beta humana;
- cambios en `web_carros/`, repositorio comercial o instaladores no
  solicitados.

## Reglas de cambio

- Todo cambio posterior requiere misión expresa y justificación.
- No actualizar dependencias ni reescribir historial durante la congelación.
- Migraciones nuevas exigen revisión, prueba y plan de rollback.
- Hotfixes: rama/commit independiente, prueba de regresión y evidencia.
- No usar force push, merge destructivo ni despliegue automático.
- Preservar `AGENTS.md`, `.gitignore`, recursos ajenos y `nd.txt` fuera de Git.

## Rollback

- Revertir commits de forma no destructiva.
- Restaurar base/storage desde el procedimiento documentado en
  [`BACKUPS.md`](../BACKUPS.md) y [`EMERGENCY_RECOVERY.md`](../EMERGENCY_RECOVERY.md).
- Verificar integridad de ventas, pagos, documentos y artefactos SRI antes de
  reanudar operación.

## Criterio de reapertura

Se reabre solo con: gate externo autorizado, defecto reproducible, regresión
demostrada o cambio de alcance aprobado. La reapertura debe registrar alcance,
riesgo, pruebas y commits.
