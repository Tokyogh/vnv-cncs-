# F22 — Informe final del cierre definitivo

Fecha: 2026-11-05.
Rama: `integration/lite-pro`.
Base inicial: `3957a5df`.

## 1. Resultado ejecutivo

F22 cierra los pendientes técnicos de F16–F21 en **QA local**: SRI firmado,
transporte y RIDE; comunicaciones y citas revalidadas; archivos y CDR
clasificados; evidencia responsive conservada; auditoría bilingüe completa;
seguridad/regresiones ejecutadas; guía empresarial y congelación funcional
documentadas.

La entrega **no es PRODUCTION READY**. Los gates externos de SRI, proveedores,
CDR, staging/TLS, pentesting y beta humana siguen abiertos y se declaran como
tales. No se declara seguridad absoluta ni cumplimiento legal.

## 2. Entregado

### SRI (F22.1)

- Firma XAdES-BES local con PKCS#12, SHA-1/SHA-256 y verificación independiente.
- Transporte SOAP de recepción/autorización con allowlist, sin redirecciones,
  timeout y límite de tamaño; deshabilitado por defecto.
- Máquina de estados fail-closed; `AUTHORIZED` exige número y fecha; terminales
  protegidos.
- RIDE HTML y PDF solo desde comprobante autorizado, idempotente.
- Artefactos privados con SHA-256, tamaño y tipo en almacenamiento privado.
- Migración `0003_sridocumentartifact`.

### Resto de frentes

- Comunicaciones/citas: suites revalidadas; proveedores reales siguen apagados.
- Archivos: cuarentena y CDR fail-closed; ClamAV opcional no ejecutado en vivo.
- Responsive: evidencia F21 conservada sin alterar resultados.
- Bilingüe: secciones ES/EN añadidas a dos archivos del instalador; auditoría
  estricta con 0 omisiones.
- Seguridad: 82 pruebas aprobadas; regresiones focalizadas sin fallos.
- Guía empresarial, pruebas finales y congelación funcional documentadas.

## 3. Evidencia

| Frente | Resultado |
|---|---|
| Suite consolidada | **202 passed, 5 skipped, 0 FAIL** |
| Ruff | Sin hallazgos |
| `manage.py check` | Sin incidencias |
| Migraciones | Sin cambios detectados |
| Auditoría bilingüe estricta | 0 omisiones |
| Gitleaks por commit | Sin fugas |

Omisiones justificadas: XSD oficial, Mailpit vivo, concurrencia PostgreSQL,
carrera de capacidad de citas y daemon ClamAV.

## 4. Commits F22

```text
fe444532 docs(f22): iniciar cierre definitivo y matriz de aceptacion
91e1ac2f feat(sri): completar firma transporte estados y ride f22
18afe3bf docs(f22): revalidar comunicaciones y citas
fa502ca3 docs(f22): revalidar archivos y politica cdr
8ed07a26 docs(f22): conservar evidencia responsive y clasificar bloqueos
b990e721 docs(installer): completar secciones bilingues f22
fecb3a4d docs(f22): registrar seguridad y regresiones focalizadas
a4084836 docs(f22): actualizar guia empresarial y estado sri
3125bb67 docs(f22): registrar pruebas finales y congelacion funcional
```

Publicación: `origin/integration/lite-pro`, fast-forward desde `3957a5df`.
El commit de este informe se publica en el mismo push.

## 5. Gates abiertos

- certificado SRI real, XSD oficial y autorización del SRI;
- SMTP comercial, Meta WhatsApp y consentimiento aplicable;
- motor CDR homologado y ClamAV desplegado;
- PostgreSQL real para concurrencia;
- staging con TLS, proxy, orígenes y observabilidad;
- Strix/pentesting autorizado y revisión independiente;
- beta humana, accesibilidad y pruebas en dispositivos físicos;
- backups/restore y continuidad en infraestructura real.

## 6. Riesgos

- `cryptography` instalado 46.0.7 frente al pin `>=50.0.2,<51`; la firma funciona
  en QA, pero debe alinearse el entorno antes de producción.
- La validación XSD usó un esquema QA permisivo al no existir el paquete oficial.
- SQLite de pruebas no demuestra concurrencia ni bloqueos PostgreSQL.
- Los secretos históricos deben rotarse aunque ya no estén en el árbol actual.
- `nd.txt`, `.env` reales y datos personales no deben publicarse.

## 7. Recomendación

Usar `09-congelacion-funcional.md` como regla de cambio. Abrir una misión nueva
para cada gate externo, con alcance, autorización, evidencia reproducible y
prueba de regresión. No promover a producción sin cerrar los gates y sin
aprobación empresarial correspondiente.
