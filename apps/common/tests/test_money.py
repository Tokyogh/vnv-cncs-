"""ES: Regresiones del formato monetario visible. EN: Visible money-format regressions."""

from decimal import Decimal

import pytest
from django.template import Context, Template

from apps.common.templatetags.money import ec_money


@pytest.mark.parametrize(
    ("value", "expected"),
    (
        (Decimal("1000"), "1.000,00"),
        (Decimal("35000"), "35.000,00"),
        (Decimal("51961"), "51.961,00"),
        (Decimal("325239.96"), "325.239,96"),
    ),
)
def test_ec_money_uses_ecuador_display_format_without_float_conversion(value, expected):
    assert ec_money(value) == expected


def test_ec_money_is_available_to_all_templates_as_a_builtin():
    rendered = Template("${{ amount|ec_money }}").render(Context({"amount": Decimal("325239.96")}))

    assert rendered == "$325.239,96"


@pytest.mark.parametrize("value", (None, "", "no-es-un-importe"))
def test_ec_money_hides_invalid_values(value):
    assert ec_money(value) == ""
