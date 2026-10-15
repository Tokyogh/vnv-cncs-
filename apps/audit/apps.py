"""Django application configuration for the audit domain."""

from django.apps import AppConfig


class AuditConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.audit"
    verbose_name = "Auditoría"

    def ready(self):
        from apps.audit import signals  # noqa: F401
