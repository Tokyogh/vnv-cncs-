"""ES: Contrato opcional para consultar identidad con proveedores autorizados.

EN: Optional contract for authorized identity lookup providers.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.utils.module_loading import import_string

from apps.audit.services import audit_log
from apps.customers.identification import normalize_for_storage, validate_identification_value


class IdentityLookupUnavailable(RuntimeError):
    """Raised when a configured provider cannot complete a lookup."""


@dataclass(frozen=True)
class IdentityLookupResult:
    found: bool
    customer_type: str = "natural"
    first_name: str = ""
    last_name: str = ""
    business_name: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


def identity_lookup_configured() -> bool:
    return bool(getattr(settings, "VINOVA_IDENTITY_LOOKUP_PROVIDER", "").strip())


def lookup_identity(*, actor, identification_type: str, identification_number: str) -> IdentityLookupResult | None:
    """Call the configured provider without persisting or logging identity data."""

    provider_path = getattr(settings, "VINOVA_IDENTITY_LOOKUP_PROVIDER", "").strip()
    if not provider_path:
        return None
    normalized = normalize_for_storage(identification_type, identification_number)
    validate_identification_value(identification_type, normalized)
    if identification_type not in {"cedula", "ruc"}:
        raise ValidationError("La consulta automática solo admite cédula o RUC.")
    try:
        provider = import_string(provider_path)
    except (ImportError, ImproperlyConfigured) as exc:
        raise IdentityLookupUnavailable("El proveedor de identidad no está disponible.") from exc
    try:
        payload = provider(
            identification_type=identification_type,
            identification_number=normalized,
        )
    except Exception as exc:  # pragma: no cover - depends on the external provider.
        raise IdentityLookupUnavailable("El proveedor de identidad no respondió correctamente.") from exc
    if payload is None:
        result = IdentityLookupResult(found=False)
    elif isinstance(payload, IdentityLookupResult):
        result = payload
    elif isinstance(payload, dict):
        result = IdentityLookupResult(
            found=bool(payload.get("found", True)),
            customer_type=str(payload.get("customer_type") or "natural")[:20],
            first_name=str(payload.get("first_name") or "")[:100],
            last_name=str(payload.get("last_name") or "")[:120],
            business_name=str(payload.get("business_name") or "")[:180],
        )
    else:
        raise IdentityLookupUnavailable("El proveedor devolvió una respuesta incompatible.")
    audit_log(
        user=actor,
        action="customers.identity_lookup",
        after={"provider_configured": True, "found": result.found, "identification_type": identification_type},
        is_sensitive=True,
    )
    return result
