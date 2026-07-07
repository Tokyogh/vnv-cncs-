from django.db.models import Prefetch
from apps.vehicles.models import Vehicle, VehicleMedia, VehiclePartSpecification

def vehicle_catalog_queryset():
    return (Vehicle.objects.select_related('brand','model','branch')
        .prefetch_related(
            Prefetch('media', queryset=VehicleMedia.objects.select_related('resource').filter(is_public=True).order_by('order','id')),
            Prefetch('part_specs', queryset=VehiclePartSpecification.objects.select_related('image').order_by('order','id')),
            'highlights')
        .filter(is_deleted=False).exclude(status=Vehicle.Status.ARCHIVED))

def public_vehicle_queryset():
    return vehicle_catalog_queryset().filter(status=Vehicle.Status.AVAILABLE)
