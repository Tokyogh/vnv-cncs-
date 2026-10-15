"""Django application configuration for the enterprise domain."""

from django.apps import AppConfig


class EnterpriseConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.enterprise"
    verbose_name = "Centro empresarial"
