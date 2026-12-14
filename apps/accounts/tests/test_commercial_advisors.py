"""ES: Regresiones de asesores laborales. EN: Commercial-worker advisor regressions."""

import pytest

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.accounts.scopes import commercial_users_queryset, has_commercial_assignment
from apps.branches.models import Branch
from apps.companies.models import Company

pytestmark = pytest.mark.django_db


def test_only_active_commercial_workers_are_valid_advisors(django_user_model):
    company = Company.objects.create(
        legal_name="Asesores QA S.A.",
        commercial_name="Asesores QA",
        ruc="1794444444001",
    )
    branch = Branch.objects.create(company=company, name="Matriz", code="ADV-QA", city="Quito")
    commercial_permission = PermissionCode.objects.create(
        module="sales",
        code="sales.quote",
        name="Cotizar",
    )
    seller_role = Role.objects.create(code="advisor-qa", name="Asesor QA")
    seller_role.permissions.add(commercial_permission)
    client_role = Role.objects.create(code="cliente-qa", name="Cliente QA")
    advisor = django_user_model.objects.create_user(username="advisor-qa", email="advisor@example.com")
    customer = django_user_model.objects.create_user(username="customer-qa", email="customer@example.com")
    superuser = django_user_model.objects.create_superuser(username="root-qa", email="root@example.com")
    UserRole.objects.create(user=advisor, role=seller_role, branch=branch)
    UserRole.objects.create(user=customer, role=client_role, branch=branch)

    assert has_commercial_assignment(advisor, branch=branch) is True
    assert has_commercial_assignment(customer, branch=branch) is False
    assert has_commercial_assignment(superuser, branch=branch) is False
    assert list(commercial_users_queryset(branch_ids=(branch.pk,))) == [advisor]
