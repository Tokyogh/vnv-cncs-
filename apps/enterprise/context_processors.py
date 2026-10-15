"""Template context providers for the enterprise domain."""

from __future__ import annotations

from apps.enterprise.selectors import get_primary_company


def enterprise_public_context(request):
    company = get_primary_company()
    if not company:
        return {"vinova_company": None, "vinova_public_settings": None}
    settings = getattr(company, "public_settings", None)
    return {"vinova_company": company, "vinova_public_settings": settings}
