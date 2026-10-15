"""Django application configuration for the sri integration domain."""

from django.apps import AppConfig


class SriIntegrationConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.sri_integration"
    verbose_name = "Integración SRI base"
