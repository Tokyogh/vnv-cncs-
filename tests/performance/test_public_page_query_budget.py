"""ES: Presupuesto SQL estable para catálogo público y ficha vehicular.

EN: Stable SQL budget for the public catalog and vehicle detail page.
"""

from decimal import Decimal

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apps.branches.models import Branch
from apps.companies.models import Company
from apps.enterprise.models import CompanyPublicSettings
from apps.vehicles.models import (
    Vehicle,
    VehicleBrand,
    VehicleImageVariant,
    VehicleMedia,
    VehicleModel,
    VehicleResource,
)


pytestmark = pytest.mark.django_db


def _seed(start: int, stop: int, *, branch, brand, model):
    for index in range(start, stop):
        vehicle = Vehicle.objects.create(
            brand=brand,
            model=model,
            branch=branch,
            year=2026,
            version=f"G{index}",
            vin=f"VINPUBLICPERF{index:04d}",
            public_slug=f"public-perf-{index}",
            status=Vehicle.Status.AVAILABLE,
            published_at=timezone.now(),
            price=Decimal("35000.00"),
            short_description="Vehículo de presupuesto público",
            is_featured=index < 6,
        )
        resource = VehicleResource.objects.create(
            title=f"Vista {index}",
            resource_type=VehicleResource.ResourceType.IMAGE,
            file=f"vehicles/variants/{index}/960.webp",
            image_width=1600,
            image_height=900,
        )
        VehicleImageVariant.objects.create(
            resource=resource,
            file=f"vehicles/variants/{index}/960.webp",
            format=VehicleImageVariant.Format.WEBP,
            width=960,
            height=540,
            byte_size=1,
            content_hash=f"{index:064x}",
        )
        VehicleMedia.objects.create(
            vehicle=vehicle,
            resource=resource,
            media_type=VehicleMedia.MediaType.HERO,
            order=0,
            is_public=True,
        )


def _measure(client, path):
    with CaptureQueriesContext(connection) as context:
        response = client.get(path)
    assert response.status_code == 200
    return len(context.captured_queries)


def test_public_query_counts_are_bounded_and_do_not_grow_with_rows(client):
    company = Company.objects.create(
        legal_name="Vinova Public Perf S.A.",
        commercial_name="Vinova Public Perf",
        ruc="1799999999044",
    )
    CompanyPublicSettings.objects.create(company=company)
    branch = Branch.objects.create(
        company=company,
        name="Matriz Public Perf",
        code="PUB-PERF",
        branch_type=Branch.BranchType.DEALERSHIP,
    )
    brand = VehicleBrand.objects.create(name="Marca Public Perf")
    model = VehicleModel.objects.create(brand=brand, name="Modelo Public Perf")
    _seed(0, 5, branch=branch, brand=brand, model=model)

    small = {
        "home": _measure(client, "/"),
        "catalog": _measure(client, "/vehicles/"),
        "detail": _measure(client, "/vehicles/public-perf-0/"),
    }
    _seed(5, 30, branch=branch, brand=brand, model=model)
    large = {
        "home": _measure(client, "/"),
        "catalog": _measure(client, "/vehicles/"),
        "detail": _measure(client, "/vehicles/public-perf-0/"),
    }

    print("queries públicas:", {"5_rows": small, "30_rows": large})
    assert large == small
    assert all(count <= 20 for count in large.values())
