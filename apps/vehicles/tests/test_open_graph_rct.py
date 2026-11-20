"""ES: Regresiones RCT para Open Graph público y privacidad de imágenes.

EN: RCT regressions for public Open Graph and image privacy.
"""

from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from apps.companies.models import Company
from apps.enterprise.models import CompanyPublicSettings
from apps.vehicles.images import ensure_public_vehicle_image
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleMedia, VehicleModel, VehicleResource


pytestmark = pytest.mark.django_db


def _image_upload():
    output = BytesIO()
    image = Image.new("RGB", (1200, 675), color=(15, 78, 128))
    image.save(output, format="JPEG")
    image.close()
    return SimpleUploadedFile("private-original.jpg", output.getvalue(), content_type="image/jpeg")


@pytest.fixture(autouse=True)
def isolated_media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "public"
    settings.PRIVATE_STORAGE_ROOT = tmp_path / "private"


@pytest.fixture
def company():
    company = Company.objects.create(
        legal_name="Vinova Open Graph QA S.A.",
        commercial_name="Vinova Open Graph QA",
        ruc="1799999999012",
        is_active=True,
    )
    CompanyPublicSettings.objects.create(
        company=company,
        hero_subtitle="Catálogo verificable para pruebas Open Graph.",
    )
    return company


def test_default_open_graph_uses_canonical_url_without_query(client, company):
    response = client.get(reverse("dashboard:home") + "?utm_source=qa&email=private@example.com")

    assert response.status_code == 200
    html = response.content.decode()
    assert '<meta property="og:title" content="Vinova Open Graph QA">' in html
    assert "Catálogo verificable" in html
    assert f'href="http://testserver{reverse("dashboard:home")}"' in html
    assert '<meta property="og:url" content="http://testserver/">' in html
    assert 'content="http://testserver/?utm_source' not in html


def test_vehicle_open_graph_uses_only_public_derivative(client, company):
    brand = VehicleBrand.objects.create(name="Marca OG")
    model = VehicleModel.objects.create(brand=brand, name="Modelo OG")
    vehicle = Vehicle.objects.create(
        brand=brand,
        model=model,
        year=2026,
        short_description="Vehículo público de prueba.",
        public_slug="marca-og-modelo-og",
        status=Vehicle.Status.AVAILABLE,
        published_at=timezone.now(),
    )
    resource = VehicleResource.objects.create(
        title="Imagen OG",
        resource_type=VehicleResource.ResourceType.IMAGE,
        original_file=_image_upload(),
    )
    ensure_public_vehicle_image(resource)
    VehicleMedia.objects.create(
        vehicle=vehicle,
        resource=resource,
        media_type=VehicleMedia.MediaType.HERO,
        is_public=True,
    )

    response = client.get(reverse("vehicles:detail", kwargs={"slug": vehicle.public_slug}) + "?ref=secret")

    assert response.status_code == 200
    html = response.content.decode()
    assert '<meta property="og:type" content="product">' in html
    assert '<meta property="og:title" content="Marca OG Modelo OG 2026">' in html
    assert "/media/vehicles/variants/" in html
    assert "private-original.jpg" not in html
    assert '<meta property="og:url" content="http://testserver/vehicles/marca-og-modelo-og/">' in html
    assert 'content="http://testserver/vehicles/marca-og-modelo-og/?ref=secret' not in html
