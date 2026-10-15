"""Django application configuration for the help center domain."""

from django.apps import AppConfig


class HelpCenterConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.help_center"
    verbose_name = "Ayuda y capacitación"
