"""ES: Renderizado responsive seguro de derivados vehiculares públicos.

EN: Safe responsive rendering of public vehicle derivatives.
"""

from __future__ import annotations

from django import template

register = template.Library()


def _field_url(field) -> str:
    if not field:
        return ""
    try:
        return field.url
    except (ValueError, NotImplementedError):
        return ""


@register.inclusion_tag("components/vehicle_picture.html")
def vehicle_picture(
    media,
    *,
    alt="",
    class_name="",
    sizes="100vw",
    loading="lazy",
    fetchpriority="auto",
    hidden=False,
    gallery_image=False,
    decorative=False,
):
    resource = getattr(media, "resource", media)
    variants = list(resource.image_variants.all()) if resource else []
    webp_variants = [item for item in variants if item.format == "webp" and _field_url(item.file)]
    fallback = max(webp_variants, key=lambda item: item.width, default=None)
    srcsets = {}
    for image_format in ("avif", "webp"):
        srcsets[image_format] = ", ".join(
            f"{_field_url(item.file)} {item.width}w"
            for item in variants
            if item.format == image_format and _field_url(item.file)
        )
    image_url = _field_url(fallback.file) if fallback else ""
    return {
        "alt": "" if decorative else str(alt or getattr(media, "alt_text", "") or "Fotografía del vehículo"),
        "class_name": class_name,
        "sizes": sizes,
        "loading": loading if loading in {"eager", "lazy"} else "lazy",
        "fetchpriority": fetchpriority if fetchpriority in {"high", "low", "auto"} else "auto",
        "hidden": bool(hidden),
        "gallery_image": bool(gallery_image),
        "decorative": bool(decorative),
        "image_url": image_url,
        "image_width": getattr(fallback, "width", None),
        "image_height": getattr(fallback, "height", None),
        "avif_srcset": srcsets["avif"],
        "webp_srcset": srcsets["webp"],
    }
