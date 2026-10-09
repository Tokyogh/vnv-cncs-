from __future__ import annotations

from django.db.models import Prefetch, Q
from django.http import Http404
from django.shortcuts import get_object_or_404

from apps.common.search import clean_search_query
from apps.common.modules import is_module_enabled
from apps.customers.models import Customer
from apps.post_sales.models import ServiceOrder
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
    data = {
        "vehicle_count": active_links.count(),
        "recent_vehicles": list(active_links[:3]),
    }
    if is_module_enabled("post_sales"):
        service_orders = portal_service_orders_queryset(customer)
        data["open_service_count"] = service_orders.filter(
            status__in=(ServiceOrder.Status.SCHEDULED, ServiceOrder.Status.IN_PROGRESS)
        ).count()
        data["next_service_order"] = service_orders.filter(
            status=ServiceOrder.Status.SCHEDULED, scheduled_at__isnull=False
        ).order_by("scheduled_at").first()
    return data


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


def portal_service_orders_queryset(customer: Customer):
    return (
        ServiceOrder.objects.filter(
            customer=customer,
            vehicle__customer_links__customer=customer,
            vehicle__customer_links__is_active=True,
            vehicle__is_deleted=False,
        )
        .exclude(status=ServiceOrder.Status.DRAFT)
        .select_related("branch", "vehicle", "vehicle__brand", "vehicle__model", "responsible")
        .prefetch_related("lines")
        .distinct()
    )


def portal_service_order_detail(*, customer: Customer, order_pk: int) -> ServiceOrder:
    return get_object_or_404(
        portal_service_orders_queryset(customer).prefetch_related("history"),
        pk=order_pk,
    )
