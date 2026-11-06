# F22.8 — Guía empresarial de entrega y configuración

Fecha: 2026-11-05.

Esta guía ordena la configuración de una instalación VINOVA PRO y enlaza la
documentación autoritativa. No sustituye los manuales ni declara gates externos
como aprobados.

## 1. Documentación autoritativa

- [Instalación](../INSTALACION.md) y [Producción](../PRODUCCION.md).
- [Configuración](../CONFIGURACION.md) y [Módulos/flags](../MODULOS.md).
- [Arquitectura](../ARQUITECTURA.md), [API](../API.md) y [Seguridad](../SECURITY.md).
- [Roles y permisos](../ROLES_PERMISOS.md).
- [Backups](../BACKUPS.md) y [Recuperación de emergencia](../EMERGENCY_RECOVERY.md).
- [Configurar SRI](../CONFIGURAR-SRI-VINOVA.md) y [Facturación](../manuals/manual-facturacion.md).
- [Manuales operativos](../manuals/README.md).
- [Cierre F22](INFORME_FINAL.md) y [matriz](MATRIZ_ACEPTACION.md).

## 2. Requisitos previos

- PostgreSQL y Redis/Celery dimensionados para la operación real.
- `SECRET_KEY`, `VINOVA_API_TOKEN_PEPPER` y secretos de webhooks independientes,
  fuera de Git.
- `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` explícitos.
- HTTPS terminado en proxy controlado; `SECURE_SSL_REDIRECT` y HSTS activos.
- Almacenamiento privado local o S3-compatible completo y probado.
- SMTP, Meta, ClamAV y CDR solo si la empresa decidió contratarlos y autorizó
  su uso.

## 3. Orden de activación

1. Desplegar con `.env` de producción validado y ejecutar migraciones.
2. Ejecutar `python manage.py check` y el readiness de la instalación.
3. Crear la empresa, sucursales, usuarios y roles mínimos.
4. Configurar catálogo, inventario, ventas, facturación interna y portal.
5. Configurar backups y ejecutar una restauración de prueba aislada.
6. Revisar consentimiento, privacidad y canales de contacto.
7. Activar módulos opcionales uno por uno, con prueba y rollback documentados.

## 4. Roles y autorización

- El backend autoriza toda operación; la interfaz no es un control de seguridad.
- Aplicar mínimo privilegio y alcance por sucursal.
- Mantener separación entre administración, ventas, postventa, auditoría y
  cliente.
- Las operaciones críticas requieren aprobación múltiple según la política.
- No compartir cuentas ni reutilizar aprobaciones.

## 5. Módulos opcionales

| Módulo | Flag por defecto | Condición de activación |
|---|---|---|
| Postventa | `VINOVA_MODULE_POST_SALES_ENABLED=False` | Procesos y personal capacitados |
| Backups automáticos | `VINOVA_AUTOMATED_BACKUPS_ENABLED=False` | Storage, cola y restore probados |
| QA empresarial | `VINOVA_QA_EXECUTION_ENABLED=False` | Infraestructura aislada |
| SRI | `VINOVA_MODULE_SRI_ENABLED=False` | Certificado real y gates SRI cerrados |

## 6. SRI (opcional)

- La factura interna y la tributaria son responsabilidades separadas.
- F22 implementa firma XAdES local, SOAP de recepción/autorización, estados y
  RIDE, pero solo en QA y con proveedores deshabilitados por defecto.
- `RECIBIDA` no equivale a `AUTORIZADA`; el RIDE exige `AUTHORIZED` con número y
  fecha.
- Producción sigue bloqueada hasta configurar certificado, establecimientos,
  secuenciales, pruebas con el SRI y aprobación tributaria.
- No emitir comprobantes reales durante pruebas ni publicar certificados,
  contraseñas o datos tributarios.

## 7. Comunicaciones y archivos

- Correo y WhatsApp permanecen `disabled` hasta configurar proveedor y
  consentimiento; una aceptación del proveedor no es entrega confirmada.
- WhatsApp es unidireccional con callbacks de estado; no se declara chat
  bidireccional.
- ClamAV es opcional y solo loopback; CDR no está implementado y falla cerrado.
- Los archivos obligatoriamente inspeccionables no se liberan si el control falla.

## 8. Verificación mínima de entrega

```text
python manage.py check
python manage.py migrate --check
python -m pytest apps/sri_integration/tests -q
python -m pytest apps/security_center/tests -q
python scripts/audit_bilingual_documentation.py --strict
```

Registrar resultados, hashes de evidencia y fecha. No convertir un mock en
proveedor real ni un `PASS` local en certificación.

## 9. Gates que la empresa debe cerrar

- certificado SRI real, configuración tributaria y autorización del SRI;
- SMTP comercial, Meta WhatsApp y consentimiento aplicable;
- motor CDR homologado y despliegue QA de ClamAV;
- staging con TLS, proxy, orígenes y observabilidad;
- pentesting autorizado y revisión independiente;
- beta humana de citas, accesibilidad y flujos críticos;
- backups/restore y continuidad probados en infraestructura real.
