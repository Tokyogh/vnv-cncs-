from __future__ import annotations

from django.db.models import Count, Prefetch, Q, QuerySet

from apps.accounts.models import Role, User, UserRole


def user_list_queryset(*, query: str = "") -> QuerySet[User]:
    qs = (
        User.objects.select_related("branch")
        .prefetch_related(
            Prefetch(
                "user_roles",
                queryset=UserRole.objects.filter(is_active=True).select_related("role", "branch"),
                to_attr="active_user_roles",
            )
        )
        .annotate(active_roles_count=Count("user_roles", filter=Q(user_roles__is_active=True), distinct=True))
        .order_by("username")
    )
    if query:
        qs = qs.filter(
            Q(username__icontains=query)
            | Q(email__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(phone__icontains=query)
        )
    return qs


def user_detail_queryset() -> QuerySet[User]:
    return User.objects.select_related("branch").prefetch_related("user_roles__role", "user_roles__branch")


def active_roles_queryset() -> QuerySet[Role]:
    return Role.objects.filter(is_active=True).prefetch_related("permissions").order_by("level", "name")


def active_user_roles_for(user: User) -> QuerySet[UserRole]:
    return user.user_roles.filter(is_active=True).select_related("role", "branch").order_by("role__level", "role__name")
