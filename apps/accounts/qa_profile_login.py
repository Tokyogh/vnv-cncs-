"""ES: Aísla el selector temporal de perfiles sintéticos para QA local.

EN: Isolates the temporary synthetic-profile selector for local QA.
"""

from __future__ import annotations

from dataclasses import dataclass

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from apps.accounts.models import Role, User
from apps.customers.models import Customer


@dataclass(frozen=True)
class QAProfile:
    code: str
    label: str
    user: User


def qa_profile_login_enabled() -> bool:
    """ES: Valida el cierre de entorno cada vez que se consulta la función.

    EN: Validates the environment boundary whenever the feature is queried.
    """

    enabled = bool(getattr(settings, "VINOVA_QA_PROFILE_LOGIN_ENABLED", False))
    if not enabled:
        return False
    environment = str(getattr(settings, "VINOVA_ENVIRONMENT", "")).strip().lower()
    if not settings.DEBUG or environment != "local-qa":
        raise ImproperlyConfigured(
            "El acceso por perfiles QA solo puede activarse con DEBUG=True y VINOVA_ENVIRONMENT=local-qa."
        )
    if not getattr(settings, "VINOVA_QA_PROFILE_ACCOUNTS", {}):
        raise ImproperlyConfigured("No existen cuentas sintéticas configuradas para perfiles QA.")
    return True


def _validate_profile(*, role: Role, user: User) -> None:
    if not user.is_active or user.is_locked:
        raise ImproperlyConfigured(f"La cuenta QA para {role.code} no está disponible.")
    if user.is_staff or user.is_superuser:
        raise ImproperlyConfigured("Las cuentas Staff o superusuario no pueden usarse como perfiles QA.")
    if not user.username.startswith("qa-") or not user.email.lower().endswith(".invalid"):
        raise ImproperlyConfigured("Cada perfil debe usar una cuenta sintética qa-* con correo .invalid.")

    assignments = list(user.active_role_assignments().select_related("role"))
    role_codes = {assignment.role.code for assignment in assignments}
    if role_codes != {role.code}:
        raise ImproperlyConfigured(
            f"La cuenta QA para {role.code} debe conservar exclusivamente ese rol real."
        )
    if not role.permissions.exists():
        raise ImproperlyConfigured(f"El rol {role.code} no concede permisos verificables.")
    if role.code == "cliente" and not Customer.objects.filter(
        account=user,
        is_deleted=False,
        status__in=(Customer.Status.ACTIVE, Customer.Status.VIP),
    ).exists():
        raise ImproperlyConfigured("La cuenta QA cliente requiere un expediente sintético activo vinculado.")


def qa_profile_choices() -> tuple[QAProfile, ...]:
    """ES: Resuelve exclusivamente el mapa cerrado de rol a cuenta del servidor.

    EN: Resolves only the server-side closed role-to-account mapping.
    """

    if not qa_profile_login_enabled():
        return ()
    configured = getattr(settings, "VINOVA_QA_PROFILE_ACCOUNTS", {})
    profiles: list[QAProfile] = []
    for role_code, username in configured.items():
        try:
            role = Role.objects.get(code=role_code, is_active=True)
            user = User.objects.get(username=username)
        except (Role.DoesNotExist, User.DoesNotExist) as exc:
            raise ImproperlyConfigured(
                f"El perfil QA {role_code} no corresponde a un rol y una cuenta existentes."
            ) from exc
        _validate_profile(role=role, user=user)
        profiles.append(QAProfile(code=role.code, label=role.name, user=user))
    return tuple(sorted(profiles, key=lambda profile: profile.label.casefold()))


def resolve_qa_profile(code: str) -> QAProfile:
    """ES: Rechaza valores que no estén en el mapa cerrado presentado por el servidor.

    EN: Rejects values outside the closed map presented by the server.
    """

    for profile in qa_profile_choices():
        if profile.code == code:
            return profile
    raise KeyError(code)
