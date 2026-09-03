from __future__ import annotations

from celery import shared_task
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from apps.sales.models import SaleRecord
from apps.sales.services import expire_sale


@shared_task(name="apps.sales.tasks.expire_overdue_sales", ignore_result=False)
def expire_overdue_sales(batch_size: int = 200) -> dict[str, object]:
    """Expire overdue quotes/reservations and release their commitments.

    The service locks every commercial operation, vehicle and stock row before
    changing them. Repeated task execution is therefore safe and idempotent at
    the batch level: records closed by another worker are skipped.
    """

    now = timezone.now()
    candidate_ids = list(
        SaleRecord.objects.filter(is_deleted=False)
        .filter(
            Q(status=SaleRecord.Status.RESERVED, reserved_until__lte=now)
            | Q(status=SaleRecord.Status.QUOTED, valid_until__lt=now.date())
        )
        .order_by("reserved_until", "valid_until", "pk")
        .values_list("pk", flat=True)[: max(1, min(int(batch_size), 1000))]
    )

    expired = 0
    skipped = 0
    errors: list[dict[str, object]] = []
    for sale_id in candidate_ids:
        try:
            sale = SaleRecord.objects.get(pk=sale_id, is_deleted=False)
            expire_sale(actor=None, sale=sale, note="Vencimiento automático de vigencia comercial")
            expired += 1
        except SaleRecord.DoesNotExist:
            skipped += 1
        except ValidationError as exc:
            # A concurrent worker may have closed the operation after candidate
            # selection. Keep the task progressing and return non-sensitive evidence.
            skipped += 1
            errors.append({"sale_id": sale_id, "messages": exc.messages[:3]})

    return {
        "checked": len(candidate_ids),
        "expired": expired,
        "skipped": skipped,
        "errors": errors[:20],
        "executed_at": now.isoformat(),
    }
