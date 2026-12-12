"""ES: Este módulo implementa consultas de lectura conscientes de autorización para el dominio de cuentas.

EN: This module implements authorization-aware read queries for the accounts domain.

Contexto existente / Existing context:
Read queries and authorization-aware selectors for the accounts domain.
"""

from __future__ import annotations

from django.db.models import Count, Prefetch, Q, QuerySet
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, User, UserRole
from apps.accounts.scopes import accessible_management_branch_ids, assignable_role_queryset_for
from apps.analytics.permissions import ANALYTICS_GLOBAL_PERMISSION, ANALYTICS_SECTION_PERMISSIONS


# ES: Estos módulos contienen capacidades que pueden ampliar privilegios, exponer
# información financiera o afectar controles operativos. La marca es informativa;
# la autorización continúa resolviéndose exclusivamente en backend.
# EN: These modules contain capabilities that may expand privileges, expose
# financial data, or affect operational controls. The marker is informational;
# authorization continues to be resolved exclusively in the backend.
SENSITIVE_PERMISSION_MODULES = {
    "accounts",
    "analytics",
    "approvals",
    "audit",
    "continuity",
    "data",
    "enterprise",
    "invoices",
    "privacy",
    "reports",
    "security",
    "sri",
}

ROLE_CATEGORY_BY_CODE = {
    "superadmin": "Dirección",
    "admin_general": "Dirección",
    "admin_sucursal": "Administración",
    "gerente_comercial": "Ventas",
    "vendedor": "Ventas",
    "marketing": "CRM",
    "soporte_cliente": "Atención al cliente",
    "facturacion": "Facturación",
    "jefe_inventario": "Inventario",
    "bodega": "Logística",
    "asesor_postventa": "Postventa",
    "auditor": "Administración",
    "cliente": "Atención al cliente",
}


def manageable_users_queryset(user, *, active_only: bool = False) -> QuerySet[User]:
    """Users the actor can manage in the HTML backend.

    Global actors (any role assignment with the management permission without a
    branch) keep full reach. Branch-bound actors only see users tied to their
    accessible branches: through an active role assignment in those branches or
    through their optional main branch.
    """
    branch_ids = accessible_management_branch_ids(user)
    if branch_ids is None:
        return User.objects.all().order_by("username")
    if not branch_ids:
        return User.objects.none()
    qs = User.objects.filter(
        Q(branch_id__in=branch_ids)
        | Q(user_roles__is_active=True, user_roles__role__is_active=True, user_roles__branch_id__in=branch_ids)
    )
    if active_only:
        qs = qs.filter(is_active=True)
    return qs.distinct().order_by("username")


