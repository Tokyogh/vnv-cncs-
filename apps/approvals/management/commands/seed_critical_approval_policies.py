"""ES: Crea de forma idempotente las politicas criticas integradas.

EN: Idempotently creates integrated critical policies.
"""

from django.core.management.base import BaseCommand

from apps.approvals.services import ensure_default_critical_policies


class Command(BaseCommand):
    help = "Crea o conserva las politicas base de aprobacion critica."

    def handle(self, *args, **options):
        policies = ensure_default_critical_policies()
        self.stdout.write(self.style.SUCCESS(f"Politicas criticas disponibles: {len(policies)}"))
