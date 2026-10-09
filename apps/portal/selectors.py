from __future__ import annotations

from django.db.models import Prefetch, Q
from django.http import Http404
from django.shortcuts import get_object_or_404

from apps.common.search import clean_search_query
from apps.customers.models import Customer
from apps.vehicles.models import CustomerVehicle, VehicleMedia, VehiclePartSpecification


def portal_customer_for_user(user) -> Customer:
    """Raíz única de ownership para todas las consultas privadas del portal."""
    customer = (
        Customer.objects.filter(account=user, is_deleted=False)
        .select_related("account", "assigned_branch", "assigned_branch__company")
        .first()
    )
    if customer is None:
        raise Http404("La cuenta no tiene un expediente de cliente activo vinculado.")
    return customer


def portal_dashboard_data(customer: Customer) -> dict:
    active_links = (
        CustomerVehicle.objects.filter(customer=customer, is_active=True)
        .select_related("vehicle", "vehicle__brand", "vehicle__model", "vehicle__branch")
        .order_by("-created_at", "-id")
    )
    return {
        "vehicle_count": active_links.count(),
        "recent_vehicles": list(active_links[:3]),
    }


def portal_vehicle_links_queryset(customer: Customer, *, query: str = ""):
    public_media = VehicleMedia.objects.filter(is_public=True).select_related("resource").order_by("order", "id")
    queryset = (
        CustomerVehicle.objects.filter(customer=customer, is_active=True, vehicle__is_deleted=False)
        .select_related(
            "vehicle",
            "vehicle__brand",
            "vehicle__model",
            "vehicle__branch",
            "vehicle__branch__company",
        )
        .prefetch_related(Prefetch("vehicle__media", queryset=public_media))
        .order_by("-created_at", "-id")
    )
    text = clean_search_query(query)
    if text:
        queryset = queryset.filter(
            Q(vehicle__brand__name__icontains=text)
            | Q(vehicle__model__name__icontains=text)
            | Q(vehicle__version__icontains=text)
            | Q(vehicle__plate__istartswith=text)
        )
    return queryset


def portal_vehicle_link_detail(*, customer: Customer, link_pk: int) -> CustomerVehicle:
    public_media = VehicleMedia.objects.filter(is_public=True).select_related("resource").order_by("order", "id")
    specifications = VehiclePartSpecification.objects.select_related("image").order_by("order", "id")
    return get_object_or_404(
        CustomerVehicle.objects.filter(customer=customer, is_active=True, vehicle__is_deleted=False)
        .select_related(
            "vehicle",
            "vehicle__brand",
            "vehicle__model",
            "vehicle__branch",
            "vehicle__branch__company",
        )
        .prefetch_related(
            Prefetch("vehicle__media", queryset=public_media),
            Prefetch("vehicle__part_specs", queryset=specifications),
        ),
        pk=link_pk,
    )
