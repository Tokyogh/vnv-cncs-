"""ES: Configura la aplicación de citas comerciales.

EN: Configures the commercial appointments application.
"""

from django.apps import AppConfig


class AppointmentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.appointments"
    verbose_name = "Citas comerciales"
