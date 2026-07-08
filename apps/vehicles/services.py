from __future__ import annotations

from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.audit.services import audit_log
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


def _unique_vehicle_slug(vehicle: Vehicle) -> str:
    base = slugify(f"{vehicle.year}-{vehicle.brand.name}-{vehicle.model.name}-{vehicle.version or vehicle.vin}")[:150]
    base = base or f"vehiculo-{vehicle.vin.lower()}"
    candidate = base
    counter = 2
    qs = Vehicle.objects.all()
    if vehicle.pk:
        qs = qs.exclude(pk=vehicle.pk)
    while qs.filter(public_slug=candidate).exists():
        suffix = f"-{counter}"
        candidate = f"{base[:180-len(suffix)]}{suffix}"
        counter += 1
    return candidate


def _vehicle_snapshot(vehicle: Vehicle) -> dict:
    return {
        "brand": vehicle.brand_id,
        "model": vehicle.model_id,
        "branch": vehicle.branch_id,
        "year": vehicle.year,
        "version": vehicle.version,
        "vin": vehicle.vin,
        "plate": vehicle.plate,
        "status": vehicle.status,
        "price": str(vehicle.price) if vehicle.price is not None else None,
        "is_featured": vehicle.is_featured,
    }


@transaction.atomic
def create_vehicle(*, actor, form) -> Vehicle:
    vehicle = form.save(commit=False)
    vehicle.public_slug = _unique_vehicle_slug(vehicle)
    if vehicle.status == Vehicle.Status.AVAILABLE and not vehicle.published_at:
        vehicle.published_at = timezone.now()
    vehicle.save()
    form.save_m2m()
    audit_log(user=actor, action="vehicles.create", target=vehicle, after=_vehicle_snapshot(vehicle))
    return vehicle


@transaction.atomic
def update_vehicle(*, actor, vehicle: Vehicle, form) -> Vehicle:
    before = _vehicle_snapshot(vehicle)
    vehicle = form.save(commit=False)
    vehicle.public_slug = _unique_vehicle_slug(vehicle)
    if vehicle.status == Vehicle.Status.AVAILABLE and not vehicle.published_at:
        vehicle.published_at = timezone.now()
    vehicle.save()
    form.save_m2m()
    audit_log(user=actor, action="vehicles.update", target=vehicle, before=before, after=_vehicle_snapshot(vehicle))
    return vehicle


@transaction.atomic
def publish_vehicle(*, vehicle: Vehicle, actor) -> Vehicle:
    before = _vehicle_snapshot(vehicle)
    vehicle.status = Vehicle.Status.AVAILABLE
    vehicle.published_at = timezone.now()
    vehicle.save(update_fields=["status", "published_at", "updated_at"])
    audit_log(user=actor, action="vehicles.publish", target=vehicle, before=before, after=_vehicle_snapshot(vehicle))
    return vehicle


@transaction.atomic
def hide_vehicle(*, vehicle: Vehicle, actor) -> Vehicle:
    before = _vehicle_snapshot(vehicle)
    vehicle.status = Vehicle.Status.HIDDEN
    vehicle.save(update_fields=["status", "updated_at"])
    audit_log(user=actor, action="vehicles.hide", target=vehicle, before=before, after=_vehicle_snapshot(vehicle))
    return vehicle


@transaction.atomic
def archive_vehicle(*, vehicle: Vehicle, actor) -> Vehicle:
    before = _vehicle_snapshot(vehicle)
    vehicle.status = Vehicle.Status.ARCHIVED
    vehicle.save(update_fields=["status", "updated_at"])
    audit_log(user=actor, action="vehicles.archive", target=vehicle, before=before, after=_vehicle_snapshot(vehicle))
    return vehicle


@transaction.atomic
def create_brand(*, actor, form) -> VehicleBrand:
    brand = form.save()
    audit_log(user=actor, action="vehicles.brand_create", target=brand, after={"name": brand.name, "is_active": brand.is_active})
    return brand


@transaction.atomic
def create_model(*, actor, form) -> VehicleModel:
    model = form.save()
    audit_log(user=actor, action="vehicles.model_create", target=model, after={"brand": model.brand_id, "name": model.name})
    return model
