# F22 — Estado activo (checkpoint)

Actualizado: 2026-11-05.

## Entorno verificado

- Raíz real: `C:/Users/elias/OneDrive/Escritorio/vinova-cns+`.
- Rama: `integration/lite-pro` (coincide con la autorizada).
- HEAD al iniciar F22: `3957a5df45de3c502e353770d7f77151999ee583`
  (coincide con el HEAD certificado de F21).
- Upstream: `origin/integration/lite-pro`; divergencia `origin...HEAD` = `0 0`.
- Remotos:
  - `origin` → `https://github.com/Tokyogh/vnv-cncs-.git` (desarrollo autorizado);
  - `comercial` → `https://github.com/Tokyogh/vinova-concesionarias.git`
    (no se modifica ni se publica).
- Stash: vacío.

## Cambios locales ajenos (preservados, fuera de commits)

- `M .gitignore` — modificación del propietario.
- `D docs/ui/reference-v2.png` — eliminación local del propietario.

No se restauran ni se incluyen en el índice. `nd.txt` permanece ignorado,
no rastreado y no se lee ni se publica. Cualquier credencial expuesta en
histórico debe rotarse independientemente de este estado del árbol.

## Línea base técnica tomada de F21

- Perfil PostgreSQL `full`: 9/9 controles, 2.801 pruebas aprobadas, 42
  omitidas, 2 advertencias esperadas, 38 E2E Chromium aprobadas.
- SRI: XML sintético validado contra XSD oficial de factura 2.1.0 (12 pruebas).
  Firma XAdES, SOAP, autorización, RIDE y producción quedaron como gates.
- SMTP QA local (Mailpit), contrato WhatsApp Meta, ClamAV 1.5.4 en loopback y
  CDR fail-closed evaluados en F21.
- Responsive F21: 1.444 patrones, 697 superficies HTML, matriz de 6.323 filas,
  386 combinaciones ejecutadas, 360 capturas, 7 `BLOCKED`, 3 pantallas Django
  Admin pendientes.
- Auditor bilingüe: código conforme; dos scripts F18 (`build.ps1` y
  `Common.ps1`) sin sección interna bilingüe.

## Baseline reproducido en esta sesión (F22.0)

Entorno local: Python 3.12.10, Django 5.2.16, pytest 9.1.1, lxml 6.1.3,
cryptography 46.0.7, pypdf 6.20.0. `DJANGO_SETTINGS_MODULE=config.settings.test`.

```text
python -m pytest apps/sri_integration/tests/test_sri_base.py -q
11 passed, 1 skipped
```

```text
python scripts/audit_bilingual_documentation.py
python_modules: 638 · module_headers_missing: 0
complex_symbols: 181 · complex_docstrings_missing: 0
web (html/css/js): 232/54/7 · headers_missing: 0
operation_files: 72 · operation_headers_missing: 0
internal_sections_missing.operations: build.ps1, Common.ps1
```

## Alcance F22

- Completar la capa técnica SRI que no requiere emisión oficial (F22.1).
- Verificar y documentar comunicaciones/WhatsApp sin tráfico real (F22.2).
- Reforzar políticas y pruebas de archivos/CDR (F22.3).
- Actualizar evidencia responsive y corregir defectos propios (F22.4).
- Auditoría global bilingüe y corrección documental F18 (F22.5).
- Revisión de seguridad y regresiones dirigidas (F22.6, F22.7).
- Guías de entrega/configuración y congelación funcional (F22.8, F22.10).
- Pruebas finales clasificadas y documentación de cierre (F22.9–F22.12).

## F22.1 — Capa técnica SRI (QA LOCAL)

Implementado y probado sin contacto con el SRI real ni certificado productivo:

- `xml_signing.py`: XAdES-BES con PKCS#12 privado, SHA-1/SHA-256, digest de
  documento y `SignedProperties`, y verificación independiente que vuelve a
  parsear y valida digests y firma RSA.
- `transport.py`: SOAP de recepción/autorización con allowlist estricta
  (`celcer/cel.sri.gob.ec` HTTPS o loopback QA explícito), sin redirecciones,
  timeout, límite de respuesta y proveedor deshabilitado por defecto.
- `state.py`: máquina de estados con transiciones permitidas; `AUTHORIZED` exige
  número y fecha; `RECEIVED` no habilita autorización; `AUTHORIZED` es terminal.
- `workflow.py`: firma, transmisión y consulta con artefactos privados y
  auditoría; `DEVUELTA`/`NO AUTORIZADO` pasan a `REJECTED`; `EN PROCESO` queda
  `AUTHORIZATION_PENDING`.
- `ride.py`: RIDE HTML y PDF solo desde `AUTHORIZED`, con PDF autónomo verificable
  por `pypdf`; sin dependencias nuevas.
- `SriDocumentArtifact`: almacenamiento privado con SHA-256, tamaño y tipo.
- Settings: algoritmo, contraseña por entorno, timeout, simulador local y
  endpoints; `VINOVA_MODULE_SRI_ENABLED` y firma/transporte siguen OFF por
  defecto y producción permanece bloqueada.

