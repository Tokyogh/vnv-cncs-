"""ES: Verifica la explicación segura de permisos efectivos de múltiples roles.

EN: Verifies the secure explanation of effective permissions from multiple roles.
"""

from datetime import timedelta

import pytest
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.accounts.selectors import effective_permission_rows_for
from apps.branches.models import Branch
from apps.companies.models import Company


@pytest.fixture
def permission_context(django_user_model):
    company = Company.objects.create(
        legal_name="Vinova R7 S.A.",
        commercial_name="Vinova R7",
        ruc="1799999999001",
    )
    branch_a = Branch.objects.create(company=company, name="Quito Norte", code="r7-quito", city="Quito")
    branch_b = Branch.objects.create(company=company, name="Cuenca Centro", code="r7-cuenca", city="Cuenca")
    manage_users = PermissionCode.objects.create(
        module="accounts", code="accounts.manage_users", name="Gestionar usuarios"
    )
    assign_roles = PermissionCode.objects.create(
        module="accounts", code="accounts.assign_roles", name="Asignar roles"
    )
    view_sales = PermissionCode.objects.create(module="sales", code="sales.quote", name="Consultar ventas")
    view_bi, _ = PermissionCode.objects.get_or_create(
        module="analytics", code="analytics.view", defaults={"name": "Consultar BI"}
    )

    owner_role = Role.objects.create(code="owner_r7", name="Owner R7", level=1)
    owner_role.permissions.add(manage_users, assign_roles)
    actor = django_user_model.objects.create_user(
        username="owner-r7", email="owner-r7@example.com", password="x"
    )
    UserRole.objects.create(user=actor, role=owner_role)

    target = django_user_model.objects.create_user(
        username="multi-role-r7", email="multi-role-r7@example.com", password="x"
    )
    seller = Role.objects.create(code="seller_r7", name="Ventas R7", level=50)
    seller.permissions.add(view_sales, view_bi)
    inventory = Role.objects.create(code="inventory_r7", name="Inventario R7", level=50)
    inventory.permissions.add(view_bi)
    UserRole.objects.create(user=target, role=seller, branch=branch_a)
    UserRole.objects.create(user=target, role=inventory, branch=branch_b)
    return {
        "actor": actor,
        "target": target,
        "branch_a": branch_a,
        "branch_b": branch_b,
        "view_bi": view_bi,
    }


@pytest.mark.django_db
def test_effective_permissions_combine_sources_and_branch_scope(permission_context):
    rows = effective_permission_rows_for(permission_context["actor"], permission_context["target"])
    by_code = {row["code"]: row for row in rows}

    bi = by_code["analytics.view"]
    assert bi["is_sensitive"] is True
    assert bi["is_global"] is False
    assert [branch["name"] for branch in bi["branches"]] == ["Cuenca Centro", "Quito Norte"]
    assert {source["role_code"] for source in bi["sources"]} == {"seller_r7", "inventory_r7"}
    assert [branch["name"] for branch in by_code["sales.quote"]["branches"]] == ["Quito Norte"]


@pytest.mark.django_db
def test_global_source_expands_only_its_permission(permission_context):
    global_role = Role.objects.create(code="global_bi_r7", name="BI global R7", level=40)
    global_role.permissions.add(permission_context["view_bi"])
    UserRole.objects.create(user=permission_context["target"], role=global_role)

    rows = effective_permission_rows_for(permission_context["actor"], permission_context["target"])
    by_code = {row["code"]: row for row in rows}

    assert by_code["analytics.view"]["is_global"] is True
    assert by_code["analytics.view"]["branches"] == []
    assert by_code["sales.quote"]["is_global"] is False


@pytest.mark.django_db
def test_expired_or_inactive_assignments_are_not_reported_as_effective(permission_context):
    expired_role = Role.objects.create(code="expired_r7", name="Vencido R7", level=50)
    expired_permission = PermissionCode.objects.create(
        module="reports", code="reports.r7_expired", name="Reporte vencido"
    )
    expired_role.permissions.add(expired_permission)
    UserRole.objects.create(
        user=permission_context["target"],
        role=expired_role,
        branch=permission_context["branch_a"],
        starts_at=timezone.now() - timedelta(days=2),
        expires_at=timezone.now() - timedelta(days=1),
    )

    rows = effective_permission_rows_for(permission_context["actor"], permission_context["target"])

    assert "reports.r7_expired" not in {row["code"] for row in rows}


@pytest.mark.django_db
def test_branch_manager_cannot_infer_hidden_global_permission(permission_context, django_user_model):
    branch_manager_role = Role.objects.create(code="branch_manager_r7", name="Gerencia local R7", level=20)
    branch_manager_role.permissions.add(
        PermissionCode.objects.get(code="accounts.manage_users"),
        PermissionCode.objects.get(code="accounts.assign_roles"),
    )
    branch_manager = django_user_model.objects.create_user(
        username="branch-manager-r7", email="branch-manager-r7@example.com", password="x"
    )
    UserRole.objects.create(
        user=branch_manager,
        role=branch_manager_role,
        branch=permission_context["branch_a"],
    )
    privileged_role = Role.objects.create(code="hidden_owner_r7", name="Owner oculto R7", level=1)
    privileged_permission = PermissionCode.objects.create(
        module="security", code="security.hidden_r7", name="Seguridad global oculta"
    )
    privileged_role.permissions.add(privileged_permission)
    UserRole.objects.create(user=permission_context["target"], role=privileged_role)

    rows = effective_permission_rows_for(branch_manager, permission_context["target"])

    assert "security.hidden_r7" not in {row["code"] for row in rows}
    assert "analytics.view" in {row["code"] for row in rows}


@pytest.mark.django_db
def test_user_detail_renders_permission_origin_and_scope(client, permission_context):
    client.force_login(permission_context["actor"])

    response = client.get(f'/accounts/users/{permission_context["target"].pk}/')

    assert response.status_code == 200
    content = response.content.decode()
    assert "Permisos efectivos" in content
    assert "analytics.view" in content
    assert "Ventas R7" in content
    assert "Quito Norte" in content
