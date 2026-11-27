"""ES: Regresiones R8 para ubicación ecuatoriana dependiente y auditable.

EN: R8 regressions for dependent, auditable Ecuador location fields.
"""

from django import forms

from apps.api.serializers import ExternalLeadSerializer
from apps.common.ecuador_locations import (
    INEC_CATALOG_URL,
    INEC_CATALOG_VERSION,
    MDG_DATASET_URL,
    MDG_DATASET_VERSION,
    PROVINCE_CITIES,
    configure_ecuador_location_fields,
    is_valid_ecuador_location,
    validate_ecuador_location,
)


class LocationProbeForm(forms.Form):
    province = forms.CharField(required=False)
    city = forms.CharField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        configure_ecuador_location_fields(self)

    def clean(self):
        cleaned = super().clean()
        return validate_ecuador_location(self, cleaned)


def test_official_catalog_is_versioned_and_excludes_non_provinces():
    assert INEC_CATALOG_VERSION == "CGE 2025 (actualizado 2024-12-31)"
    assert MDG_DATASET_VERSION == "MDG_OTC_2025_v1"
    assert INEC_CATALOG_URL.startswith("https://aplicaciones2.ecuadorencifras.gob.ec/")
    assert MDG_DATASET_URL.startswith("https://www.datosabiertos.gob.ec/")
    assert len(PROVINCE_CITIES) == 24
    assert sum(len(cities) for cities in PROVINCE_CITIES.values()) == 222
    assert "Isla" not in PROVINCE_CITIES
    assert "Sevilla Don Bosco" in PROVINCE_CITIES["Morona Santiago"]


def test_known_province_city_pairs_are_canonical():
    assert is_valid_ecuador_location("Azuay", "Cuenca")
    assert is_valid_ecuador_location("Guayas", "Guayaquil")
    assert is_valid_ecuador_location("Pichincha", "Quito")
    assert not is_valid_ecuador_location("Guayas", "Quito")


def test_backend_rejects_mismatched_or_partial_location():
    mismatch = LocationProbeForm(data={"province": "Guayas", "city": "Quito"})
    city_only = LocationProbeForm(data={"province": "", "city": "Guayaquil"})
    province_only = LocationProbeForm(data={"province": "Guayas", "city": ""})

    assert not mismatch.is_valid()
    assert "no pertenece" in mismatch.errors["city"][0]
    assert not city_only.is_valid()
    assert "province" in city_only.errors
    assert not province_only.is_valid()
    assert "city" in province_only.errors


def test_no_javascript_fallback_renders_all_locations_and_keeps_legacy_pair():
    html = LocationProbeForm()["city"].as_widget()
    legacy = LocationProbeForm(
        data={"province": "Exterior", "city": "Bogotá"},
        initial={"province": "Exterior", "city": "Bogotá"},
    )

    assert "Guayaquil — Guayas" in html
    assert "Quito — Pichincha" in html
    assert 'data-province="Guayas"' in html
    assert legacy.is_valid()
    assert legacy.cleaned_data == {"province": "Exterior", "city": "Bogotá"}


def test_external_api_rejects_mismatched_location_pair():
    serializer = ExternalLeadSerializer(
        data={
            "full_name": "Cliente API",
            "email": "api@example.com",
            "province": "Guayas",
            "city": "Quito",
            "consent_data_processing": True,
        }
    )

    assert not serializer.is_valid()
    assert "city" in serializer.errors
