import pytest

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.accounts.services import assign_role_to_user


@pytest.mark.django_db
def test_user_can_login_with_email(client, django_user_model):
    django_user_model.objects.create_user(username="ana", email="ana@example.com", password="VinovaTest2026*")
    response = client.post("/accounts/login/", {"username": "ana@example.com", "password": "VinovaTest2026*"})
    assert response.status_code == 302


@pytest.mark.django_db
def test_role_assignment_service_reactivates_role(django_user_model):
    actor = django_user_model.objects.create_superuser(username="admin", email="admin@example.com", password="x")
    user = django_user_model.objects.create_user(username="ana", email="ana@example.com", password="x")
    role = Role.objects.create(code="vendedor", name="Vendedor")
    user_role = UserRole.objects.create(user=user, role=role, is_active=False)
    assign_role_to_user(actor=actor, user=user, role=role)
    user_role.refresh_from_db()
    assert user_role.is_active is True


@pytest.mark.django_db
def test_permission_code_from_multiple_roles(django_user_model):
    user = django_user_model.objects.create_user(username="ana", email="ana@example.com", password="x")
    p1 = PermissionCode.objects.create(module="vehicles", code="vehicles.view", name="Ver vehículos")
    p2 = PermissionCode.objects.create(module="accounts", code="accounts.manage_users", name="Gestionar usuarios")
    role1 = Role.objects.create(code="vendedor", name="Vendedor")
    role2 = Role.objects.create(code="admin_sucursal", name="Administrador de sucursal")
    role1.permissions.add(p1)
    role2.permissions.add(p2)
    UserRole.objects.create(user=user, role=role1)
    UserRole.objects.create(user=user, role=role2)
    assert user.has_perm_code("vehicles.view")
    assert user.has_perm_code("accounts.manage_users")
