"""ES: Este módulo especifica regresiones ejecutables para el dominio de vehículos.

EN: This module specifies executable regressions for the vehicles domain.

Contexto existente / Existing context:
Regression coverage for public catalog in the vehicles domain.
"""

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


@pytest.mark.django_db
def test_vehicle_catalog_is_public(client):
    response = client.get("/vehicles/")
    assert response.status_code == 200
    assert b"Cat" in response.content


@pytest.mark.django_db
def test_vehicle_catalog_shows_only_available_public_vehicles(client):
    brand = VehicleBrand.objects.create(name="GMC")
    model = VehicleModel.objects.create(brand=brand, name="Canyon")
    Vehicle.objects.create(
        brand=brand,
        model=model,
        year=2023,
        version="AT4X",
        vin="VINPUBLIC123",
        public_slug="gmc-canyon-public",
        status=Vehicle.Status.AVAILABLE,
        published_at=timezone.now(),
    )
    Vehicle.objects.create(
        brand=brand,
        model=model,
        year=2024,
        version="Reservado",
        vin="VINPRIVATE123",
        public_slug="gmc-canyon-private",
        status=Vehicle.Status.RESERVED,
        published_at=timezone.now(),
    )
    Vehicle.objects.create(
        brand=brand,
        model=model,
        year=2025,
        version="Disponible no publicado",
        vin="VINUNPUBLISHED123",
        public_slug="gmc-canyon-unpublished",
        status=Vehicle.Status.AVAILABLE,
    )

    response = client.get("/vehicles/")

    assert response.status_code == 200
    assert b"AT4X" in response.content
    assert b"Reservado" not in response.content
    assert b"Disponible no publicado" not in response.content


@pytest.mark.django_db
def test_catalog_rejects_malformed_numeric_filters_without_server_error(client):
    response = client.get(
        reverse("vehicles:catalog"),
        {
            "marca": "<script>alert(1)</script>",
            "modelo": "1 OR 1=1",
            "precio_min": "-10",
            "anio_min": "99999",
        },
    )

    assert response.status_code == 200
    assert response.context["selected"]["marca"] == ""
    assert response.context["selected"]["modelo"] == ""


@pytest.mark.django_db
def test_catalog_pagination_preserves_validated_filters_and_order(client):
    brand = VehicleBrand.objects.create(name="Paginada")
    model = VehicleModel.objects.create(brand=brand, name="Serie móvil", segment="SUV")
    for index in range(13):
        Vehicle.objects.create(
            brand=brand,
            model=model,
            year=2024,
            version=f"V{index}",
            vin=f"VINPAGINATED{index:03d}",
            public_slug=f"paginada-serie-{index}",
            status=Vehicle.Status.AVAILABLE,
            published_at=timezone.now(),
        )

    response = client.get(
        reverse("vehicles:catalog"),
        {"marca": brand.pk, "tipo": "SUV", "q": "Serie", "orden": "anio-desc"},
    )

    assert response.status_code == 200
    assert response.context["page"].paginator.num_pages == 2
    query = response.context["pagination_query"]
    assert f"marca={brand.pk}" in query
    assert "tipo=SUV" in query
    assert "q=Serie" in query
    assert "orden=anio-desc" in query
    assert "page=" not in query


@pytest.mark.django_db
def test_vehicle_modal_formats_money_and_keeps_long_content_in_semantic_regions(client):
    brand = VehicleBrand.objects.create(name="Marca extraordinariamente extensa")
    model = VehicleModel.objects.create(brand=brand, name="Modelo de demostración extendido")
    vehicle = Vehicle.objects.create(
        brand=brand,
        model=model,
        year=2026,
        version="Versión con denominación comercial muy extensa",
        vin="VINMODALLONG00001",
        public_slug="vehiculo-modal-contenido-extenso",
        status=Vehicle.Status.AVAILABLE,
        published_at=timezone.now(),
        price="51961.00",
        description="Descripción extensa " * 40,
    )

    response = client.get(reverse("vehicles:detail_modal", kwargs={"pk": vehicle.pk}))
    content = response.content.decode()

    assert response.status_code == 200
    assert "$51.961,00" in content
    assert 'class="modal-badges"' in content
    assert 'class="modal-description"' in content
    assert 'class="modal-commercial-actions"' in content
