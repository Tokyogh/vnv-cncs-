"""ES: Regresiones RCT para originales privados y derivados responsive.

EN: RCT regressions for private originals and responsive derivatives.
"""

from io import BytesIO
from io import StringIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.utils import timezone
from PIL import Image, features

from apps.vehicles.forms import VehicleMediaUploadForm
from apps.vehicles.images import ensure_public_vehicle_image, withdraw_public_vehicle_image
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleMedia, VehicleModel, VehicleResource


pytestmark = pytest.mark.django_db


def _image_upload(name="vehicle.jpg", *, width=1600, height=900):
    output = BytesIO()
    image = Image.new("RGB", (width, height), color=(24, 91, 146))
    image.save(output, format="JPEG", quality=92, exif=Image.Exif())
    image.close()
    return SimpleUploadedFile(name, output.getvalue(), content_type="image/jpeg")


@pytest.fixture(autouse=True)
def isolated_media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "public"
    settings.PRIVATE_STORAGE_ROOT = tmp_path / "private"


def test_image_upload_validates_decoding_and_minimum_dimensions():
    spoofed = VehicleMediaUploadForm(
        data={"media_type": "image", "order": 0, "is_public": True},
        files={"file": SimpleUploadedFile("fake.jpg", b"not-an-image", content_type="image/jpeg")},
    )
    too_small = VehicleMediaUploadForm(
        data={"media_type": "image", "order": 0, "is_public": True},
        files={"file": _image_upload(width=319, height=180)},
    )
    valid = VehicleMediaUploadForm(
        data={"media_type": "image", "order": 0, "is_public": True},
        files={"file": _image_upload()},
    )

    assert spoofed.is_valid() is False
    assert too_small.is_valid() is False
    assert valid.is_valid() is True


def test_derivatives_are_bounded_metadata_free_and_idempotent():
    resource = VehicleResource.objects.create(
        title="Original privado",
        resource_type=VehicleResource.ResourceType.IMAGE,
        original_file=_image_upload(),
    )

    ensure_public_vehicle_image(resource)
    resource.refresh_from_db()
    variants = list(resource.image_variants.order_by("format", "width"))

    assert resource.original_file.storage.exists(resource.original_file.name)
    assert [item.width for item in variants if item.format == "webp"] == [480, 960, 1440]
    assert len(variants) <= 6
    assert resource.file.name == next(
        item.file.name for item in variants if item.format == "webp" and item.width == 1440
    )
    if features.check("avif"):
        assert [item.width for item in variants if item.format == "avif"] == [480, 960, 1440]

    webp = next(item for item in variants if item.format == "webp" and item.width == 960)
    with webp.file.open("rb") as generated_file:
        generated = Image.open(generated_file)
        generated.load()
        assert "exif" not in generated.info
        assert generated.size == (960, 540)
        generated.close()

    before = [(item.format, item.width, item.content_hash, item.file.name) for item in variants]
    ensure_public_vehicle_image(resource)
    after = [
        (item.format, item.width, item.content_hash, item.file.name)
        for item in resource.image_variants.order_by("format", "width")
    ]
    assert after == before


def test_hidden_vehicle_keeps_original_private_and_withdraws_public_variants():
    brand = VehicleBrand.objects.create(name="Marca RCT")
    model = VehicleModel.objects.create(brand=brand, name="Modelo RCT")
    vehicle = Vehicle.objects.create(
        brand=brand,
        model=model,
        year=2026,
        public_slug="vehicle-image-rct",
        status=Vehicle.Status.AVAILABLE,
        published_at=timezone.now(),
    )
    resource = VehicleResource.objects.create(
        title="Fotografía RCT",
        resource_type=VehicleResource.ResourceType.IMAGE,
        original_file=_image_upload(),
    )
    VehicleMedia.objects.create(vehicle=vehicle, resource=resource, is_public=True)
    ensure_public_vehicle_image(resource)

    assert withdraw_public_vehicle_image(resource) is False
    Vehicle.objects.filter(pk=vehicle.pk).update(status=Vehicle.Status.HIDDEN)
    assert withdraw_public_vehicle_image(resource) is True
    resource.refresh_from_db()

    assert not resource.file
    assert resource.original_file.storage.exists(resource.original_file.name)
    assert resource.image_variants.count() == 0


def test_legacy_invalid_demo_is_preserved_privately_and_quarantined():
    brand = VehicleBrand.objects.create(name="Marca legado")
    model = VehicleModel.objects.create(brand=brand, name="Modelo legado")
    vehicle = Vehicle.objects.create(
        brand=brand,
        model=model,
        year=2026,
        public_slug="legacy-image-rct",
        status=Vehicle.Status.AVAILABLE,
        published_at=timezone.now(),
    )
    resource = VehicleResource.objects.create(
        title="Demo heredada",
        resource_type=VehicleResource.ResourceType.IMAGE,
        file=_image_upload(name="legacy.png", width=1, height=1),
    )
    VehicleMedia.objects.create(vehicle=vehicle, resource=resource, is_public=True)
    stdout = StringIO()
    stderr = StringIO()

    call_command("migrate_vehicle_images", apply=True, stdout=stdout, stderr=stderr)
    resource.refresh_from_db()

    assert "en cuarentena: 1" in stdout.getvalue()
    assert "ValidationError" in stderr.getvalue()
    assert not resource.file
    assert resource.original_file.storage.exists(resource.original_file.name)
