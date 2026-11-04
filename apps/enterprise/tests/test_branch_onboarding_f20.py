"""ES: Regresiones F20 del onboarding calculado por sucursal.

EN: F20 regression coverage for calculated branch onboarding.
"""

import pytest
from django.urls import reverse

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.enterprise.selectors import branch_onboarding_progress


@pytest.fixture
def onboarding_context(django_user_model):
    company = Company.objects.create(legal_name="Onboarding F20 SA", commercial_name="Onboarding F20", ruc="1792223334001")
    branch_a = Branch.objects.create(
        company=company,
        name="Sucursal autorizada",
        code="ONB-A",
        city="Quito",
        address="Dirección de prueba",
        phone="0991112233",
        opening_hours="Lunes a viernes",
        services=["Ventas"],
    )
    branch_b = Branch.objects.create(company=company, name="Sucursal fuera de alcance", code="ONB-B", city="Cuenca")
    permission = PermissionCode.objects.create(module="branches", code="branches.manage", name="Gestionar sucursales")
    role = Role.objects.create(code="onboarding-manager", name="Gestor onboarding")
    role.permissions.add(permission)
    user = django_user_model.objects.create_user(username="onboarding-user", email="onboarding@example.com", password="x")
    UserRole.objects.create(user=user, role=role, branch=branch_a)
    return user, branch_a, branch_b


@pytest.mark.django_db
def test_onboarding_is_calculated_without_creating_business_data(onboarding_context):
    _user, branch, _other = onboarding_context
    progress = branch_onboarding_progress(branch)
    states = {item["code"]: item for item in progress["checklist"]}
    assert states["branch_data"]["complete"] is True
    assert states["workers"]["count"] == 1
    assert states["permissions"]["count"] == 1
    assert states["services"]["complete"] is True
    assert states["sri"]["optional"] is True
    assert progress["required_total"] == 8
    assert progress["percent"] == 50


@pytest.mark.django_db
def test_branch_scoped_manager_cannot_select_another_branch(client, onboarding_context):
    user, branch_a, branch_b = onboarding_context
    client.force_login(user)
    allowed = client.get(reverse("enterprise:branch_onboarding"), {"branch": branch_a.pk})
    denied_selection = client.get(reverse("enterprise:branch_onboarding"), {"branch": branch_b.pk})
    assert allowed.status_code == 200
    assert allowed.context["branch"] == branch_a
    assert denied_selection.status_code == 200
    assert "branch" not in denied_selection.context
    assert denied_selection.context["form"].errors.as_data()["branch"][0].code == "invalid_choice"


@pytest.mark.django_db
def test_user_without_branch_permission_cannot_view_onboarding(client, django_user_model, onboarding_context):
    user = django_user_model.objects.create_user(username="no-onboarding", email="no-onboarding@example.com", password="x")
    client.force_login(user)
    assert client.get(reverse("enterprise:branch_onboarding")).status_code == 403
