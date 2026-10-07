"""Optional, final visual assets for public VINOVA UI slots.

Assets are activated by adding the documented file to ``static/img/vinova``.
Until then the page keeps its existing CSS slot and fallback without issuing a
request for a missing image.
"""

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()

FINAL_ASSETS = {
    "brand-logo": "img/vinova/vinova-symbol.svg",
    "dashboard-welcome": "img/vinova/01_dashboard-welcome.webp",
    "home-hero": "img/vinova/02_hero-home.webp",
    "vehicle-catalog-blue": "img/vinova/03_vehicle-catalog-blue.webp",
    "vehicle-catalog-silver": "img/vinova/04_vehicle-catalog-silver.webp",
    "vehicle-catalog-dark": "img/vinova/05_vehicle-catalog-dark.webp",
    "workshop-services": "img/vinova/06_workshop-services.webp",
    "showroom-about": "img/vinova/07_showroom-about.webp",
    "contact-branch": "img/vinova/08_contact-location.webp",
    "auth-cover": "img/vinova/09_auth-cover.webp",
}


@register.simple_tag
def ui_final_asset(slot: str) -> str:
    """Return a URL only when a known final-asset slot has a real file."""
    path = FINAL_ASSETS.get(slot)
    if not path or not finders.find(path):
        return ""
    return static(path)
