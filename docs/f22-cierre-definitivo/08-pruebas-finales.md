# F22.9 — Pruebas finales y clasificación

Fecha: 2026-11-05.

## Ejecución consolidada

```text
python -m pytest apps/sri_integration/tests \
  apps/notifications/tests/test_external_delivery_f21.py \
  apps/notifications/tests/test_external_delivery_f20.py \
  apps/portal/tests/test_notifications.py \
  apps/documents/tests \
  apps/common/tests/test_upload_content_validation.py \
  apps/appointments/tests \
  apps/security_center/tests \
  apps/accounts/tests/test_role_privilege_boundary.py \
  apps/accounts/tests/test_roles.py \
  apps/accounts/tests/test_api_scope_v170.py \
  apps/accounts/tests/test_auth_roles_v02.py \
  apps/accounts/tests/test_client_access.py \
  apps/accounts/tests/test_contact_verification_f19.py -q -rs

202 passed, 5 skipped in 43.02s
```

```text
python -m ruff check apps config scripts
All checks passed!
```

```text
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py check
System check identified no issues (0 silenced).

python manage.py makemigrations --check --dry-run
No changes detected
```

```text
python scripts/audit_bilingual_documentation.py --strict
salida 0 · sin omisiones
```

## Clasificación

| Clase | Resultado |
|---|---|
| PASS | 202 pruebas automatizadas |
| SKIP | 5 gates externos documentados |
| FAIL | 0 |
| BLOCKED | Strix, CDR, SRI real, Meta, SMTP comercial, staging/TLS, beta humana |
| NOT EXECUTED | Pentesting y pruebas en dispositivos físicos |

Omisiones: XSD oficial fuera de Git, Mailpit vivo, concurrencia PostgreSQL,
carrera de capacidad de citas y daemon ClamAV.

## Interpretación

- Un mock de SOAP/WhatsApp no se contabiliza como proveedor real.
- `RECIBIDA` no se contabiliza como `AUTORIZADA`.
- SQLite de pruebas no demuestra concurrencia PostgreSQL.
- La suite no constituye certificación de seguridad ni cumplimiento legal.
