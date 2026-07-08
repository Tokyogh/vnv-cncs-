import pytest

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer, CustomerNote, CustomerVehicleInterest


@pytest.fixture
def customer_permissions():
    perms = {}
    for code in ["dashboard.view", "customers.view", "customers.manage"]:
        perms[code] = PermissionCode.objects.create(module=code.split(".")[0], code=code, name=code)
    return perms


@pytest.fixture
def customer_manager(django_user_model, customer_permissions):
    user = django_user_model.objects.create_user(username="custmanager", email="custmanager@example.com", password="x")
    role = Role.objects.create(code="vendedor", name="Vendedor")
    role.permissions.add(customer_permissions["dashboard.view"], customer_permissions["customers.view"], customer_permissions["customers.manage"])
    UserRole.objects.create(user=user, role=role)
    return user


@pytest.fixture
def branch():
    company = Company.objects.create(legal_name="Empresa Demo S.A.", commercial_name="Empresa Demo", ruc="1790000000006")
    return Branch.objects.create(company=company, name="Sucursal Clientes", code="CLI-001", branch_type=Branch.BranchType.DEALERSHIP, city="Guayaquil")


@pytest.mark.django_db
def test_internal_customer_module_requires_login(client):
    response = client.get("/dashboard/customers/")
    assert response.status_code == 302
    assert "/accounts/login/" in response.headers["Location"]


@pytest.mark.django_db
def test_common_user_cannot_access_internal_customer_module(client, django_user_model):
    user = django_user_model.objects.create_user(username="clientenormal", email="clientenormal@example.com", password="x")
    client.force_login(user)
    response = client.get("/dashboard/customers/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_customer_manager_can_create_customer(client, customer_manager, branch):
    client.force_login(customer_manager)
    response = client.post(
        "/dashboard/customers/new/",
        {
            "customer_type": Customer.CustomerType.NATURAL,
            "identification_type": Customer.IdentificationType.CEDULA,
            "identification_number": "0911111111",
            "first_name": "Carlos",
            "last_name": "Mendoza",
            "email": "carlos@example.com",
            "phone": "0991111111",
            "whatsapp": "0991111111",
            "preferred_contact_method": Customer.ContactMethod.WHATSAPP,
            "city": "Guayaquil",
            "province": "Guayas",
            "source": "Web",
            "status": Customer.Status.PROSPECT,
            "assigned_branch": branch.pk,
            "assigned_advisor": customer_manager.pk,
            "internal_notes": "Cliente interesado en pickup.",
        },
    )

    customer = Customer.objects.get(identification_number="0911111111")
    assert response.status_code == 302
    assert response.headers["Location"] == f"/dashboard/customers/{customer.pk}/"
    assert customer.created_by == customer_manager


@pytest.mark.django_db
def test_customer_manager_can_add_note_and_interest(client, customer_manager):
    customer = Customer.objects.create(first_name="Ana", last_name="Paredes", identification_number="0922222222")
    client.force_login(customer_manager)

    note_response = client.post(
        f"/dashboard/customers/{customer.pk}/notes/new/",
        {"note_type": CustomerNote.NoteType.CALL, "title": "Llamada", "body": "Solicitó cotización.", "is_important": "on"},
    )
    interest_response = client.post(
        f"/dashboard/customers/{customer.pk}/interests/new/",
        {"brand": "GMC", "model_name": "Canyon", "status": CustomerVehicleInterest.InterestStatus.OPEN, "notes": "Busca versión 4x4."},
    )

    assert note_response.status_code == 302
    assert interest_response.status_code == 302
    assert customer.notes.filter(title="Llamada", is_important=True).exists()
    assert customer.vehicle_interests.filter(brand="GMC", model_name="Canyon").exists()


@pytest.mark.django_db
def test_sidebar_points_to_internal_customers(client, customer_manager):
    client.force_login(customer_manager)
    response = client.get("/dashboard/", follow=True)
    assert response.status_code == 200
    assert b"/dashboard/customers/" in response.content
    assert b"Clientes <span>Pr" not in response.content
