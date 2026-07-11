from django.db.models import Count

from apps.continuity.models import BackupRecord, RestoreDrill


def continuity_metrics():
    latest = BackupRecord.objects.order_by("-created_at").first()
    return {
        "total": BackupRecord.objects.count(),
        "completed": BackupRecord.objects.filter(status__in=[BackupRecord.Status.COMPLETED, BackupRecord.Status.VERIFIED]).count(),
        "failed": BackupRecord.objects.filter(status=BackupRecord.Status.FAILED).count(),
        "verified": BackupRecord.objects.filter(status=BackupRecord.Status.VERIFIED).count(),
        "restore_passed": RestoreDrill.objects.filter(status=RestoreDrill.Status.PASSED).count(),
        "latest": latest,
    }
