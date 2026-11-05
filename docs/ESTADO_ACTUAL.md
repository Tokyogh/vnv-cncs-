# Estado actual de VINOVA PRO

Fecha: 2026-11-05. Rama: `integration/lite-pro`.

## Implementado y demostrado

- 29 apps de producto, 101 modelos propios y 1.444 patrones URL resueltos;
- flujos de sucursal, portal, garaje, venta/factura, postventa, notificación y stock;
- matriz de 13 roles × 75 permisos con vigencia y alcance;
- controles de inputs, CSRF, XSS, IDOR, archivos, sesiones, 2FA, rate limit,
  auditoría y dependencias;
- foto/website por sede y catálogo público de repuestos con proyección segura;
- DNS fijado para webhooks, CSP con nonce y límites ZIP/import/archive;
- cookies `__Host-`, rotación de sesiones, consentimiento previo y acceso Staff adaptativo;
- lock productivo con hashes, imágenes por digest, SBOM y gates Trivy;
- 575 módulos Python, 271 recursos web y 61 archivos operativos bajo auditoría bilingüe;
- documentación de arquitectura, operación, API, continuidad y testing;
- agendamiento con confirmación humana y doble autorización para operaciones
  críticas;
- comunicaciones externas idempotentes, cuarentena opt-in, onboarding por
  sucursal, simulación financiera e inteligencia de inventario;
- base SRI opcional que reserva secuencias, genera XML local y valida contra el
  XSD oficial configurable, sin firma ni transmisión y bloqueada para producción;
- SMTP aceptado por Mailpit local, contrato WhatsApp simulado y ClamAV oficial
  verificado en QA aislado sin contactar clientes ni proveedores externos;
- perfil `full` F21 aprobado con 2.801 pruebas PostgreSQL y 38 E2E Chromium;
- referencia LITE preservada sin modificaciones.

## Riesgos y trabajo pendiente

- CDR homologado para uploads externos y operación ClamAV en infraestructura candidata;
- eliminación de la excepción acotada `style-src-attr 'unsafe-inline'`;
- build hermético, firma/attestation y publicación de SBOM del artefacto;
- filtrado de egreso, vault/HSM y sink de auditoría externo/inmutable;
- ajuste de límites, capacidad, RPO/RTO y retención con métricas reales.

## Gates externos

- staging, DNS y TLS;
- ciclos reales Cloudinary/MapTiler/correo/Sentry/webhooks/S3 si aplica;
- restricciones de dominio de claves públicas;
- restore sobre infraestructura candidata y smoke posterior;
- revisión legal de privacidad/retención;
- aprobación visual y beta humana.

## Veredicto

Los bloques históricos B0–B12 y la consolidación local hasta F21 permiten
avanzar a beta controlada. **No está certificado para producción** por los gates externos.
Ningún resultado local sustituye staging, TLS o revisión humana.

Evidencia: [informe final B12](auditoria-integral/12-informe-final.md),
[checkpoint de seguridad](seguridad-avanzada/ESTADO_ACTIVO.md) y
[checkpoint F20](f20/ESTADO_ACTIVO.md) y [checkpoint F21](f21-integraciones-responsive/ESTADO_ACTIVO.md).
