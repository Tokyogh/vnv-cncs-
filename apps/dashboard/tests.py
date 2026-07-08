import pytest

from apps.accounts.models import PermissionCode, Role, UserRole


@pytest.mark.django_db
def test_public_home_is_available_without_login(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Concesionaria automotriz" in response.content
    assert b"Usuarios y roles" not in response.content


@pytest.mark.django_db
def test_internal_dashboard_requires_login(client):
    response = client.get("/dashboard/")
    assert response.status_code == 302
    assert "/accounts/login/" in response.headers["Location"]


@pytest.mark.django_db
def test_internal_dashboard_requires_permission(client, django_user_model):
    user = django_user_model.objects.create_user(username="cliente", email="cliente@example.com", password="x")
    client.force_login(user)
    response = client.get("/dashboard/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_staff_user_can_access_internal_dashboard(client, django_user_model):
    user = django_user_model.objects.create_user(username="staff", email="staff@example.com", password="x")
    permission = PermissionCode.objects.create(module="dashboard", code="dashboard.view", name="Ver dashboard")
    role = Role.objects.create(code="gerente_comercial", name="Gerente comercial")
    role.permissions.add(permission)
    UserRole.objects.create(user=user, role=role)
    client.force_login(user)
    response = client.get("/dashboard/")
    assert response.status_code == 200
    assert b"Dashboard interno" in response.content


@pytest.mark.django_db
def test_common_user_profile_does_not_expose_staff_navigation(client, django_user_model):
    user = django_user_model.objects.create_user(username="cliente", email="cliente2@example.com", password="x")
    client.force_login(user)
    response = client.get("/accounts/profile/")
    assert response.status_code == 200
    assert b"Usuarios y roles" not in response.content
    assert b"Empresas" not in response.content
    assert b"Panel interno" not in response.content
