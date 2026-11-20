"""ES: Metadatos Open Graph públicos sin datos privados ni URLs de consulta.

EN: Public Open Graph metadata without private data or query-string URLs.
"""

from __future__ import annotations

from django.utils.html import strip_tags


def _plain_text(value, *, limit: int) -> str:
    return " ".join(strip_tags(str(value or "")).split())[:limit]


def _absolute_url(request, value) -> str:
    if not value:
        return ""
    try:
        url = value.url
    except (AttributeError, ValueError, NotImplementedError):
        url = str(value or "")
    return request.build_absolute_uri(url) if url else ""


def public_open_graph_context(request, company=None, public_settings=None, **overrides) -> dict:
    company_name = _plain_text(getattr(company, "commercial_name", ""), limit=140) or "Vinova Pro"
    default_description = getattr(public_settings, "hero_subtitle", "") or (
        "Catálogo público de vehículos y atención de concesionaria."
    )
    title = _plain_text(overrides.get("title") or company_name, limit=180)
    description = _plain_text(overrides.get("description") or default_description, limit=240)
    image = overrides.get("image")
    if image is None:
        image = getattr(company, "logo", None)
    return {
        "title": title,
        "description": description,
        "canonical_url": request.build_absolute_uri(request.path),
        "image_url": _absolute_url(request, image),
        "type": overrides.get("type", "website"),
        "site_name": company_name,
    }


def vehicle_open_graph_context(request, vehicle, gallery) -> dict:
    title = f"{vehicle.brand.name} {vehicle.model.name} {vehicle.year}"
    description = vehicle.short_description or vehicle.description or (
        f"Conoce el {title} disponible en el catálogo."
    )
    image = None
    if gallery:
        variants = [item for item in gallery[0].resource.image_variants.all() if item.format == "webp"]
        fallback = max(variants, key=lambda item: item.width, default=None)
        image = fallback.file if fallback else None
    company = vehicle.branch.company if vehicle.branch_id else None
    if company is None:
        from apps.enterprise.selectors import get_primary_company

        company = get_primary_company()
    public_settings = getattr(company, "public_settings", None) if company else None
    return public_open_graph_context(
        request,
        company,
        public_settings,
        title=title,
        description=description,
        image=image,
        type="product",
    )
