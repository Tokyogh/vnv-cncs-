"""ES: Formato monetario visible para Ecuador. EN: Ecuador-facing money formatting."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django import template

register = template.Library()


@register.filter
def ec_money(value) -> str:
    """ES: Renderiza 51961 como 51.961,00 sin alterar el Decimal almacenado.

    EN: Render 51961 as 51.961,00 without changing the stored Decimal value.
    """

    try:
        normalized = Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError):
        return ""
    return f"{normalized:,.2f}".translate(str.maketrans({",": ".", ".": ","}))
