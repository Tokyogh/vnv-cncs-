from __future__ import annotations

from django.http import Http404

from apps.customers.models import Customer
from apps.vehicles.models import CustomerVehicle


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
