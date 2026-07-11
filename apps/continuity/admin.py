from django.contrib import admin

from apps.continuity.models import BackupPolicy, BackupRecord, RestoreDrill


@admin.register(BackupPolicy)
class BackupPolicyAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "frequency", "retention_days", "last_success_at")


@admin.register(BackupRecord)
class BackupRecordAdmin(admin.ModelAdmin):
    list_display = ("public_id", "backup_type", "status", "size_bytes", "created_at", "initiated_by")
    list_filter = ("backup_type", "status")
    readonly_fields = ("public_id", "sha256", "manifest", "archive_path", "size_bytes")


@admin.register(RestoreDrill)
class RestoreDrillAdmin(admin.ModelAdmin):
    list_display = ("public_id", "backup", "status", "environment", "created_at", "performed_by")
    list_filter = ("status",)
