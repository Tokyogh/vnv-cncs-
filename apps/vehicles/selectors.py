from __future__ import annotations

from django.db.models import Prefetch, Q

from apps.vehicles.models import Vehicle, VehicleBrand, VehicleMedia, VehicleModel, VehiclePartSpecification


def vehicle_catalog_queryset():
    return (
        Vehicle.objects.select_related("brand", "model", "branch", "branch__company")
        .prefetch_related(
            Prefetch("media", queryset=VehicleMedia.objects.select_related("resource").filter(is_public=True).order_by("order", "id")),
            Prefetch("part_specs", queryset=VehiclePartSpecification.objects.select_related("image").order_by("order", "id")),
            "highlights",
        )
        .filter(is_deleted=False)
        .exclude(status=Vehicle.Status.ARCHIVED)
    )


def public_vehicle_queryset():
    return vehicle_catalog_queryset().filter(
        status=Vehicle.Status.AVAILABLE,
        published_at__isnull=False,
    )


def internal_vehicle_queryset(*, query: str = "", status: str = "", branch=None):
    qs = (
        Vehicle.objects.select_related("brand", "model", "branch", "branch__company")
        .prefetch_related("media", "highlights")
        .filter(is_deleted=False)
        .order_by("-is_featured", "-created_at")
    )
    if query:
        qs = qs.filter(
            Q(brand__name__icontains=query)
            | Q(model__name__icontains=query)
            | Q(version__icontains=query)
            | Q(internal_code__icontains=query)
            | Q(vin__icontains=query)
            | Q(plate__icontains=query)
            | Q(color__icontains=query)
            | Q(branch__name__icontains=query)
            | Q(branch__city__icontains=query)
        )
    if status:
        qs = qs.filter(status=status)
    if branch:
        qs = qs.filter(branch=branch)
    return qs


def vehicle_detail_queryset():
    return (
        Vehicle.objects.select_related("brand", "model", "branch", "branch__company")
        .prefetch_related(
            Prefetch("media", queryset=VehicleMedia.objects.select_related("resource").order_by("order", "id")),
            Prefetch("part_specs", queryset=VehiclePartSpecification.objects.select_related("image").order_by("order", "id")),
            "highlights",
        )
        .filter(is_deleted=False)
    )


def brand_list_queryset():
    return VehicleBrand.objects.order_by("name")


def model_list_queryset():
    return VehicleModel.objects.select_related("brand").order_by("brand__name", "name")
