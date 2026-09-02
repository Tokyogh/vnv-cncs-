from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.scopes import accessible_branch_ids
from apps.audit.services import audit_log
from apps.common.db_locks import acquire_transaction_advisory_lock
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel

COMMERCIAL_VEHICLE_STATUSES = {Vehicle.Status.RESERVED, Vehicle.Status.SOLD}
PUBLISHING_VEHICLE_STATUSES = {Vehicle.Status.AVAILABLE, Vehicle.Status.HIDDEN, Vehicle.Status.ARCHIVED}


def _require_vehicle_permission(*, actor, code: str, branch) -> None:
    if actor is None:
        return
    if branch is None:
        if accessible_branch_ids(actor, permission_codes=(code,)) is not None:
            raise ValidationError("No tienes alcance global para gestionar vehículos sin sucursal.")
        return
    if not actor.has_perm_code(code, branch=branch):
        raise ValidationError("No tienes permiso para gestionar vehículos en esta sucursal.")


def _validate_status_change(*, actor, branch, previous: str, new: str) -> None:
    if previous == new:
        return
    if new in COMMERCIAL_VEHICLE_STATUSES or previous in COMMERCIAL_VEHICLE_STATUSES:
        raise ValidationError("Los estados reservado y vendido solo cambian desde el flujo comercial.")
    if not previous:
        if new == Vehicle.Status.AVAILABLE:
            _require_vehicle_permission(actor=actor, code="vehicles.publish", branch=branch)
        return
    if new in PUBLISHING_VEHICLE_STATUSES or previous == Vehicle.Status.AVAILABLE:
        _require_vehicle_permission(actor=actor, code="vehicles.publish", branch=branch)


def _apply_vehicle_data(vehicle: Vehicle, validated_data: dict) -> Vehicle:
    editable_fields = {
        "brand",
        "model",
        "branch",
        "year",
        "version",
        "vin",
        "plate",
        "color",
        "mileage",
        "price",
        "status",
        "short_description",
        "description",
        "is_featured",
    }
    for field, value in validated_data.items():
        if field in editable_fields:
            setattr(vehicle, field, value)
    if vehicle.brand_id and vehicle.model_id and vehicle.model.brand_id != vehicle.brand_id:
        raise ValidationError("El modelo seleccionado no pertenece a la marca indicada.")
    return vehicle


def _prepare_vehicle_identifiers(vehicle: Vehicle) -> None:
    acquire_transaction_advisory_lock(namespace="vehicle-identifiers", value="global")
    if not vehicle.internal_code:
        vehicle.internal_code = vehicle.generate_internal_code()
    vehicle.public_slug = _unique_vehicle_slug(vehicle)


def _locked_vehicle(vehicle: Vehicle) -> Vehicle:
    return Vehicle.objects.select_for_update().get(
        pk=vehicle.pk,
        is_deleted=False,
    )


def _unique_vehicle_slug(vehicle: Vehicle) -> str:
    base = slugify(f"{vehicle.year}-{vehicle.brand.name}-{vehicle.model.name}-{vehicle.version or vehicle.internal_code or vehicle.vin or 'vehiculo'}")[:150]
    base = base or f"vehiculo-{(vehicle.internal_code or vehicle.vin or 'nuevo').lower()}"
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
        "internal_code": vehicle.internal_code,
        "vin": vehicle.vin,
        "plate": vehicle.plate,
        "status": vehicle.status,
        "price": str(vehicle.price) if vehicle.price is not None else None,
        "is_featured": vehicle.is_featured,
    }


@transaction.atomic
def create_vehicle(*, actor, form) -> Vehicle:
    vehicle = create_vehicle_from_data(actor=actor, validated_data=form.cleaned_data)
    form.instance = vehicle
    return vehicle


@transaction.atomic
def create_vehicle_from_data(*, actor, validated_data: dict) -> Vehicle:
    vehicle = _apply_vehicle_data(Vehicle(), validated_data)
    _require_vehicle_permission(actor=actor, code="vehicles.manage", branch=vehicle.branch)
    _validate_status_change(actor=actor, branch=vehicle.branch, previous="", new=vehicle.status)
    _prepare_vehicle_identifiers(vehicle)
    if vehicle.status == Vehicle.Status.AVAILABLE and not vehicle.published_at:
        vehicle.published_at = timezone.now()
    vehicle.full_clean()
    vehicle.save()
    audit_log(
        user=actor,
        action="vehicles.create",
        target=vehicle,
        branch=vehicle.branch,
        after=_vehicle_snapshot(vehicle),
    )
    return vehicle


@transaction.atomic
def update_vehicle(*, actor, vehicle: Vehicle, form) -> Vehicle:
    vehicle = update_vehicle_from_data(actor=actor, vehicle=vehicle, validated_data=form.cleaned_data)
    form.instance = vehicle
    return vehicle


