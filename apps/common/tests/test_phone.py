"""ES: Regresiones del componente telefónico internacional compartido.

EN: Regressions for the shared international phone component.
"""

import pytest
from django import forms

from apps.common.normalization import normalize_phone
from apps.common.phone import InternationalPhoneField, phone_region_choices


class PhoneForm(forms.Form):
    phone = InternationalPhoneField(label="Teléfono", required=False)


@pytest.mark.parametrize(
    ("region", "national", "expected"),
    [
        ("EC", "099 123 4567", "+593991234567"),
        ("US", "415 555 2671", "+14155552671"),
        ("CO", "300 123 4567", "+573001234567"),
        ("PE", "912 345 678", "+51912345678"),
        ("ES", "612 345 678", "+34612345678"),
    ],
)
def test_international_phone_field_normalizes_to_e164(region, national, expected):
    form = PhoneForm(data={"phone_region": region, "phone": national})

    assert form.is_valid(), form.errors
    assert form.cleaned_data["phone"] == expected


def test_international_phone_field_rejects_number_for_wrong_country():
    form = PhoneForm(data={"phone_region": "EC", "phone": "415 555 2671"})

    assert not form.is_valid()
    assert "país seleccionado" in form.errors["phone"][0]


def test_phone_widget_keeps_legacy_input_name_and_lists_all_regions():
    html = str(PhoneForm(initial={"phone": "+573001234567"})["phone"])

    assert 'name="phone_region"' in html
    assert 'name="phone"' in html
    assert 'value="CO" selected' in html
    assert len(phone_region_choices()) == 245


def test_legacy_post_defaults_to_ecuador_and_empty_value_remains_optional():
    form = PhoneForm(data={"phone": "0991234567"})
    empty = PhoneForm(data={"phone": ""})

    assert form.is_valid(), form.errors
    assert form.cleaned_data["phone"] == "+593991234567"
    assert empty.is_valid(), empty.errors
    assert empty.cleaned_data["phone"] == ""


def test_storage_normalizer_preserves_e164_marker_without_reinterpreting_legacy_values():
    assert normalize_phone("+593 99 123 4567") == "+593991234567"
    assert normalize_phone("099 123 4567") == "0991234567"