def user_list_queryset(
    user,
    *,
    query: str = "",
    role=None,
    branch=None,
    status: str = "",
) -> QuerySet[User]:
    now = timezone.now()
    non_client_role_ids = Role.objects.exclude(code="cliente").values("pk")
    effective_worker_assignment = (
        Q(user_roles__is_active=True)
        & Q(user_roles__role__is_active=True)
        & Q(user_roles__role_id__in=non_client_role_ids)
        & (Q(user_roles__starts_at__isnull=True) | Q(user_roles__starts_at__lte=now))
        & (Q(user_roles__expires_at__isnull=True) | Q(user_roles__expires_at__gt=now))
    )
    worker_roles = UserRole.objects.filter(
        is_active=True,
        role__is_active=True,
    ).exclude(role__code="cliente").filter(
        Q(starts_at__isnull=True) | Q(starts_at__lte=now),
        Q(expires_at__isnull=True) | Q(expires_at__gt=now),
    ).select_related("role", "branch").order_by("role__level", "role__name", "branch__name")
    qs = (
        manageable_users_queryset(user)
        .filter(Q(is_superuser=True) | Q(is_staff=True) | effective_worker_assignment)
        .select_related("branch")
        .prefetch_related(
            Prefetch(
                "user_roles",
                queryset=worker_roles,
                to_attr="active_user_roles",
            )
        )
        .annotate(active_roles_count=Count("user_roles", filter=effective_worker_assignment, distinct=True))
        .distinct()
    )
    if query:
        qs = qs.filter(
            Q(username__icontains=query)
            | Q(email__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(phone__icontains=query)
        )
    if role:
        qs = qs.filter(effective_worker_assignment, user_roles__role=role)
    if branch:
        qs = qs.filter(Q(branch=branch) | (effective_worker_assignment & Q(user_roles__branch=branch)))
    if status == "active":
        qs = qs.filter(is_active=True)
    elif status == "inactive":
        qs = qs.filter(is_active=False)
    return qs


def user_detail_queryset(user) -> QuerySet[User]:
    return manageable_users_queryset(user).select_related("branch").prefetch_related("user_roles__role", "user_roles__branch")


def active_roles_queryset() -> QuerySet[Role]:
    return Role.objects.filter(is_active=True).prefetch_related("permissions").order_by("level", "name")


def analytics_visibility_roles_queryset(
    actor: User,
    *,
    query: str = "",
    category: str = "",
) -> QuerySet[Role]:
    """Return roles within the actor hierarchy with BI impact annotations."""

    analytics_codes = tuple(ANALYTICS_SECTION_PERMISSIONS.values()) + (
        ANALYTICS_GLOBAL_PERMISSION,
        "analytics.view",
        "analytics.export",
    )
    now = timezone.now()
    effective_assignment = (
        Q(user_roles__is_active=True, user_roles__role__is_active=True)
        & (Q(user_roles__starts_at__isnull=True) | Q(user_roles__starts_at__lte=now))
        & (Q(user_roles__expires_at__isnull=True) | Q(user_roles__expires_at__gt=now))
    )
    qs = (
        assignable_role_queryset_for(actor, active_only=False)
        .prefetch_related(
            Prefetch(
                "permissions",
                queryset=PermissionCode.objects.filter(code__in=analytics_codes).order_by("code"),
                to_attr="analytics_permissions",
            )
        )
        .annotate(
            active_users_count=Count(
                "user_roles__user_id",
                filter=effective_assignment & Q(user_roles__user__is_active=True),
                distinct=True,
            ),
            active_assignments_count=Count("user_roles", filter=effective_assignment, distinct=True),
            branch_count=Count(
                "user_roles__branch_id",
                filter=effective_assignment & Q(user_roles__branch__isnull=False),
                distinct=True,
            ),
        )
        .order_by("level", "name")
    )
    if query:
        qs = qs.filter(
            Q(name__icontains=query)
            | Q(code__icontains=query)
            | Q(description__icontains=query)
            | Q(permissions__name__icontains=query)
            | Q(permissions__code__icontains=query)
            | Q(permissions__module__icontains=query)
        ).distinct()
    if category:
        category_codes = [code for code, label in ROLE_CATEGORY_BY_CODE.items() if label == category]
        if category_codes:
            qs = qs.filter(code__in=category_codes)
        elif category == "Personalizado":
            qs = qs.filter(role_type=Role.RoleType.CUSTOM)
        elif category == "Operación":
            qs = qs.exclude(code__in=ROLE_CATEGORY_BY_CODE).exclude(role_type=Role.RoleType.CUSTOM)
        else:
            qs = qs.none()
    return qs


def role_business_category(role: Role) -> str:
    """Return an organizational label that never grants permissions."""

    return ROLE_CATEGORY_BY_CODE.get(role.code, "Personalizado" if role.role_type == Role.RoleType.CUSTOM else "Operación")


def active_user_roles_for(user: User) -> QuerySet[UserRole]:
    return user.user_roles.filter(is_active=True).select_related("role", "branch").order_by("role__level", "role__name")


def visible_user_roles_for(actor: User, target_user: User) -> list[UserRole]:
    """Active role bindings of target_user the actor may manage and see.

    Only bindings within the actor's real authority are returned, so a
    branch-bound manager does not leak global or more privileged assignments.
    """
    from apps.accounts.scopes import role_binding_in_authority

    qs = active_user_roles_for(target_user)
    if getattr(actor, "is_superuser", False):
        return list(qs)
    return [binding for binding in qs if role_binding_in_authority(actor=actor, role=binding.role, branch=binding.branch)]


def effective_permission_rows_for(actor: User, target_user: User) -> list[dict]:
    """Explain current effective permissions without leaking hidden role bindings.

    Only assignments that are effective now and that the actor is authorized to
    manage are considered. Multiple roles can contribute the same permission; a
    global source expands that permission to the whole company, otherwise the
    result keeps the union of the explicitly assigned branches.
    """

    from apps.accounts.scopes import role_binding_in_authority

    bindings = target_user.active_role_assignments().select_related("role", "branch").prefetch_related(
        "role__permissions"
    )
    if not getattr(actor, "is_superuser", False):
        bindings = [
            binding
            for binding in bindings
            if role_binding_in_authority(actor=actor, role=binding.role, branch=binding.branch)
        ]

    permissions: dict[str, dict] = {}
    for binding in bindings:
        branch = binding.branch
        for permission in binding.role.permissions.all():
            row = permissions.setdefault(
                permission.code,
                {
                    "code": permission.code,
                    "name": permission.name,
                    "description": permission.description,
                    "module": permission.module,
                    "is_sensitive": permission.module in SENSITIVE_PERMISSION_MODULES,
                    "is_global": False,
                    "branches": {},
                    "sources": [],
                },
            )
            if branch is None:
                row["is_global"] = True
                row["branches"].clear()
            elif not row["is_global"]:
                row["branches"][branch.pk] = branch.name
            row["sources"].append(
                {
                    "role_code": binding.role.code,
                    "role_name": binding.role.name,
                    "branch_id": branch.pk if branch else None,
                    "branch_name": branch.name if branch else "Toda la empresa",
                }
            )

    rows = []
    for row in permissions.values():
        row["branches"] = [
            {"id": branch_id, "name": name}
            for branch_id, name in sorted(row["branches"].items(), key=lambda item: item[1].casefold())
        ]
        row["sources"].sort(
            key=lambda source: (
                source["role_name"].casefold(),
                source["branch_name"].casefold(),
            )
        )
        rows.append(row)
    return sorted(rows, key=lambda row: (row["module"].casefold(), row["name"].casefold(), row["code"]))
