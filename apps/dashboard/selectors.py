from django.core.cache import cache

from apps.accounts.models import User
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.vehicles.models import Vehicle


def dashboard_metrics():
    key = "dashboard:metrics:v3"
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
    }
    cache.set(key, data, 60)
    return data
