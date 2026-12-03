"""ES: Provisiona explícitamente cuentas sintéticas para el selector QA local.

EN: Explicitly provisions synthetic accounts for the local QA selector.
"""

from __future__ import annotations

from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.forms import BRANCH_REQUIRED_ROLE_CODES
from apps.accounts.models import Role, User, UserRole
from apps.accounts.qa_client_services import prepare_qa_client_account
from apps.accounts.qa_profile_login import qa_profile_login_enabled
from apps.audit.services import audit_log
from apps.branches.models import Branch
from apps.companies.models import Company

QA_COMPANY_RUC = "1799999999001"
QA_BRANCH_CODE = "qa-local"


class Command(BaseCommand):
    """ES: Valida y crea perfiles sintéticos sin modificar cuentas existentes.

    EN: Validates and creates synthetic profiles without modifying existing accounts.
    """

    help = "Provisiona las cuentas sintéticas declaradas para el selector temporal QA local."

    def add_arguments(self, parser):
        parser.add_argument(
            "--branch-id",
            type=int,
            help="Sucursal sintética para perfiles cuyo rol exige alcance territorial.",
        )
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Crea las cuentas. Sin esta opción solo valida la configuración.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        """ES: Aplica el mapa cerrado solo tras validar entorno, roles y sucursal.

        EN: Applies the closed map only after validating environment, roles, and branch.
        """

        try:
            qa_profile_login_enabled()
        except ImproperlyConfigured as exc:
            raise CommandError(str(exc)) from exc

        from django.conf import settings

        configured = dict(settings.VINOVA_QA_PROFILE_ACCOUNTS)
        roles = {role.code: role for role in Role.objects.filter(code__in=configured, is_active=True)}
        missing = sorted(set(configured) - set(roles))
        if missing:
            raise CommandError(f"No existen roles activos para: {', '.join(missing)}.")
        if any(not roles[code].permissions.exists() for code in configured):
            raise CommandError("Todos los roles QA deben conservar permisos reales verificables.")

        branch = None
        scoped_codes = set(configured) & BRANCH_REQUIRED_ROLE_CODES
        if scoped_codes:
            if options.get("branch_id"):
                branch = Branch.objects.filter(pk=options["branch_id"], is_active=True).first()
                if branch is None:
                    raise CommandError("La sucursal QA indicada no existe o está inactiva.")
            elif options["apply"]:
                branch = self._local_qa_branch(configured=configured, scoped_codes=scoped_codes)
                self.stdout.write(
                    f"Sucursal sintética local disponible: {branch.name} ({branch.code})."
                )
            else:
                self.stdout.write(
                    "La sucursal sintética local se creará únicamente al ejecutar con --apply."
                )

        self._validate_usernames(configured)
        if not options["apply"]:
            self.stdout.write(
                f"Validación previa correcta: {len(configured)} perfiles sintéticos; no se modificaron datos."
            )
            return

        users: dict[str, User] = {}
        for role_code, username in configured.items():
            users[role_code] = self._ensure_user(
                role=roles[role_code],
                username=username,
                branch=branch if role_code in BRANCH_REQUIRED_ROLE_CODES else None,
            )

        client = users.get("cliente")
        if client is not None:
            actor = users.get("superadmin") or users.get("admin_general")
            if actor is None:
                raise CommandError(
                    "Provisionar el perfil cliente exige incluir superadmin o admin_general sintético."
                )
            try:
                prepare_qa_client_account(actor=actor, user=client)
            except ValidationError as exc:
                raise CommandError("; ".join(exc.messages)) from exc

        self.stdout.write(self.style.SUCCESS(f"Perfiles QA listos: {len(users)} cuentas sintéticas."))

    @staticmethod
    def _local_qa_branch(*, configured: dict[str, str], scoped_codes: set[str]) -> Branch:
        # ES: Una actualización Portable debe conservar el alcance sintético ya
        # validado, sin trasladar cuentas existentes ni crear una sede paralela.
        # EN: A Portable update must preserve the already validated synthetic
        # scope, without moving existing accounts or creating a parallel branch.
        existing_branch_ids = {
            branch_id
            for branch_id in User.objects.filter(
                username__in=[configured[code] for code in scoped_codes],
                branch_id__isnull=False,
            ).values_list("branch_id", flat=True)
        }
        if len(existing_branch_ids) > 1:
            raise CommandError("Las cuentas QA territoriales existentes no comparten una sola sucursal sintética.")
        if existing_branch_ids:
            branch = Branch.objects.filter(pk=next(iter(existing_branch_ids)), is_active=True).first()
            if branch is None or not branch.code.startswith("qa-") or branch.is_public:
                raise CommandError("La sucursal existente de las cuentas QA no cumple el aislamiento sintético.")
            return branch

        company = Company.objects.filter(is_active=True).order_by("id").first()
        if company is None:
            company = Company.objects.create(
                legal_name="VINOVA QA Local",
                commercial_name="VINOVA QA Local",
                ruc=QA_COMPANY_RUC,
                is_active=True,
            )
        branch = Branch.objects.filter(company=company, code=QA_BRANCH_CODE).first()
        if branch is not None:
            if not branch.is_active:
                branch.is_active = True
                branch.save(update_fields=["is_active", "updated_at"])
            return branch
        branch = Branch.objects.filter(code=QA_BRANCH_CODE, is_active=True).first()
        if branch is not None:
            return branch
        return Branch.objects.create(
            company=company,
            name="Sede QA Local",
            code=QA_BRANCH_CODE,
            city="Quito",
            address="Sucursal sintética local para perfiles QA.",
            is_public=False,
            is_active=True,
        )

    @staticmethod
    def _validate_usernames(configured: dict[str, str]) -> None:
        usernames = list(configured.values())
        if len(usernames) != len(set(usernames)):
            raise CommandError("Cada perfil QA debe usar una cuenta sintética diferente.")
        if any(not username.startswith("qa-") for username in usernames):
            raise CommandError("Todos los usuarios sintéticos deben comenzar con qa-.")

    @staticmethod
    def _ensure_user(*, role: Role, username: str, branch: Branch | None) -> User:
        user = User.objects.filter(username=username).first()
        if user is not None:
            assignments = user.active_role_assignments()
            role_codes = set(assignments.values_list("role__code", flat=True))
            expected_branch_id = branch.pk if branch is not None else None
            branch_scope_is_exact = (
                user.branch_id == expected_branch_id
                and assignments.filter(role=role, branch_id=expected_branch_id).exists()
            )
            if (
                not user.is_active
                or user.is_staff
                or user.is_superuser
                or not user.email.lower().endswith(".invalid")
                or role_codes != {role.code}
                or not branch_scope_is_exact
            ):
                raise CommandError(
                    f"La cuenta existente {username} no cumple el aislamiento sintético de {role.code}."
                )
            return user

        user = User(
            username=username,
            email=f"{username}@example.invalid",
            first_name="QA",
            last_name=role.name,
            branch=branch,
            is_active=True,
            is_staff=False,
            is_superuser=False,
        )
        user.set_unusable_password()
        user.save()
        UserRole.objects.create(user=user, role=role, branch=branch)
        audit_log(
            user=user,
            action="qa.profile_provision",
            target=user,
            after={"role": role.code, "synthetic": True},
        )
        return user
