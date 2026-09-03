from __future__ import annotations

from collections.abc import Iterable

from django.db.models import QuerySet


def active_role_assignments(user, *, permission_codes: Iterable[str] | None = None) -> QuerySet:
    """Return role assignments that are active now.

    A role flag alone is not enough: delayed assignments and expired assignments
    must not grant operational access. Keeping this query centralized prevents
    views, APIs and background flows from implementing different scope rules.
    """

    qs = user.active_role_assignments()
    if permission_codes:
        qs = qs.filter(role__permissions__code__in=tuple(permission_codes))
    return qs.distinct()


def accessible_branch_ids(user, *, permission_codes: Iterable[str]) -> tuple[int, ...] | None:
    """Return allowed branch IDs or ``None`` for explicitly global scope.

    A branch-less role assignment is treated as global only for the permission
    being evaluated. This avoids promoting a user to global access merely
    because they hold an unrelated global role.
    """

    if not user or not getattr(user, "is_authenticated", False):
        return ()
    if user.is_superuser:
        return None

    assignments = active_role_assignments(user, permission_codes=permission_codes)
    if assignments.filter(branch__isnull=True).exists():
        return None
    return tuple(assignments.exclude(branch__isnull=True).values_list("branch_id", flat=True).distinct())


def scope_queryset_to_user_branches(
    queryset: QuerySet,
    *,
    user,
    permission_codes: Iterable[str],
    branch_lookup: str = "branch",
) -> QuerySet:
    """Apply branch/object scope to a queryset with fail-closed semantics."""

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
