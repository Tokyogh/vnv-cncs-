"""ES: Validación y derivados públicos acotados para fotografías vehiculares.

EN: Validation and bounded public derivatives for vehicle photographs.

Los originales se conservan en storage privado. Sólo WebP/AVIF sin metadatos
se publican, con tres anchos máximos y generación idempotente por contenido.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from PIL import Image, ImageOps, UnidentifiedImageError, features


PUBLIC_IMAGE_WIDTHS = (480, 960, 1440)
PUBLIC_IMAGE_MAX_PIXELS = 40_000_000
PUBLIC_IMAGE_FORMATS = ("webp", "avif")
SOURCE_FORMATS = ("JPEG", "PNG", "WEBP")


@dataclass(frozen=True)
class ImageDerivative:
    format: str
    width: int
    height: int
    payload: bytes
    content_hash: str


@dataclass(frozen=True)
class VehicleImagePlan:
    width: int
    height: int
    derivatives: tuple[ImageDerivative, ...]


def _open_image(uploaded_file):
    source_image = None
    image = None
    try:
        uploaded_file.seek(0)
        source_image = Image.open(uploaded_file, formats=list(SOURCE_FORMATS))
        if getattr(source_image, "n_frames", 1) != 1:
            raise ValidationError("La fotografía debe ser una imagen estática.")
        image = ImageOps.exif_transpose(source_image)
        if image is not source_image:
            source_image.close()
            source_image = None
        width, height = image.size
        if width < 320 or height < 180:
            raise ValidationError("La fotografía debe medir al menos 320×180 píxeles.")
        if width * height > PUBLIC_IMAGE_MAX_PIXELS:
            raise ValidationError("La fotografía supera el límite seguro de 40 megapíxeles.")
        image.load()
        return image
    except ValidationError:
        if image is not None:
            image.close()
        if source_image is not None and source_image is not image:
            source_image.close()
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as exc:
        if image is not None:
            image.close()
        if source_image is not None and source_image is not image:
            source_image.close()
        raise ValidationError("El archivo no es una fotografía válida y decodificable.") from exc
    finally:
        try:
            uploaded_file.seek(0)
        except (AttributeError, ValueError):
            pass


def validate_vehicle_image_upload(uploaded_file) -> None:
    image = _open_image(uploaded_file)
    image.close()


def _normalized_mode(image: Image.Image) -> Image.Image:
    if image.mode in {"RGBA", "LA"} or "transparency" in image.info:
        return image.convert("RGBA")
    return image.convert("RGB")


def _encode(image: Image.Image, image_format: str) -> bytes:
    output = BytesIO()
    if image_format == "webp":
        image.save(output, format="WEBP", quality=82, method=6, optimize=True)
    elif image_format == "avif":
        image.save(output, format="AVIF", quality=68)
    else:  # pragma: no cover - contrato interno cerrado
        raise ValueError(f"Formato derivado no permitido: {image_format}")
    return output.getvalue()


def build_vehicle_image_plan(uploaded_file) -> VehicleImagePlan:
    image = _open_image(uploaded_file)
    try:
        original_width, original_height = image.size
        normalized = _normalized_mode(image)
        try:
            widths = sorted({min(original_width, width) for width in PUBLIC_IMAGE_WIDTHS})
            formats = ["webp"]
            if features.check("avif"):
                formats.append("avif")
            derivatives = []
            for width in widths:
                height = max(1, round(original_height * width / original_width))
                resized = normalized.copy() if width == original_width else normalized.resize(
                    (width, height),
                    Image.Resampling.LANCZOS,
                )
                try:
                    for image_format in formats:
                        payload = _encode(resized, image_format)
                        derivatives.append(
                            ImageDerivative(
                                format=image_format,
                                width=width,
                                height=height,
                                payload=payload,
                                content_hash=hashlib.sha256(payload).hexdigest(),
                            )
                        )
                finally:
                    resized.close()
            return VehicleImagePlan(
                width=original_width,
                height=original_height,
                derivatives=tuple(derivatives),
            )
        finally:
            normalized.close()
    finally:
        image.close()
        uploaded_file.seek(0)


def ensure_public_vehicle_image(resource, *, plan: VehicleImagePlan | None = None):
    """ES: Crea o reutiliza como máximo seis derivados. EN: Creates or reuses at most six derivatives."""

    from apps.vehicles.models import VehicleImageVariant

    if resource.resource_type != resource.ResourceType.IMAGE:
        return resource
    source = resource.original_file or resource.file
    if not source:
        raise ValidationError("El recurso no conserva una imagen fuente.")
    legacy_public_name = resource.file.name if resource.file and not resource.original_file else ""
    if not resource.original_file:
        with source.open("rb") as uploaded_file:
            if plan is None:
                plan = build_vehicle_image_plan(uploaded_file)
            uploaded_file.seek(0)
            original_name = Path(source.name).name or f"vehicle-{resource.pk}.image"
            resource.original_file.save(original_name, uploaded_file, save=False)
    elif plan is None:
        with source.open("rb") as uploaded_file:
            plan = build_vehicle_image_plan(uploaded_file)

    if plan is None:  # pragma: no cover - defensa ante contratos internos futuros
        raise ValidationError("No fue posible preparar las variantes de la fotografía.")

    expected_keys = {(item.format, item.width) for item in plan.derivatives}
    for derivative in plan.derivatives:
        variant = VehicleImageVariant.objects.filter(
            resource=resource,
            format=derivative.format,
            width=derivative.width,
        ).first()
        if (
            variant
            and variant.content_hash == derivative.content_hash
            and variant.file
            and variant.file.storage.exists(variant.file.name)
        ):
            continue
        if variant is None:
            variant = VehicleImageVariant(
                resource=resource,
                format=derivative.format,
                width=derivative.width,
            )
        elif variant.file:
            variant.file.delete(save=False)
        filename = f"{resource.pk}/{derivative.width}.{derivative.format}"
        variant.file.save(filename, ContentFile(derivative.payload), save=False)
        variant.height = derivative.height
        variant.byte_size = len(derivative.payload)
        variant.content_hash = derivative.content_hash
        variant.full_clean()
        variant.save()

    for variant in resource.image_variants.all():
        if (variant.format, variant.width) not in expected_keys:
            variant.file.delete(save=False)
            variant.delete()

    fallback = resource.image_variants.filter(
        format=VehicleImageVariant.Format.WEBP,
    ).order_by("-width").first()
    resource.image_width = plan.width
    resource.image_height = plan.height
    if fallback:
        resource.file.name = fallback.file.name
    resource.save(update_fields=["file", "original_file", "image_width", "image_height", "updated_at"])
    if legacy_public_name and fallback and legacy_public_name != fallback.file.name:
        public_storage = resource.file.storage
        transaction.on_commit(lambda: public_storage.delete(legacy_public_name))
    return resource


def withdraw_public_vehicle_image(resource, *, force: bool = False) -> bool:
    """Retira derivados si el recurso ya no tiene ninguna referencia pública."""

    if resource.resource_type != resource.ResourceType.IMAGE:
        return False
    public_vehicle_filters = {
        "vehicle__is_deleted": False,
        "vehicle__status": "available",
        "vehicle__published_at__isnull": False,
    }
    if not force and resource.vehicle_media.filter(is_public=True, **public_vehicle_filters).exists():
        return False
    if not force and resource.vehicle_part_images.filter(
        **public_vehicle_filters,
    ).exists():
        return False

    legacy_public_name = ""
    public_storage = None
    # Un recurso heredado se copia primero a privado para no perder la fuente.
    if resource.file and not resource.original_file:
        legacy_public_name = resource.file.name
        public_storage = resource.file.storage
        with resource.file.open("rb") as uploaded_file:
            original_name = Path(resource.file.name).name or f"vehicle-{resource.pk}.image"
            resource.original_file.save(original_name, uploaded_file, save=False)
    for variant in resource.image_variants.all():
        variant.file.delete(save=False)
        variant.delete()
    resource.file = ""
    resource.save(update_fields=["file", "original_file", "updated_at"])
    if legacy_public_name and public_storage:
        transaction.on_commit(lambda: public_storage.delete(legacy_public_name))
    return True
