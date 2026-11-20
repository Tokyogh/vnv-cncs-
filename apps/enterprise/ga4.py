"""ES: Política segura y contexto público para Google Analytics 4.

EN: Safe policy and public template context for Google Analytics 4.

La integración sólo admite un identificador GA4 y una lista cerrada de eventos.
No acepta JavaScript administrativo ni parámetros libres con datos personales.
"""

from __future__ import annotations

import re

from django.core.exceptions import ValidationError

from apps.privacy.cookies import cookie_category_allowed


GA4_MEASUREMENT_ID_PATTERN = re.compile(r"^G-[A-Z0-9]{10}$")
GA4_EVENT_CHOICES = (
    ("page_view", "Vista de página pública"),
    ("view_item_list", "Vista del catálogo público"),
    ("view_item", "Vista de vehículo publicado"),
    ("select_item", "Selección de vehículo publicado"),
    ("generate_lead", "Solicitud comercial confirmada"),
    ("contact_click", "Clic en canal público de contacto"),
    ("appointment_request", "Solicitud de cita registrada"),
    ("finance_simulator_use", "Uso del simulador orientativo"),
    ("add_to_wishlist", "Vehículo añadido a favoritos públicos"),
)
GA4_EVENT_NAMES = frozenset(code for code, _label in GA4_EVENT_CHOICES)
GA4_DEFAULT_EVENTS = [
    "page_view",
    "view_item_list",
    "view_item",
    "select_item",
    "generate_lead",
    "contact_click",
    "appointment_request",
    "finance_simulator_use",
]

# ES: Sólo namespaces cuyo contenido es público y no contiene expedientes.
# EN: Only namespaces whose content is public and contains no private records.
GA4_PUBLIC_NAMESPACES = frozenset(
    {
        "appointments_public",
        "dashboard",
        "institutions",
        "leads",
        "parts",
        "privacy_public",
        "vehicles",
    }
)
GA4_PUBLIC_DASHBOARD_VIEWS = frozenset(
    {
        "dashboard:about",
        "dashboard:home",
        "dashboard:services",
    }
)


def default_ga4_events() -> list[str]:
    """ES: Devuelve una lista nueva para el valor JSON. EN: Returns a fresh JSON default list."""

    return list(GA4_DEFAULT_EVENTS)


def normalize_measurement_id(value: str) -> str:
    return (value or "").strip().upper()


def validate_ga4_measurement_id(value: str) -> None:
    normalized = normalize_measurement_id(value)
    if normalized and not GA4_MEASUREMENT_ID_PATTERN.fullmatch(normalized):
        raise ValidationError("Usa un identificador GA4 válido con formato G-XXXXXXXXXX.")


def validate_ga4_events(value) -> None:
    if not isinstance(value, list):
        raise ValidationError("Los eventos GA4 deben ser una lista.")
    if len(value) != len(set(value)) or any(item not in GA4_EVENT_NAMES for item in value):
        raise ValidationError("La lista contiene eventos GA4 no permitidos o duplicados.")


def allowed_ga4_events(value) -> list[str]:
    """ES: Intersecta configuración persistida con el contrato fijo. EN: Intersects stored values with the fixed contract."""

    if not isinstance(value, list):
        return []
    return [event for event in value if event in GA4_EVENT_NAMES]


def is_public_ga4_request(request) -> bool:
    if request.method not in {"GET", "HEAD"}:
        return False
    user = getattr(request, "user", None)
    if user is not None and getattr(user, "is_authenticated", False):
        return False
    match = getattr(request, "resolver_match", None)
    if match is None or match.namespace not in GA4_PUBLIC_NAMESPACES:
        return False
    if match.namespace == "dashboard" and match.view_name not in GA4_PUBLIC_DASHBOARD_VIEWS:
        return False
    return True


def ga4_template_context(request, public_settings) -> dict:
    measurement_id = normalize_measurement_id(getattr(public_settings, "ga4_measurement_id", ""))
    configured = bool(
        public_settings
        and getattr(public_settings, "ga4_enabled", False)
        and GA4_MEASUREMENT_ID_PATTERN.fullmatch(measurement_id)
    )
    active = bool(
        configured
        and is_public_ga4_request(request)
        and cookie_category_allowed(request, "analytics")
    )
    request.vinova_ga4_active = active
    return {
        "vinova_ga4_active": active,
        "vinova_ga4_measurement_id": measurement_id if active else "",
        "vinova_ga4_events": allowed_ga4_events(
            getattr(public_settings, "ga4_allowed_events", [])
        )
        if active
        else [],
    }
