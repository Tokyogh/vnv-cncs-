from django.db import transaction
from django.utils import timezone
from apps.audit.services import audit_log
from apps.vehicles.models import Vehicle
@transaction.atomic
def publish_vehicle(*, vehicle, actor):
    before = {'status': vehicle.status}
    vehicle.status = Vehicle.Status.AVAILABLE; vehicle.published_at = timezone.now(); vehicle.save(update_fields=['status','published_at','updated_at'])
    audit_log(user=actor, action='vehicles.publish', target=vehicle, before=before, after={'status': vehicle.status})
    return vehicle
@transaction.atomic
def hide_vehicle(*, vehicle, actor):
    before = {'status': vehicle.status}; vehicle.status = Vehicle.Status.HIDDEN; vehicle.save(update_fields=['status','updated_at'])
    audit_log(user=actor, action='vehicles.hide', target=vehicle, before=before, after={'status': vehicle.status}); return vehicle
