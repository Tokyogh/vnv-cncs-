from celery import shared_task

from apps.continuity.models import BackupRecord
from apps.continuity.services import execute_backup


@shared_task(bind=True, autoretry_for=(), retry_backoff=False)
def run_backup_task(self, backup_id: int):
    record = BackupRecord.objects.get(pk=backup_id)
    execute_backup(record)
    return str(record.public_id)
