from django.db import models

from apps.common.models import TimeStampedModel


class AuditLog(TimeStampedModel):
    user = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="audit_logs")
    action = models.CharField(max_length=120, db_index=True)
    object_repr = models.CharField(max_length=250, blank=True)
    content_type_label = models.CharField(max_length=120, blank=True, db_index=True)
    object_id = models.CharField(max_length=80, blank=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    before = models.JSONField(default=dict, blank=True)
    after = models.JSONField(default=dict, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["action", "created_at"]), models.Index(fields=["content_type_label", "object_id"])]
        verbose_name = "Registro de auditoría"
        verbose_name_plural = "Auditoría"

    def __str__(self):
        return f"{self.action} - {self.object_repr}"
