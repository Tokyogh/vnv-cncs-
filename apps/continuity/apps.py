"""Django application configuration for the continuity domain."""

from django.apps import AppConfig


class ContinuityConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.continuity"
    verbose_name = "Continuidad y recuperación"
