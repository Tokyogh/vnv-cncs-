"""ES: Tareas asíncronas de entrega de notificaciones.

EN: Asynchronous notification delivery tasks.
"""

from celery import shared_task
from django.db.models import Q
from django.utils import timezone

from apps.notifications.models import NotificationDelivery
from apps.notifications.services import process_external_delivery


@shared_task(
    bind=True,
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=True,
    retry_jitter=True,
    max_retries=3,
)
def process_notification_delivery(self, delivery_id: int):
    """ES: Procesa una entrega persistida. EN: Processes a persisted delivery."""

    delivery = process_external_delivery(delivery_id=delivery_id)
    return {"delivery_id": delivery.pk, "status": delivery.status}


@shared_task
def process_due_notification_deliveries(limit: int = 100):
    """ES: Recupera colas pendientes y reintentos vencidos. EN: Recovers queued and due retry deliveries."""

    due_ids = list(
        NotificationDelivery.objects.filter(
            Q(status=NotificationDelivery.Status.QUEUED)
            | Q(status=NotificationDelivery.Status.RETRY, next_attempt_at__lte=timezone.now())
        )
        .order_by("created_at")
        .values_list("pk", flat=True)[: max(1, min(limit, 500))]
    )
    for delivery_id in due_ids:
        process_notification_delivery.delay(delivery_id)
    return {"scheduled": len(due_ids)}
