"""Django application configuration for the security center domain."""

from django.apps import AppConfig


class SecurityCenterConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.security_center"
    verbose_name = "Seguridad y hardening"

    def ready(self):
        from apps.security_center import checks, signals  # noqa: F401
