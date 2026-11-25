"""ES: Verifica la administración segura de visibilidad analítica por rol.

EN: Verifies secure administration of analytics visibility per role.
"""

import pytest

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.audit.models import AuditLog
from apps.branches.models import Branch
from apps.companies.models import Company


def _permission(code, name=None):
    permission, _ = PermissionCode.objects.get_or_create(
        code=code,
        defaults={"module": code.split(".")[0], "name": name or code},
    )
    return permission


@pytest.fixture
def role_visibility_context(django_user_model):
    company = Company.objects.create(
        legal_name="Roles R7 S.A.", commercial_name="Roles R7", ruc="1799999999027"
    )
    branch_a = Branch.objects.create(company=company, name="Roles Quito", code="roles-quito", city="Quito")
    branch_b = Branch.objects.create(company=company, name="Roles Cuenca", code="roles-cuenca", city="Cuenca")

    actor_role = Role.objects.create(code="analytics_owner_r7", name="Owner analítico R7", level=5)
    actor_role.permissions.add(
        _permission("analytics.manage_visibility", "Administrar visibilidad analítica"),
        _permission("accounts.manage_users", "Gestionar usuarios"),
    )
    actor = django_user_model.objects.create_user(
        username="analytics-owner-r7", email="analytics-owner-r7@example.com", password="x"
    )
    UserRole.objects.create(user=actor, role=actor_role)

    target_role = Role.objects.create(
        code="commercial_custom_r7",
        name="Comercial personalizado R7",
        description="Analítica comercial acotada",
        role_type=Role.RoleType.CUSTOM,
        level=50,
    )
    target_role.permissions.add(
        _permission("analytics.view", "Ver analítica comercial"),
        _permission("analytics.view_crm", "Consultar CRM analítico"),
        _permission("customers.view", "Ver clientes"),
    )
    employee_a = django_user_model.objects.create_user(
        username="employee-a-r7", email="employee-a-r7@example.com", password="x"
    )
    employee_b = django_user_model.objects.create_user(
        username="employee-b-r7", email="employee-b-r7@example.com", password="x"
    )
    UserRole.objects.create(user=employee_a, role=target_role, branch=branch_a)
    UserRole.objects.create(user=employee_b, role=target_role, branch=branch_b)

    higher_role = Role.objects.create(code="higher_owner_r7", name="Dirección superior R7", level=1)
    higher_role.permissions.add(_permission("analytics.view_revenue", "Consultar ingresos y cobros"))
    return {
        "actor": actor,
        "actor_role": actor_role,
        "target_role": target_role,
        "higher_role": higher_role,
        "branch_a": branch_a,
        "employee_a": employee_a,
    }


@pytest.mark.django_db
def test_role_list_searches_permissions_and_shows_impact(client, role_visibility_context):
    client.force_login(role_visibility_context["actor"])

    response = client.get("/accounts/roles/analytics/", {"q": "CRM", "category": "Personalizado"})

    assert response.status_code == 200
    content = response.content.decode()
    assert "Comercial personalizado R7" in content
    assert "2 usuarios" in content
    assert "2 asignaciones" in content
    assert "Dirección superior R7" not in content


@pytest.mark.django_db
def test_branch_bound_visibility_manager_cannot_edit_global_role(
    client, role_visibility_context, django_user_model
):
    local_manager = django_user_model.objects.create_user(
        username="local-analytics-r7", email="local-analytics-r7@example.com", password="x"
    )
    UserRole.objects.create(
        user=local_manager,
        role=role_visibility_context["actor_role"],
        branch=role_visibility_context["branch_a"],
    )
    client.force_login(local_manager)

    response = client.get("/accounts/roles/analytics/")

    assert response.status_code == 403


@pytest.mark.django_db
def test_visibility_change_requires_explicit_impact_confirmation(client, role_visibility_context):
    client.force_login(role_visibility_context["actor"])
    role = role_visibility_context["target_role"]

    response = client.post(
        f"/accounts/roles/{role.pk}/analytics/",
        {"visibility": ["analytics.view_sales", "analytics.view_revenue"]},
    )

    assert response.status_code == 200
    role.refresh_from_db()
    assert set(role.permissions.filter(module="analytics").values_list("code", flat=True)) == {
        "analytics.view",
        "analytics.view_crm",
    }
    assert AuditLog.objects.filter(action="accounts.role.analytics_visibility_updated").count() == 0


@pytest.mark.django_db
def test_dependent_visibility_cannot_be_granted_without_data_domain(client, role_visibility_context):
    client.force_login(role_visibility_context["actor"])
    role = role_visibility_context["target_role"]

    response = client.post(
        f"/accounts/roles/{role.pk}/analytics/",
        {"visibility": ["analytics.view_global", "analytics.export"], "confirm_changes": "on"},
    )

    assert response.status_code == 200
    assert "requieren al menos un dominio de datos" in response.content.decode()
    assert role.permissions.filter(code="analytics.view_crm").exists()


@pytest.mark.django_db
def test_confirmed_change_preserves_unrelated_permissions_and_is_audited(client, role_visibility_context):
    client.force_login(role_visibility_context["actor"])
    role = role_visibility_context["target_role"]

    response = client.post(
        f"/accounts/roles/{role.pk}/analytics/",
        {
            "visibility": ["analytics.view_sales", "analytics.view_revenue", "analytics.export"],
            "confirm_changes": "on",
        },
    )

    assert response.status_code == 302
    role.refresh_from_db()
    assert set(role.permissions.filter(module="analytics").values_list("code", flat=True)) == {
        "analytics.view",
        "analytics.view_sales",
        "analytics.view_revenue",
        "analytics.export",
    }
    assert role.permissions.filter(code="customers.view").exists()
    log = AuditLog.objects.get(action="accounts.role.analytics_visibility_updated")
    assert log.object_id == str(role.pk)
    assert log.metadata["affected_users"] == 2
    assert log.metadata["affected_assignments"] == 2
    assert "analytics.view_crm" in log.metadata["removed"]
    assert "analytics.view_revenue" in log.metadata["added"]
    assert log.is_sensitive is True


@pytest.mark.django_db
def test_actor_cannot_edit_role_above_hierarchy_by_direct_url(client, role_visibility_context):
    client.force_login(role_visibility_context["actor"])

    response = client.get(f'/accounts/roles/{role_visibility_context["higher_role"].pk}/analytics/')

    assert response.status_code == 404


@pytest.mark.django_db
def test_clearing_all_domains_removes_base_analytics_access(client, role_visibility_context):
    client.force_login(role_visibility_context["actor"])
    role = role_visibility_context["target_role"]

    response = client.post(
        f"/accounts/roles/{role.pk}/analytics/",
        {"confirm_changes": "on"},
    )

    assert response.status_code == 302
    assert not role.permissions.filter(code__in=("analytics.view", "analytics.view_crm")).exists()
    role_visibility_context["employee_a"].refresh_from_db()
    assert role_visibility_context["employee_a"].can_view_analytics is False
