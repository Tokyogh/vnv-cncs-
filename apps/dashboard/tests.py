import pytest

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.dashboard.services import dashboard_profile_for_user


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
def test_common_user_dashboard_redirects_to_profile(client, django_user_model):
    user = django_user_model.objects.create_user(username="cliente", email="cliente@example.com", password="x")
    client.force_login(user)
    response = client.get("/dashboard/")
    assert response.status_code == 302
    assert response.headers["Location"] == "/accounts/profile/"


@pytest.mark.django_db
def test_role_router_sends_seller_to_seller_dashboard(client, django_user_model):
    user = django_user_model.objects.create_user(username="seller", email="seller@example.com", password="x")
    perms = []
    for code in ["dashboard.view", "sales.quote", "sales.reserve", "customers.view", "vehicles.view"]:
        module = code.split(".")[0]
        perms.append(PermissionCode.objects.create(module=module, code=code, name=code))
    role = Role.objects.create(code="vendedor", name="Vendedor")
    role.permissions.add(*perms)
    UserRole.objects.create(user=user, role=role)
    client.force_login(user)
    response = client.get("/dashboard/")
    assert response.status_code == 200
    assert b"Ventas y atenci" in response.content
    assert b"/dashboard/seller/" in response.content
    response = client.get("/dashboard/seller/")
    assert response.status_code == 200
    assert b"Dashboard vendedor" in response.content
    assert b"Usuarios y roles" not in response.content


@pytest.mark.django_db
def test_admin_dashboard_exposes_staff_management(client, django_user_model):
    user = django_user_model.objects.create_user(username="admin", email="admin@example.com", password="x")
    perms = []
    for code in ["dashboard.view", "accounts.manage_users", "companies.manage", "branches.manage"]:
        module = code.split(".")[0]
        perms.append(PermissionCode.objects.create(module=module, code=code, name=code))
    role = Role.objects.create(code="admin_general", name="Administrador general")
    role.permissions.add(*perms)
    UserRole.objects.create(user=user, role=role)
    client.force_login(user)
    assert dashboard_profile_for_user(user).code == "admin"
    response = client.get("/dashboard/")
    assert response.status_code == 200
    assert b"Administraci" in response.content
    assert b"Usuarios y roles" in response.content
    response = client.get("/dashboard/admin/")
    assert response.status_code == 200
    assert b"Dashboard administrador" in response.content


@pytest.mark.django_db
def test_common_user_profile_does_not_expose_staff_navigation(client, django_user_model):
    user = django_user_model.objects.create_user(username="cliente", email="cliente2@example.com", password="x")
    client.force_login(user)
    response = client.get("/accounts/profile/")
    assert response.status_code == 200
    assert b"Usuarios y roles" not in response.content
    assert b"Empresas" not in response.content
    assert b"Panel interno" not in response.content
