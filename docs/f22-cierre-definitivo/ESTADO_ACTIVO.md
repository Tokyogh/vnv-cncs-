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

## Bloqueo general

Los gates externos (certificado SRI real, SRI QA, SMTP comercial, Meta,
CDR homologado, Strix, staging/TLS, beta humana) no pueden cerrarse desde este
entorno. Se implementará y verificará lo técnicamente posible y se documentará
cada bloqueo sin declararlo aprobado.

## Próxima acción

Ejecutar F22.1: firma XAdES verificable, cliente SOAP con allowlist, máquina de
estados RECIBIDA/AUTORIZADA, RIDE y almacenamiento privado, con pruebas.
