from django.core.cache import cache

from apps.accounts.models import User
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.vehicles.models import Vehicle
from apps.vehicles.selectors import public_vehicle_queryset


def dashboard_metrics():
    key = "dashboard:metrics:v6"
    data = cache.get(key)
    if data:
        return data
    data = {
        "active_companies": Company.objects.filter(is_active=True).count(),
        "active_branches": Branch.objects.filter(is_active=True).count(),
        "active_users": User.objects.filter(is_active=True).count(),
        "available_vehicles": Vehicle.objects.filter(status=Vehicle.Status.AVAILABLE, is_deleted=False).count(),
        "reserved_vehicles": Vehicle.objects.filter(status=Vehicle.Status.RESERVED, is_deleted=False).count(),
        "sold_vehicles": Vehicle.objects.filter(status=Vehicle.Status.SOLD, is_deleted=False).count(),
        "featured_vehicles": Vehicle.objects.filter(is_featured=True, is_deleted=False).count(),
        "customers_total": Customer.objects.filter(is_deleted=False).count(),
        "customers_prospect": Customer.objects.filter(status=Customer.Status.PROSPECT, is_deleted=False).count(),
        "customers_active": Customer.objects.filter(status__in=[Customer.Status.ACTIVE, Customer.Status.VIP], is_deleted=False).count(),
    }
    cache.set(key, data, 60)
    return data


def public_home_context():
    """Datos seguros para la portada pública.

    Solo se exponen conteos y vehículos publicables. Nada de usuarios, roles,
    permisos, auditoría, ventas internas o métricas administrativas.
    """

    vehicles_qs = public_vehicle_queryset()
    branches_qs = Branch.objects.filter(is_active=True).select_related("company")
    featured = list(vehicles_qs.filter(is_featured=True)[:6])
    latest = list(vehicles_qs[:6])
    return {
        "featured_vehicles": featured,
        "latest_vehicles": latest,
        "display_vehicles": featured or latest,
        "public_vehicle_count": vehicles_qs.count(),
        "public_branch_count": branches_qs.count(),
        "public_branches": branches_qs[:4],
    }
