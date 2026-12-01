"""ES: Recupera cuotas QA concretas sin vaciar Redis ni sesiones.

EN: Recovers specific QA quotas without flushing Redis or sessions.
"""

from django.core.management.base import BaseCommand, CommandError

from apps.accounts.qa_profile_login import qa_profile_login_enabled
from apps.common.rate_limit import clear_public_rate_limit


class Command(BaseCommand):
    help = "Restablece cuotas del selector QA para una IP y un perfil autorizados."

    def add_arguments(self, parser):
        parser.add_argument("--client-ip", required=True)
        parser.add_argument("--profile", required=True)

    def handle(self, *args, **options):
        if not qa_profile_login_enabled():
            raise CommandError("El selector QA local no está habilitado.")
        client_ip = options["client_ip"].strip()
        profile = options["profile"].strip()
        if not client_ip or not profile:
            raise CommandError("--client-ip y --profile son obligatorios.")

        deleted = sum(
            (
                clear_public_rate_limit(
                    scope="qa-profile-login-profile",
                    client_ip=client_ip,
                    client_identity=profile,
                ),
                clear_public_rate_limit(
                    scope="qa-profile-login-global",
                    client_ip=client_ip,
                ),
                clear_public_rate_limit(
                    scope="qa-profile-login",
                    client_ip=client_ip,
                ),
            )
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Cuotas QA restablecidas para {profile} en {client_ip}: {deleted} claves eliminadas."
            )
        )
