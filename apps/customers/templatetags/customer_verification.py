"""ES: Expone la insignia reutilizable sin trasladar la política al HTML.

EN: Exposes the reusable badge without moving policy into HTML.
"""

from django import template

from apps.customers.verification import customer_verification_status

register = template.Library()


@register.inclusion_tag("components/verified_user_badge.html")
def customer_verification_badge(customer):
    return {"verification_status": customer_verification_status(customer)}
