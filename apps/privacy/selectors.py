from django.db.models import Count
from django.utils import timezone

from apps.privacy.models import ConsentRecord, DataExportJob, DataSubjectRequest, RetentionPolicy


def privacy_metrics():
    return {
        "requests_total": DataSubjectRequest.objects.count(),
        "requests_open": DataSubjectRequest.objects.exclude(status__in=[DataSubjectRequest.Status.COMPLETED, DataSubjectRequest.Status.REJECTED, DataSubjectRequest.Status.CANCELLED]).count(),
        "identity_pending": DataSubjectRequest.objects.filter(status=DataSubjectRequest.Status.IDENTITY_PENDING).count(),
        "overdue": DataSubjectRequest.objects.filter(due_at__lt=timezone.now()).exclude(status__in=[DataSubjectRequest.Status.COMPLETED, DataSubjectRequest.Status.REJECTED, DataSubjectRequest.Status.CANCELLED]).count(),
        "consents_active": ConsentRecord.objects.filter(status=ConsentRecord.Status.GRANTED).count(),
        "exports_active": DataExportJob.objects.filter(status=DataExportJob.Status.COMPLETED, expires_at__gt=timezone.now()).count(),
        "retention_policies": RetentionPolicy.objects.filter(is_active=True).count(),
    }
