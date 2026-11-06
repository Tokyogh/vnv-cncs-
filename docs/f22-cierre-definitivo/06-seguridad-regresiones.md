# F22.6/F22.7 — Seguridad y regresiones focalizadas

Fecha: 2026-11-05.

## Clasificación

**QA LOCAL.** Revisión y regresiones ejecutadas en el entorno local con SQLite de
pruebas. No se ejecutó pentesting, Strix ni pruebas sobre producción. No se
declara seguridad absoluta ni cumplimiento legal.

## Seguridad y autorización

```text
python -m pytest apps/security_center/tests \
  apps/common/tests/test_http_security_v170.py \
  apps/common/tests/test_logging_security_v170.py \
  apps/common/tests/test_public_rate_limit_v170.py \
  apps/common/tests/test_optional_modules_flag_v200.py -q -rs
47 passed
```

```text
python -m pytest apps/accounts/tests/test_role_privilege_boundary.py \
  apps/accounts/tests/test_roles.py \
  apps/accounts/tests/test_api_scope_v170.py \
  apps/accounts/tests/test_auth_roles_v02.py \
  apps/accounts/tests/test_client_access.py \
  apps/accounts/tests/test_contact_verification_f19.py -q -rs
35 passed
```

Cobertura dirigida: RBAC y límites de privilegio, alcance por sucursal, API
scope, acceso cliente, verificación de contacto, Staff Access adaptativo,
cabeceras/cookies/sesión, rate limiting, logging seguro y feature flags.

## Regresiones funcionales focalizadas

| Área | Comando | Resultado |
|---|---|---|
| SRI firmado/SOAP/RIDE | `pytest apps/sri_integration/tests -q` | 29 passed, 1 skipped |
| Notificaciones/portal | `pytest apps/notifications/tests/test_external_delivery_f21.py apps/notifications/tests/test_external_delivery_f20.py apps/portal/tests/test_notifications.py -q` | 16 passed, 2 skipped |
| Documentos/archivos | `pytest apps/documents/tests apps/common/tests/test_upload_content_validation.py -q` | 73 passed, 1 skipped |
| Citas | `pytest apps/appointments/tests -q` | 12 passed, 1 skipped |

Total focalizado: **130 passed, 5 skipped, 0 FAIL**, más **82 passed** de la
revisión de seguridad. Omisiones: XSD oficial, Mailpit vivo, daemon ClamAV y
concurrencia PostgreSQL.

## Controles verificados

- operaciones autorizadas en backend, no solo en interfaz;
- transiciones SRI fail-closed y `AUTHORIZED` solo con evidencia;
- almacenamiento privado de artefactos tributarios con SHA-256;
- allowlist estricta, sin redirecciones, en transporte SRI;
- secretos fuera de logs y repositorio;
- archivos: cuarentena, detección y CDR fail-closed;
- cookies/sesión y cabeceras verificadas por pruebas existentes.

## `manage.py check`

```text
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py check
System check identified no issues (0 silenced).
```

`check --deploy` con settings de prueba emite 4 advertencias esperadas
(HSTS/SSL/cookies seguras) porque el entorno local no termina TLS. Producción
declara esos controles en `config/settings/production.py`, pero su verificación
real depende de staging/TLS y configuración de origen, que no se cerró aquí.

## Gates externos

- Strix/pentesting sobre instancia QA aislada autorizada;
- PostgreSQL real para concurrencia e idempotencia;
- staging con TLS, proxies y orígenes confiables;
- revisión independiente y evidencias reproducibles fuera de este entorno.
