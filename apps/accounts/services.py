from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from django.utils import timezone

from apps.accounts.forms import BRANCH_REQUIRED_ROLE_CODES
from apps.accounts.models import Role, UserRole
from apps.audit.services import audit_log

User = get_user_model()


def user_operational_branch(user):
    """Return the first active branch tied to an operational role.

    Sales, invoices and stock modules can use this helper to attribute an action to
    the branch where the worker was operating. The user's optional main branch is a
    fallback only; role-level branch assignment remains the authoritative source.
    """
    user_role = (
        user.user_roles.filter(is_active=True, role__code__in=BRANCH_REQUIRED_ROLE_CODES, branch__isnull=False)
        .select_related("branch", "role")
        .order_by("role__level", "id")
        .first()
    )
    if user_role:
        return user_role.branch
    return getattr(user, "branch", None)


@transaction.atomic
def create_internal_user(*, actor, form):
    user = form.save(commit=False)
    password = form.cleaned_data["password1"]
    validate_password(password, user=user)
    user.set_password(password)
    user.last_password_change_at = timezone.now()
    user.save()
    audit_log(user=actor, action="accounts.user.create", target=user, after={"username": user.username, "email": user.email})
    return user


@transaction.atomic
def update_internal_user(*, actor, user, form):
    before = {
        "email": user.email,
        "is_active": user.is_active,
        "branch_id": user.branch_id,
        "must_change_password": user.must_change_password,
    }
    user = form.save()
    after = {
        "email": user.email,
        "is_active": user.is_active,
        "branch_id": user.branch_id,
        "must_change_password": user.must_change_password,
    }
    audit_log(user=actor, action="accounts.user.update", target=user, before=before, after=after)
    return user


@transaction.atomic
def assign_role_to_user(*, actor, user, role: Role, branch=None, starts_at=None, expires_at=None):
    if role.code in BRANCH_REQUIRED_ROLE_CODES and branch is None:
        raise ValueError("Los roles operativos requieren sucursal específica.")

    user_role, created = UserRole.objects.update_or_create(
        user=user,
        role=role,
        branch=branch,
        defaults={
            "is_active": True,
            "starts_at": starts_at,
            "expires_at": expires_at,
            "assigned_by": actor if getattr(actor, "is_authenticated", False) else None,
        },
    )
    audit_log(
        user=actor,
        action="accounts.role.assign",
        target=user,
        after={"role": role.code, "branch_id": branch.pk if branch else None, "created": created},
    )
    return user_role


@transaction.atomic
def remove_user_role(*, actor, user_role: UserRole):
    user = user_role.user
    before = {"role": user_role.role.code, "branch_id": user_role.branch_id, "is_active": user_role.is_active}
    user_role.is_active = False
    user_role.save(update_fields=["is_active", "updated_at"])
    audit_log(user=actor, action="accounts.role.remove", target=user, before=before, after={"is_active": False})
    return user_role


@transaction.atomic
def toggle_user_active_state(*, actor, user):
    before = {"is_active": user.is_active}
    user.is_active = not user.is_active
    user.save(update_fields=["is_active"])
    audit_log(user=actor, action="accounts.user.toggle_active", target=user, before=before, after={"is_active": user.is_active})
    return user


@transaction.atomic
def set_user_password_by_admin(*, actor, user, password: str, must_change_password: bool = True):
    validate_password(password, user=user)
    user.set_password(password)
    user.must_change_password = must_change_password
    user.failed_login_count = 0
    user.locked_until = None
    user.last_password_change_at = timezone.now()
    user.save(update_fields=["password", "must_change_password", "failed_login_count", "locked_until", "last_password_change_at"])
    audit_log(user=actor, action="accounts.password.admin_set", target=user, after={"must_change_password": must_change_password})
    return user
