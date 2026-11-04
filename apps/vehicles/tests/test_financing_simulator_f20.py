"""ES: Regresiones F20 del simulador financiero orientativo.

EN: F20 regression coverage for the informational financing simulator.
"""

from decimal import Decimal

import pytest
from django.utils import timezone

from apps.leads.models import Lead
from apps.vehicles.financing import estimate_financing
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


def _public_vehicle(*, price):
    brand = VehicleBrand.objects.create(name=f"Marca {price}")
    model = VehicleModel.objects.create(brand=brand, name="Modelo F20")
    return Vehicle.objects.create(
        brand=brand,
        model=model,
        year=2026,
        public_slug=f"financing-{str(price).replace('.', '-')}",
        status=Vehicle.Status.AVAILABLE,
        published_at=timezone.now(),
        price=price,
    )


def test_zero_rate_uses_decimal_and_exact_principal_distribution():
    result = estimate_financing(
        vehicle_price=Decimal("10000.00"),
        down_payment=Decimal("1000.00"),
        annual_rate=Decimal("0.00"),
        term_months=12,
    )
    assert result.financed_amount == Decimal("9000.00")
    assert result.monthly_payment == Decimal("750.00")
    assert result.estimated_interest == Decimal("0.00")
    assert result.estimated_total == Decimal("10000.00")


def test_reference_rate_rounding_is_stable():
    result = estimate_financing(
        vehicle_price=Decimal("10000.00"),
        down_payment=Decimal("1000.00"),
        annual_rate=Decimal("12.00"),
        term_months=12,
    )
    assert result.monthly_payment == Decimal("799.64")
    assert result.estimated_interest == Decimal("595.68")
    assert result.estimated_total == Decimal("10595.68")


@pytest.mark.django_db
def test_public_simulator_uses_vehicle_price_and_does_not_create_lead(client):
    vehicle = _public_vehicle(price=Decimal("25000.00"))
    url = f"/vehicles/{vehicle.public_slug}/financiamiento/"
    response = client.post(
        url,
        {"down_payment": "5000.00", "annual_rate": "10.00", "term_months": "36"},
    )
    assert response.status_code == 200
    assert response.context["estimate"].vehicle_price == vehicle.price
    assert "no vinculante" in response.content.decode()
    assert "?type=financing" in response.content.decode()
    assert Lead.objects.count() == 0


@pytest.mark.django_db
def test_down_payment_cannot_exceed_current_vehicle_price(client):
    vehicle = _public_vehicle(price=Decimal("12000.00"))
    response = client.post(
        f"/vehicles/{vehicle.public_slug}/financiamiento/",
        {"down_payment": "12000.01", "annual_rate": "8.50", "term_months": "24"},
    )
    assert response.status_code == 400
    assert "no puede superar" in response.content.decode()


@pytest.mark.django_db
def test_vehicle_without_price_never_gets_invented_financing_base(client):
    vehicle = _public_vehicle(price=None)
    response = client.get(f"/vehicles/{vehicle.public_slug}/financiamiento/")
    assert response.status_code == 200
    assert response.context["form"] is None
    assert "no se inventa una base" in response.content.decode()


@pytest.mark.django_db
def test_unpublished_vehicle_simulator_is_not_public(client):
    vehicle = _public_vehicle(price=Decimal("15000.00"))
    vehicle.published_at = None
    vehicle.save(update_fields=["published_at", "updated_at"])
    response = client.get(f"/vehicles/{vehicle.public_slug}/financiamiento/")
    assert response.status_code == 404