@transaction.atomic
def update_vehicle_from_data(*, actor, vehicle: Vehicle, validated_data: dict) -> Vehicle:
    vehicle = _locked_vehicle(vehicle)
    before = _vehicle_snapshot(vehicle)
    previous_status = vehicle.status
    _require_vehicle_permission(actor=actor, code="vehicles.manage", branch=vehicle.branch)
    vehicle = _apply_vehicle_data(vehicle, validated_data)
    _require_vehicle_permission(actor=actor, code="vehicles.manage", branch=vehicle.branch)
    _validate_status_change(
        actor=actor,
        branch=vehicle.branch,
        previous=previous_status,
        new=vehicle.status,
    )
    _prepare_vehicle_identifiers(vehicle)
    if vehicle.status == Vehicle.Status.AVAILABLE and not vehicle.published_at:
        vehicle.published_at = timezone.now()
    vehicle.full_clean()
    vehicle.save()
    audit_log(
        user=actor,
        action="vehicles.update",
        target=vehicle,
        branch=vehicle.branch,
        before=before,
        after=_vehicle_snapshot(vehicle),
    )
    return vehicle


def _ensure_status_action_allowed(vehicle: Vehicle) -> None:
    if vehicle.status in COMMERCIAL_VEHICLE_STATUSES:
        raise ValidationError("No se puede alterar un vehículo reservado o vendido desde catálogo.")


@transaction.atomic
def publish_vehicle(*, vehicle: Vehicle, actor) -> Vehicle:
    vehicle = _locked_vehicle(vehicle)
    _require_vehicle_permission(actor=actor, code="vehicles.publish", branch=vehicle.branch)
    _ensure_status_action_allowed(vehicle)
    before = _vehicle_snapshot(vehicle)
    vehicle.status = Vehicle.Status.AVAILABLE
    vehicle.published_at = timezone.now()
    vehicle.save(update_fields=["status", "published_at", "updated_at"])
    audit_log(user=actor, action="vehicles.publish", target=vehicle, branch=vehicle.branch, before=before, after=_vehicle_snapshot(vehicle))
    return vehicle


@transaction.atomic
def hide_vehicle(*, vehicle: Vehicle, actor) -> Vehicle:
    vehicle = _locked_vehicle(vehicle)
    _require_vehicle_permission(actor=actor, code="vehicles.publish", branch=vehicle.branch)
    _ensure_status_action_allowed(vehicle)
    before = _vehicle_snapshot(vehicle)
    vehicle.status = Vehicle.Status.HIDDEN
    vehicle.save(update_fields=["status", "updated_at"])
    audit_log(user=actor, action="vehicles.hide", target=vehicle, branch=vehicle.branch, before=before, after=_vehicle_snapshot(vehicle))
    return vehicle


@transaction.atomic
def archive_vehicle(*, vehicle: Vehicle, actor) -> Vehicle:
    vehicle = _locked_vehicle(vehicle)
    _require_vehicle_permission(actor=actor, code="vehicles.publish", branch=vehicle.branch)
    _ensure_status_action_allowed(vehicle)
    before = _vehicle_snapshot(vehicle)
    vehicle.status = Vehicle.Status.ARCHIVED
    vehicle.save(update_fields=["status", "updated_at"])
    audit_log(user=actor, action="vehicles.archive", target=vehicle, branch=vehicle.branch, before=before, after=_vehicle_snapshot(vehicle))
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


def _uploaded_file_metadata(uploaded_file):
    import hashlib
    if not uploaded_file:
        return {"file_hash": "", "mime_type": ""}
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    digest = hashlib.sha256()
    for chunk in uploaded_file.chunks():
        digest.update(chunk)
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    return {"file_hash": digest.hexdigest(), "mime_type": getattr(uploaded_file, "content_type", "") or ""}


@transaction.atomic
def upload_vehicle_media(*, actor, vehicle: Vehicle, form):
    from apps.vehicles.models import VehicleMedia, VehicleResource

    vehicle = _locked_vehicle(vehicle)
    _require_vehicle_permission(actor=actor, code="vehicles.manage", branch=vehicle.branch)
    uploaded_file = form.cleaned_data["file"]
    metadata = _uploaded_file_metadata(uploaded_file)
    resource_type = VehicleResource.ResourceType.IMAGE
    media_type = form.cleaned_data["media_type"]
    if media_type == VehicleMedia.MediaType.MODEL_3D:
        resource_type = VehicleResource.ResourceType.MODEL_3D
    elif media_type == VehicleMedia.MediaType.MANUAL:
        resource_type = VehicleResource.ResourceType.MANUAL
    elif media_type == VehicleMedia.MediaType.VIDEO:
        resource_type = VehicleResource.ResourceType.VIDEO

    resource = VehicleResource.objects.create(
        title=form.cleaned_data.get("title") or uploaded_file.name,
        resource_type=resource_type,
        file=uploaded_file,
        file_hash=metadata["file_hash"],
        mime_type=metadata["mime_type"],
        uploaded_by=actor if getattr(actor, "is_authenticated", False) else None,
    )
    media = VehicleMedia.objects.create(
        vehicle=vehicle,
        resource=resource,
        media_type=media_type,
        title=form.cleaned_data.get("title", ""),
        alt_text=form.cleaned_data.get("alt_text", ""),
        order=form.cleaned_data.get("order") or 0,
        is_public=form.cleaned_data.get("is_public", True),
    )
    audit_log(
        user=actor,
        action="vehicles.media.upload",
        target=vehicle,
        branch=vehicle.branch,
        after={"media_id": media.pk, "resource_id": resource.pk, "media_type": media.media_type, "file_hash": resource.file_hash},
    )
    return media
