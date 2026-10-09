import pytest
from django.urls import reverse

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.security_center.services import get_security_profile
from apps.vehicles.models import CustomerVehicle, Vehicle, VehicleBrand, VehicleModel


@pytest.fixture
def portal_permission(db):
    permission, _ = PermissionCode.objects.update_or_create(
        code="portal.access", defaults={"module": "portal", "name": "Acceso al portal"}
    )
    role, _ = Role.objects.update_or_create(
        code="cliente", defaults={"name": "Cliente", "level": 100, "is_active": True}
    )
    role.permissions.add(permission)
    return role


@pytest.fixture
def portal_context(django_user_model, portal_permission):
    user = django_user_model.objects.create_user(
        username="portal-client", email="portal-client@example.com", password="VinovaCliente2026!"
    )
    UserRole.objects.create(user=user, role=portal_permission)
    customer = Customer.objects.create(
        first_name="Ana",
        last_name="Portal",
        identification_type=Customer.IdentificationType.CEDULA,
        identification_number="0911453215",
        email=user.email,
        phone="0990000001",
        status=Customer.Status.ACTIVE,
        account=user,
    )
    get_security_profile(user)
    return user, customer


@pytest.mark.django_db
def test_portal_requires_authentication(client):
    response = client.get(reverse("portal:dashboard"))
    assert response.status_code == 302
    assert reverse("accounts:login") in response.url


@pytest.mark.django_db
def test_portal_rejects_user_without_permission(client, django_user_model):
    user = django_user_model.objects.create_user(username="plain", email="plain@example.com", password="x")
    client.force_login(user)
    assert client.get(reverse("portal:dashboard")).status_code == 403


@pytest.mark.django_db
def test_portal_returns_not_found_when_customer_link_is_missing(
    client, django_user_model, portal_permission
):
    user = django_user_model.objects.create_user(
        username="orphan-client", email="orphan@example.com", password="x"
    )
    UserRole.objects.create(user=user, role=portal_permission)
    client.force_login(user)
    assert client.get(reverse("portal:dashboard")).status_code == 404


@pytest.mark.django_db
def test_client_login_lands_on_portal_dashboard(client, portal_context):
    user, _ = portal_context
    response = client.post(
        reverse("accounts:login"),
        {"username": user.email, "password": "VinovaCliente2026!"},
    )
    assert response.status_code == 302
    assert response.url == reverse("portal:dashboard")


@pytest.mark.django_db
def test_dashboard_only_lists_active_vehicles_owned_by_customer(client, portal_context):
    user, customer = portal_context
    other_user = type(user).objects.create_user(
        username="other-client", email="other-client@example.com", password="x"
    )
    other_customer = Customer.objects.create(first_name="Otro", email=other_user.email, account=other_user)
    company = Company.objects.create(
        legal_name="Portal Vehicles S.A.", commercial_name="Portal Vehicles", ruc="1790000000088"
    )
    branch = Branch.objects.create(company=company, name="Matriz", code="POR-01")
    brand = VehicleBrand.objects.create(name="Portal Brand")
    model = VehicleModel.objects.create(brand=brand, name="Portal Model")
    own = Vehicle.objects.create(brand=brand, model=model, year=2025, branch=branch, public_slug="own-portal")
    foreign = Vehicle.objects.create(brand=brand, model=model, year=2024, branch=branch, public_slug="foreign-portal")
    inactive = Vehicle.objects.create(brand=brand, model=model, year=2023, branch=branch, public_slug="inactive-portal")
    CustomerVehicle.objects.create(customer=customer, vehicle=own)
    CustomerVehicle.objects.create(customer=other_customer, vehicle=foreign)
    CustomerVehicle.objects.create(customer=customer, vehicle=inactive, is_active=False)
    client.force_login(user)

    response = client.get(reverse("portal:dashboard"))
    content = response.content.decode()

    assert response.status_code == 200
    assert response.context["vehicle_count"] == 1
    assert "own-portal" not in content  # el slug interno no se expone
    assert "2025" in content
    assert "2024" not in content
    assert "2023" not in content


@pytest.mark.django_db
def test_profile_updates_only_allowed_contact_fields(client, portal_context):
    user, customer = portal_context
    client.force_login(user)
    response = client.post(
        reverse("portal:profile"),
        {
            "phone": "0981112233",
            "whatsapp": "0981112233",
            "address": "Av. Principal 123",
            "city": "Quito",
            "province": "Pichincha",
            "preferred_contact_method": Customer.ContactMethod.WHATSAPP,
            "identification_number": "9999999999",
            "first_name": "Alterada",
            "email": "attacker@example.com",
        },
    )
    assert response.status_code == 302
    customer.refresh_from_db()
    assert customer.phone == "0981112233"
    assert customer.city == "Quito"
    assert customer.identification_number == "0911453215"
    assert customer.first_name == "Ana"
    assert customer.email == user.email


@pytest.mark.django_db
def test_portal_dashboard_query_count_is_bounded(client, portal_context, django_assert_max_num_queries):
    user, _ = portal_context
    client.force_login(user)
    with django_assert_max_num_queries(30):
        response = client.get(reverse("portal:dashboard"))
    assert response.status_code == 200


@pytest.mark.django_db
def test_legacy_profile_title_contains_no_markup(client, django_user_model):
    user = django_user_model.objects.create_user(username="profile-user", email="profile@example.com", password="x")
    get_security_profile(user)
    client.force_login(user)
    response = client.get(reverse("accounts:profile"))
    content = response.content.decode()
    title = content.split("<title>", 1)[1].split("</title>", 1)[0]
    assert response.status_code == 200
    assert title.strip() == "Mi perfil | Vinova Pro"
    assert "<section" not in title
