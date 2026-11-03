"""ES: Configura políticas, solicitudes y ejecutores de aprobaciones críticas.

EN: Configures critical approval policies, requests, and executors.
"""

from django.apps import AppConfig


class ApprovalsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.approvals"
    verbose_name = "Aprobaciones críticas"

    def ready(self):
        """ES: Registra ejecutores propios sin ejecutar operaciones al importar modelos.

        EN: Registers built-in executors without running operations during model import.
        """

        from apps.approvals import executors  # noqa: F401
