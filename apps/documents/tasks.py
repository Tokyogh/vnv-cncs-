"""ES: Tareas de cuarentena e inspección de archivos.

EN: File quarantine and inspection tasks.
"""

from celery import shared_task
from django.db.models import Q
from django.utils import timezone

from apps.documents.models import FileSecurityInspection
from apps.documents.security import process_file_inspection


@shared_task
def process_file_security_inspection(inspection_id: int):
    """ES: Inspecciona un archivo persistido. EN: Inspects a persisted file."""

    inspection = process_file_inspection(inspection_id=inspection_id)
    return {"inspection_id": inspection.pk, "status": inspection.overall_status}


@shared_task
def process_due_file_security_inspections(limit: int = 50):
    """ES: Recupera inspecciones pendientes o reintentables. EN: Recovers pending or retryable inspections."""

    ids = list(
        FileSecurityInspection.objects.filter(
            Q(overall_status=FileSecurityInspection.OverallStatus.PENDING)
            | Q(overall_status=FileSecurityInspection.OverallStatus.ERROR, next_attempt_at__lte=timezone.now())
        )
        .order_by("created_at")
        .values_list("pk", flat=True)[: max(1, min(limit, 200))]
    )
    for inspection_id in ids:
        process_file_security_inspection.delay(inspection_id)
    return {"scheduled": len(ids)}