```text
python -m pytest apps/sri_integration/tests -q
29 passed, 1 skipped
```

El `skip` corresponde a la validación con el XSD oficial (archivo fuera del
repositorio). La firma/flujo se probó con un esquema permisivo exclusivo de QA y
un certificado sintético; no sustituyen la validación oficial ni un certificado
real del SRI.

## F22.2 — Comunicaciones (QA LOCAL / MOCK)

- Notificaciones/portal: `16 passed, 2 skipped` (Mailpit vivo y concurrencia
  PostgreSQL omitidos por gates).
- Citas: `12 passed, 1 skipped` (concurrencia PostgreSQL).
- SMTP y WhatsApp permanecen `disabled` por defecto; no hubo envíos reales ni
  llamadas a Meta. Detalle en `docs/f22-cierre-definitivo/02-comunicaciones.md`.

## F22.3 — Archivos y CDR (QA LOCAL)

- Documentos + validación de contenido: `73 passed, 1 skipped` (daemon ClamAV
  vivo omitido).
- Fail-closed revalidado: CDR obligatorio sin proveedor deja
  `cdr_provider_unavailable` y no libera el archivo.
- CDR continúa **BLOQUEADO EXTERNO**; ClamAV vivo queda **PENDIENTE EXTERNO**.
  Detalle en `docs/f22-cierre-definitivo/03-archivos-cdr.md`.

## F22.4 — Responsive (QA LOCAL)

- F22.1–F22.3 no tocaron plantillas, CSS, JS, menús ni rutas HTML; no hay
  superficie visual nueva.
- Se conserva la evidencia F21: 386 combinaciones, 357 PASS, 22 N/A, 7 BLOCKED,
  0 FAIL, 360 capturas.
- Los 7 bloqueos son gates de configuración (registro/2FA) y controles táctiles
  del Django Admin, no defectos propios nuevos. Detalle en
  `docs/f22-cierre-definitivo/04-responsive.md`.
- Regenerar el inventario devuelve filas a `NOT_EXECUTED`; no se sobrescribió
  para no borrar evidencia.

## F22.5 — Auditoría bilingüe (CUMPLIDO)

- `audit_bilingual_documentation.py --strict` sale con 0 y sin omisiones:
  648 módulos, 185 símbolos complejos, 232/54/7 archivos web, 72 operaciones.
- Se añadieron secciones internas ES/EN solo en `build.ps1` y `Common.ps1`, sin
  cambiar lógica; ambos parsean. Detalle en
  `docs/f22-cierre-definitivo/05-auditoria-bilingue.md`.

## F22.6/F22.7 — Seguridad y regresiones (QA LOCAL)

- Seguridad/autorización: 82 pruebas aprobadas (RBAC, scope, sesión, rate limit,
  logging y flags).
- Suites focalizadas: 130 aprobadas, 5 omitidas, 0 fallos (SRI, comunicaciones,
  documentos y citas).
- `manage.py check` sin incidencias; `check --deploy` local solo muestra
  advertencias esperadas por ausencia de TLS.
- Strix/pentesting y PostgreSQL real no se ejecutaron. Detalle en
  `docs/f22-cierre-definitivo/06-seguridad-regresiones.md`.

## F22.8 — Guía empresarial (CUMPLIDO)

- Creada `07-guia-empresarial.md` con orden de activación, roles, flags, SRI
  opcional, comunicaciones, archivos, verificación y gates.
- Actualizados `docs/MODULOS.md` y `docs/CONFIGURACION.md`: F22 añade firma,
  SOAP y RIDE solo QA; firma/transporte siguen `disabled` y producción bloqueada.

## F22.9/F22.10 — Pruebas finales y congelación

- Suite consolidada: **202 passed, 5 skipped, 0 FAIL**.
- Ruff sin hallazgos; `manage.py check` sin incidencias; migraciones sin cambios;
  auditoría bilingüe estricta en 0.
- Congelación funcional documentada en `09-congelacion-funcional.md`.
- Detalle de pruebas en `08-pruebas-finales.md`.

## F22.11 — Informe final (CUMPLIDO)

- `INFORME_FINAL.md` consolida entregables, evidencia, commits, gates y riesgos.
- Declaración expresa: QA LOCAL, no PRODUCTION READY.
- Próximo paso: publicar commits F22 y verificar el remoto.

## F22.12 — Publicación (CUMPLIDO)

- Push fast-forward `91e1ac2f..64ea34f6` a `origin/integration/lite-pro`.
- 8 commits seguros publicados; gitleaks sin fugas por commit.
- `HEAD` local y remoto verificados en `64ea34f6`.
- Cambios locales del propietario (`.gitignore`, `docs/ui/reference-v2.png`)
  permanecen sin commit.

## Bloqueo general

Los gates externos (certificado SRI real, SRI QA, SMTP comercial, Meta,
CDR homologado, Strix, staging/TLS, beta humana) no pueden cerrarse desde este
entorno. Se implementará y verificará lo técnicamente posible y se documentará
cada bloqueo sin declararlo aprobado.

## Próxima acción

Commit de F22.1 y avance a F22.2: revalidar comunicaciones/WhatsApp y gates
externos sin tráfico real.
