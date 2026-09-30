from __future__ import annotations

from collections.abc import Iterable

from django.db.models import Q
from django.db.models import QuerySet
from django.utils import timezone


def active_role_assignments(user, *, permission_codes: Iterable[str] | None = None) -> QuerySet:
    qs = user.active_role_assignments()
    if permission_codes:
        qs = qs.filter(role__permissions__code__in=tuple(permission_codes))
    return qs.distinct()


def accessible_branch_ids(user, *, permission_codes: Iterable[str]) -> tuple[int, ...] | None:
    if not user or not getattr(user, "is_authenticated", False):
        return ()
    if user.is_superuser:
        return None
    assignments = active_role_assignments(user, permission_codes=permission_codes)
    if assignments.filter(branch__isnull=True).exists():
        return None
    return tuple(assignments.exclude(branch__isnull=True).values_list("branch_id", flat=True).distinct())


def has_global_permission(user, permission_code: str) -> bool:
    return accessible_branch_ids(user, permission_codes=(permission_code,)) is None


def accessible_management_branch_ids(user) -> tuple[int, ...] | None:
    return accessible_branch_ids(user, permission_codes=("accounts.manage_users", "accounts.assign_roles"))


def scope_queryset_to_user_branches(queryset: QuerySet, *, user, permission_codes: Iterable[str], branch_lookup: str = "branch") -> QuerySet:
    branch_ids = accessible_branch_ids(user, permission_codes=permission_codes)
    if branch_ids is None:
        return queryset
    if not branch_ids:
        return queryset.none()
    return queryset.filter(**{f"{branch_lookup}_id__in": branch_ids})


def accessible_branches_queryset(user, *, permission_codes: Iterable[str], active_only: bool = True) -> QuerySet:
    from apps.branches.models import Branch

    qs = Branch.objects.all()
    if active_only:
        qs = qs.filter(is_active=True)
    branch_ids = accessible_branch_ids(user, permission_codes=permission_codes)
    if branch_ids is not None:
        qs = qs.filter(id__in=branch_ids)
    return qs.select_related("company").order_by("company__commercial_name", "name")


def accessible_users_queryset(user, *, permission_codes: Iterable[str], active_only: bool = True) -> QuerySet:
    from apps.accounts.models import User

    qs = User.objects.all()
    if active_only:
        qs = qs.filter(is_active=True)
    branch_ids = accessible_branch_ids(user, permission_codes=permission_codes)
    now = timezone.now()
    role_filters = {
        "user_roles__is_active": True,
        "user_roles__role__is_active": True,
    }
    if branch_ids is not None:
        if not branch_ids:
            return qs.none()
        return users_in_branches_queryset(branch_ids, active_only=active_only)
    qs = qs.filter(
        Q(user_roles__starts_at__isnull=True) | Q(user_roles__starts_at__lte=now),
        Q(user_roles__expires_at__isnull=True) | Q(user_roles__expires_at__gt=now),
        **role_filters,
    )
    return qs.distinct().order_by("first_name", "last_name", "username")


def users_in_branches_queryset(branch_ids: Iterable[int], *, active_only: bool = True) -> QuerySet:
    from apps.accounts.models import User

    qs = User.objects.all()
    if active_only:
        qs = qs.filter(is_active=True)
    now = timezone.now()
    return (
        qs.filter(
            Q(user_roles__starts_at__isnull=True) | Q(user_roles__starts_at__lte=now),
            Q(user_roles__expires_at__isnull=True) | Q(user_roles__expires_at__gt=now),
            user_roles__is_active=True,
            user_roles__role__is_active=True,
            user_roles__branch_id__in=tuple(branch_ids),
        )
        .distinct()
        .order_by("first_name", "last_name", "username")
    )
