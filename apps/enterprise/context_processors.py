"""ES: Este módulo implementa el componente context processors para el dominio de configuración empresarial.

EN: This module implements the context processors component for the enterprise domain.

Contexto existente / Existing context:
Template context providers for the enterprise domain.
"""

from __future__ import annotations

from apps.common.validators import safe_hex_color
from apps.enterprise.ga4 import ga4_template_context
from apps.enterprise.open_graph import public_open_graph_context
from apps.enterprise.selectors import get_primary_company, get_public_settings


def enterprise_public_context(request):
    company = get_primary_company()
    if not company:
        context = {
            "vinova_brand_primary": "#006BC7",
            "vinova_brand_secondary": "#0057A8",
            "vinova_company": None,
            "vinova_public_settings": None,
        }
        context.update(ga4_template_context(request, None))
        context["vinova_open_graph"] = public_open_graph_context(request)
        return context
    settings = getattr(company, "public_settings", None)
    # ES: Conserva los valores públicos seguros aun cuando una empresa previa
    # exista sin la configuración uno-a-uno; el flujo histórico ya la creaba.
    # EN: Preserve safe public defaults when a legacy company exists without its
    # one-to-one settings row; the historical flow already created that row.
    if settings is None:
        settings = get_public_settings(company)
    context = {
        "vinova_brand_primary": safe_hex_color(company.primary_color, "#006BC7"),
        "vinova_brand_secondary": safe_hex_color(company.secondary_color, "#0057A8"),
        "vinova_company": company,
        "vinova_public_settings": settings,
    }
    context.update(ga4_template_context(request, settings))
    context["vinova_open_graph"] = public_open_graph_context(request, company, settings)
    return context
