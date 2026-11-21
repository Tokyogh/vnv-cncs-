# Estado actual de VINOVA PRO

> **Propósito.** Resume capacidades demostradas, riesgos y gates para producto,
> QA y Operaciones. El detalle ejecutable está en el checkpoint RCT; este
> documento no declara aprobación productiva. **Estado:** vigente.

Fecha: 2026-11-21. Rama: `integration/lite-pro`.

## Implementado y demostrado

- 29 apps de producto, 104 modelos propios y 1.458 patrones URL resueltos;
- flujos de sucursal, portal, garaje, venta, documento comercial, expediente
  SRI opcional, postventa, notificación y stock;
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
- base SRI opcional que reserva secuencias, genera/valida XML, firma localmente,
  modela transporte SOAP restringido y conserva artefactos privados/RIDE solo
  desde autorización; proveedores OFF y producción bloqueada;
- GA4 público OFF por defecto, condicionado a configuración, anonimato y
  consentimiento, sin cargar en Staff, CRM, facturación ni portal privado;
- originales fotográficos privados con variantes públicas WebP/AVIF acotadas y
  Open Graph solo para contenido publicado;
- perfil verificado derivado de contacto y revisión humana vigentes, revocable
  y sin efecto sobre permisos;
- SMTP aceptado por Mailpit local, contrato WhatsApp simulado y ClamAV oficial
  verificado en QA aislado sin contactar clientes ni proveedores externos;
- RCT-00 a RCT-07 cerrados con pruebas focalizadas; la certificación integral
  del candidato corresponde a RCT-10;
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

Los bloques históricos y RCT-00 a RCT-07 permiten continuar el refinamiento y
preparar un candidato técnico. **No está certificado para producción** por los
gates técnicos y externos pendientes.
Ningún resultado local sustituye staging, TLS o revisión humana.

Evidencia activa: [checkpoint RCT](release-readiness/ESTADO_RCT.md) y
[matriz de gates](release-readiness/MATRIZ_GATES.md). Los informes B12, F20 y
F21 se conservan como evidencia histórica de sus respectivos commits.
