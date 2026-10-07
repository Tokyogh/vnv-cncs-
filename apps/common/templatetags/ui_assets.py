"""Optional, final visual assets for public VINOVA UI slots.

Assets are activated by adding the documented file to ``static/img/ui/final``.
Until then the page keeps its existing CSS slot and fallback without issuing a
request for a missing image.
"""

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()

FINAL_ASSETS = {
    "brand-logo": "img/ui/final/vinova-symbol.svg",
    "dashboard-welcome": "img/vinova/01_dashboard-welcome.webp",
    "home-hero": "img/ui/final/home-hero.webp",
    "showroom-about": "img/ui/final/showroom.webp",
    "workshop-services": "img/ui/final/workshop.webp",
    "contact-branch": "img/ui/final/contact-branch.webp",
    "auth-cover": "img/ui/final/login-night.webp",
}


@register.simple_tag
def ui_final_asset(slot: str) -> str:
    """Return a URL only when a known final-asset slot has a real file."""
    path = FINAL_ASSETS.get(slot)
    if not path or not finders.find(path):
        return ""
    return static(path)
