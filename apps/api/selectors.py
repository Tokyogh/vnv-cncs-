from __future__ import annotations

from collections.abc import Iterable

from django.db.models import QuerySet


def integration_branch_ids(user, permission_codes: Iterable[str] = ("integrations.view", "integrations.manage")) -> set[int] | None:
    """Return allowed branches, or ``None`` when the user has global scope."""
    if getattr(user, "is_superuser", False):
        return None
    assignments = user.user_roles.filter(
        is_active=True,
        role__is_active=True,
        role__permissions__code__in=tuple(permission_codes),
    ).distinct()
    if assignments.filter(branch__isnull=True).exists():
        return None
    return set(assignments.filter(branch__isnull=False).values_list("branch_id", flat=True))


def scope_integration_queryset(queryset: QuerySet, user, branch_lookup: str) -> QuerySet:
    branch_ids = integration_branch_ids(user)
    if branch_ids is None:
        return queryset
    return queryset.filter(**{f"{branch_lookup}__in": branch_ids})
