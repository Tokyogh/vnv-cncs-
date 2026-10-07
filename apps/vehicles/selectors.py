from __future__ import annotations

from django.db.models import Prefetch, Q

from apps.accounts.scopes import scope_queryset_to_user_branches
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleMedia, VehicleModel, VehiclePartSpecification

VEHICLE_SCOPE_PERMISSIONS = ("vehicles.view", "vehicles.manage", "vehicles.publish")


def accessible_vehicle_queryset(user, *, permission_codes=VEHICLE_SCOPE_PERMISSIONS):
    return scope_queryset_to_user_branches(
        Vehicle.objects.filter(is_deleted=False),
        user=user,
        permission_codes=permission_codes,
        branch_lookup="branch",
    )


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


def internal_vehicle_queryset(*, user, query: str = "", status: str = "", branch=None, sort: str = ""):
    qs = (
        accessible_vehicle_queryset(user)
        .select_related("brand", "model", "branch", "branch__company")
        .prefetch_related("media", "highlights")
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
    ordering = {
        "newest": ("-created_at",), "price_asc": ("price", "-created_at"),
        "price_desc": ("-price", "-created_at"), "year_desc": ("-year", "-created_at"),
    }.get(sort, ("-is_featured", "-created_at"))
    return qs.order_by(*ordering)


def vehicle_detail_queryset(user, *, permission_codes=VEHICLE_SCOPE_PERMISSIONS):
    return (
        accessible_vehicle_queryset(user, permission_codes=permission_codes)
        .select_related("brand", "model", "branch", "branch__company")
        .prefetch_related(
            Prefetch("media", queryset=VehicleMedia.objects.select_related("resource").order_by("order", "id")),
            Prefetch("part_specs", queryset=VehiclePartSpecification.objects.select_related("image").order_by("order", "id")),
            "highlights",
        )
    )


def brand_list_queryset():
    return VehicleBrand.objects.order_by("name")


def model_list_queryset():
    return VehicleModel.objects.select_related("brand").order_by("brand__name", "name")
