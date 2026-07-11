from datetime import timedelta
from io import BytesIO

import pytest
from django.utils import timezone
from openpyxl import load_workbook

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.models import VehicleInteraction
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer, CustomerVehicleInterest
from apps.leads.models import Lead, LeadActivity, TestDrive as LeadTestDrive
from apps.sales.models import SaleRecord
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


@pytest.fixture
def crm_context(django_user_model):
    company = Company.objects.create(legal_name="Vinova Ecuador S.A.", commercial_name="Vinova", ruc="0998887776001")
    branch = Branch.objects.create(company=company, name="Quito Norte", code="quito-norte-crm", city="Quito")
    brand = VehicleBrand.objects.create(name="Foton CRM")
    model = VehicleModel.objects.create(brand=brand, name="Tunland CRM")
    vehicle = Vehicle.objects.create(
        brand=brand,
        model=model,
        branch=branch,
        year=2026,
        price="39990.00",
        status=Vehicle.Status.AVAILABLE,
        public_slug="foton-tunland-crm-2026",
        published_at=timezone.now(),
    )
    user = django_user_model.objects.create_user(
        username="crmmanager", email="crmmanager@example.com", password="pass12345", branch=branch,
    )
    codes = [
        "dashboard.view", "leads.view", "leads.manage", "leads.assign", "leads.export",
        "analytics.view", "analytics.export", "sales.quote", "customers.view", "customers.manage", "vehicles.view",
    ]
    permissions = [PermissionCode.objects.create(module=code.split(".")[0], code=code, name=code) for code in codes]
    role = Role.objects.create(code="crm-manager-test", name="CRM Manager", level=5)
    role.permissions.set(permissions)
    UserRole.objects.create(user=user, role=role)
    return {"company": company, "branch": branch, "vehicle": vehicle, "user": user}


@pytest.mark.django_db
def test_public_vehicle_request_creates_lead_and_privacy_safe_interactions(client, crm_context):
    vehicle = crm_context["vehicle"]
    get_response = client.get(f"/leads/request/vehicle/{vehicle.pk}/")
    assert get_response.status_code == 200
    assert VehicleInteraction.objects.filter(event_type=VehicleInteraction.EventType.INFO_CLICK, vehicle=vehicle).count() == 1

    response = client.post(
        f"/leads/request/vehicle/{vehicle.pk}/",
        {
            "request_type": Lead.RequestType.QUOTE,
            "full_name": "Ana Torres",
            "email": "ANA@EXAMPLE.COM",
            "phone": "0990000000",
            "whatsapp": "0990000000",
            "preferred_contact_method": "whatsapp",
            "city": "Quito",
            "province": "Pichincha",
            "budget_min": "30000.00",
            "budget_max": "45000.00",
            "expected_purchase_date": "",
            "message": "Deseo una cotización con financiamiento.",
            "consent_data_processing": "on",
            "website": "",
        },
    )
    lead = Lead.objects.get(full_name="Ana Torres")
    assert response.status_code == 302
    assert str(lead.public_id) in response.headers["Location"]
    assert lead.code.startswith("LEAD-")
    assert lead.email == "ana@example.com"
    assert lead.vehicle == vehicle
    assert lead.branch == vehicle.branch
    assert lead.consent_data_processing is True
    assert lead.consent_at is not None
    assert lead.ip_hash and lead.session_hash
    assert "127.0.0.1" not in lead.ip_hash
    assert lead.score > 50
    assert VehicleInteraction.objects.filter(lead=lead, event_type=VehicleInteraction.EventType.QUOTE_REQUEST).exists()
    assert LeadActivity.objects.filter(lead=lead).exists()


@pytest.mark.django_db
def test_public_form_rejects_missing_contact(client):
    response = client.post(
        "/leads/request/",
        {
            "request_type": Lead.RequestType.INFORMATION,
            "full_name": "Persona sin contacto",
            "email": "",
            "phone": "",
            "whatsapp": "",
            "preferred_contact_method": "whatsapp",
            "city": "Cuenca",
            "province": "Azuay",
            "message": "Consulta",
            "consent_data_processing": "on",
            "website": "",
        },
    )
    assert response.status_code == 400
    assert Lead.objects.count() == 0


@pytest.mark.django_db
def test_crm_list_pipeline_and_detail_require_permission(client, crm_context, django_user_model):
    lead = Lead.objects.create(full_name="Lead Visible", phone="0991111111", branch=crm_context["branch"])
    no_perm = django_user_model.objects.create_user(username="noperm", email="noperm@example.com", password="x")
    client.force_login(no_perm)
    assert client.get("/dashboard/leads/").status_code == 403

    client.force_login(crm_context["user"])
    response = client.get("/dashboard/leads/")
    assert response.status_code == 200
    assert lead.code.encode() in response.content
    assert client.get("/dashboard/leads/pipeline/").status_code == 200
    detail = client.get(f"/dashboard/leads/{lead.pk}/")
    assert detail.status_code == 200
    assert b"Historial comercial" in detail.content


