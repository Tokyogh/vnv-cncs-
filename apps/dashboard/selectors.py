from django.core.cache import cache
from apps.vehicles.models import Vehicle
def dashboard_metrics():
    key='dashboard:metrics:v1'; data=cache.get(key)
    if data: return data
    data={'available_vehicles': Vehicle.objects.filter(status=Vehicle.Status.AVAILABLE,is_deleted=False).count(), 'reserved_vehicles': Vehicle.objects.filter(status=Vehicle.Status.RESERVED,is_deleted=False).count(), 'sold_vehicles': Vehicle.objects.filter(status=Vehicle.Status.SOLD,is_deleted=False).count(), 'featured_vehicles': Vehicle.objects.filter(is_featured=True,is_deleted=False).count()}
    cache.set(key,data,60); return data