@pytest.mark.django_db
def test_status_assignment_activity_and_test_drive_flow(client, crm_context):
    user = crm_context["user"]
    lead = Lead.objects.create(full_name="Carlos Ruiz", phone="0987654321", branch=crm_context["branch"], vehicle=crm_context["vehicle"])
    client.force_login(user)

    response = client.post(
        f"/dashboard/leads/{lead.pk}/assign/",
        {"branch": crm_context["branch"].pk, "assigned_advisor": user.pk, "note": "Asignación inicial"},
    )
    assert response.status_code == 302
    lead.refresh_from_db()
    assert lead.assigned_advisor == user

    response = client.post(
        f"/dashboard/leads/{lead.pk}/status/",
        {"status": Lead.Status.CONTACTED, "note": "Cliente respondió", "lost_reason": "", "next_follow_up_at": ""},
    )
    lead.refresh_from_db()
    assert lead.status == Lead.Status.CONTACTED
    assert LeadActivity.objects.filter(lead=lead, activity_type=LeadActivity.ActivityType.STATUS).exists()

    start = timezone.localtime(timezone.now() + timedelta(days=1)).replace(second=0, microsecond=0)
    end = start + timedelta(hours=1)
    response = client.post(
        f"/dashboard/leads/{lead.pk}/test-drive/",
        {
            "vehicle": crm_context["vehicle"].pk,
            "branch": crm_context["branch"].pk,
            "advisor": user.pk,
            "starts_at": start.strftime("%Y-%m-%dT%H:%M"),
            "ends_at": end.strftime("%Y-%m-%dT%H:%M"),
            "status": LeadTestDrive.Status.SCHEDULED,
            "notes": "Ruta urbana",
        },
    )
    assert response.status_code == 302
    lead.refresh_from_db()
    assert lead.status == Lead.Status.TEST_DRIVE
    assert LeadTestDrive.objects.filter(lead=lead).count() == 1


@pytest.mark.django_db
def test_lost_status_requires_reason(client, crm_context):
    lead = Lead.objects.create(full_name="Lead Perdible", phone="0900000000", branch=crm_context["branch"])
    client.force_login(crm_context["user"])
    client.post(f"/dashboard/leads/{lead.pk}/status/", {"status": Lead.Status.LOST, "note": "", "lost_reason": "", "next_follow_up_at": ""})
    lead.refresh_from_db()
    assert lead.status == Lead.Status.NEW

    client.post(f"/dashboard/leads/{lead.pk}/status/", {"status": Lead.Status.LOST, "note": "", "lost_reason": "Compró en otra concesionaria", "next_follow_up_at": ""})
    lead.refresh_from_db()
    assert lead.status == Lead.Status.LOST
    assert lead.closed_at is not None
    assert lead.lost_reason == "Compró en otra concesionaria"


@pytest.mark.django_db
def test_convert_to_customer_and_create_quote(client, crm_context):
    lead = Lead.objects.create(
        full_name="María López", email="maria@example.com", phone="0977777777", city="Quito",
        province="Pichincha", branch=crm_context["branch"], vehicle=crm_context["vehicle"],
        assigned_advisor=crm_context["user"], request_type=Lead.RequestType.QUOTE,
    )
    client.force_login(crm_context["user"])
    response = client.post(f"/dashboard/leads/{lead.pk}/create-quote/")
    assert response.status_code == 302
    lead.refresh_from_db()
    assert lead.customer is not None
    assert lead.linked_sale is not None
    assert lead.status == Lead.Status.QUOTED
    assert lead.linked_sale.kind == SaleRecord.Kind.QUOTE
    assert lead.linked_sale.customer == lead.customer
    assert CustomerVehicleInterest.objects.filter(customer=lead.customer, vehicle=lead.vehicle).exists()


@pytest.mark.django_db
def test_analytics_dashboard_export_profiles_and_api(client, crm_context):
    user = crm_context["user"]
    customer = Customer.objects.create(first_name="Elena", last_name="Paz", email="elena@example.com", phone="0966666666", assigned_branch=crm_context["branch"], assigned_advisor=user)
    lead = Lead.objects.create(
        full_name="Elena Paz", email=customer.email, phone=customer.phone, city="Quito", province="Pichincha",
        branch=crm_context["branch"], vehicle=crm_context["vehicle"], assigned_advisor=user, customer=customer,
        status=Lead.Status.WON, source=Lead.Source.WEB_CATALOG,
    )
    client.force_login(user)

    dashboard = client.get("/dashboard/analytics/")
    assert dashboard.status_code == 200
    assert b"Embudo comercial" in dashboard.content
    export = client.get("/dashboard/analytics/export/")
    assert export.status_code == 200
    workbook = load_workbook(BytesIO(export.content))
    assert "leads_dataset" in workbook.sheetnames
    assert "vehicles" in workbook.sheetnames

    assert client.get(f"/dashboard/customers/{customer.pk}/profile/").status_code == 200
    assert client.get(f"/dashboard/users/{user.pk}/profile/").status_code == 200

    summary = client.get("/api/commercial-analytics/summary/")
    assert summary.status_code == 200
    assert summary.json()["metrics"]["total"] >= 1
    leads_api = client.get("/api/leads/")
    assert leads_api.status_code == 200
    assert any(row["code"] == lead.code for row in leads_api.json()["results"])
