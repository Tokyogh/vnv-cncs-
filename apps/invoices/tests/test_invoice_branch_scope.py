from __future__ import annotations

from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.invoices.models import InvoiceRecord
from apps.invoices.services import apply_payment, create_invoice_from_sale, issue_invoice, void_invoice
from apps.sales.models import SaleLine, SaleRecord
from apps.sales.services import recalculate_sale_totals
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel

pytestmark = pytest.mark.django_db

SALE_COUNT = [0]


@pytest.fixture
def invoice_permissions():
    perms = {}
    for code in [
        "dashboard.view",
        "invoices.view",
        "invoices.issue",
        "invoices.manage",
        "invoices.void",
        "sales.sell",
    ]:
        perms[code] = PermissionCode.objects.create(module=code.split(".")[0], code=code, name=code)
    return perms


def make_branch(company, name, code):
    return Branch.objects.create(
        company=company, name=name, code=code, branch_type=Branch.BranchType.DEALERSHIP, city="Quito"
    )


def make_user(django_user_model, username, password="x12345"):
    return django_user_model.objects.create_user(username=username, email=f"{username}@example.com", password=password)


@pytest.fixture
def cross_branch_scope(django_user_model, invoice_permissions):
    company = Company.objects.create(
        legal_name="Facturación Scope S.A.", commercial_name="Factsco", ruc="1799999999001"
    )
    branch_a = make_branch(company, "Norte Facturación", "INV-A")
    branch_b = make_branch(company, "Sur Facturación", "INV-B")
    billing_role = Role.objects.create(code="facturacion-scope", name="Facturación scope")
    billing_role.permissions.add(*invoice_permissions.values())
    user_a = make_user(django_user_model, "billing-a")
    user_b = make_user(django_user_model, "billing-b")
    global_user = make_user(django_user_model, "billing-global")
    UserRole.objects.create(user=user_a, role=billing_role, branch=branch_a)
    UserRole.objects.create(user=user_b, role=billing_role, branch=branch_b)
    UserRole.objects.create(user=global_user, role=billing_role)
    return branch_a, branch_b, user_a, global_user


def make_sold_sale(branch, customer, user):
    SALE_COUNT[0] += 1
    seq = SALE_COUNT[0]
    brand = VehicleBrand.objects.create(name=f"Brand {branch.code}-{seq}")
    model = VehicleModel.objects.create(brand=brand, name=f"Model {branch.code}-{seq}")
    vehicle = Vehicle.objects.create(
        brand=brand,
        model=model,
        branch=branch,
        year=2024,
        version="SRV",
        vin=f"VININV{branch.code}{seq}",
        public_slug=f"inv-{branch.code.lower()}-{seq}",
        status=Vehicle.Status.SOLD,
        price="40000.00",
    )
    sale = SaleRecord.objects.create(
        number=f"VEN-INV-{branch.code}-{seq:04d}",
        kind=SaleRecord.Kind.SALE,
        status=SaleRecord.Status.SOLD,
        customer=customer,
        branch=branch,
        advisor=user,
        vehicle=vehicle,
        vehicle_price=Decimal("40000.00"),
        vehicle_discount=Decimal("0.00"),
        tax_rate=Decimal("15.00"),
    )
    line = SaleLine.objects.create(
        sale=sale,
        description=f"Kit {branch.code}",
        quantity=Decimal("1.00"),
        unit_price=Decimal("200.00"),
        discount_amount=Decimal("0.00"),
    )
    line.calculate_totals()
    line.save()
    recalculate_sale_totals(sale)
    return sale


def make_invoice(actor, sale, invoice_type=InvoiceRecord.InvoiceType.INVOICE):
    return create_invoice_from_sale(
        actor=actor,
        sale=sale,
        invoice_type=invoice_type,
        issue_date=timezone.localdate(),
    )


@pytest.fixture
def invoices_in_both_branches(cross_branch_scope, django_user_model):
    branch_a, branch_b, user_a, global_user = cross_branch_scope
    customer_a = Customer.objects.create(
        first_name="Ana", last_name="Scope", identification_number="0900000001", assigned_branch=branch_a
    )
    customer_b = Customer.objects.create(
        first_name="Beto", last_name="Scope", identification_number="0900000002", assigned_branch=branch_b
    )
    sale_a = make_sold_sale(branch_a, customer_a, user_a)
    sale_b = make_sold_sale(branch_b, customer_b, user_a)
    invoice_a = make_invoice(user_a, sale_a)
    invoice_b = make_invoice(global_user, sale_b)
    return branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b


def test_invoice_list_is_branch_scoped(client, invoices_in_both_branches):
    branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b = invoices_in_both_branches
    client.force_login(user_a)

    response = client.get("/dashboard/invoices/")
    assert response.status_code == 200
    content = response.content.decode()
    assert f"/dashboard/invoices/{invoice_a.pk}/" in content
    assert f"/dashboard/invoices/{invoice_b.pk}/" not in content


def test_invoice_detail_and_print_direct_other_branch(client, invoices_in_both_branches):
    branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b = invoices_in_both_branches
    client.force_login(user_a)

    assert client.get(f"/dashboard/invoices/{invoice_b.pk}/").status_code == 404
    assert client.get(f"/dashboard/invoices/{invoice_b.pk}/print/").status_code == 404


def test_invoice_mutations_direct_other_branch(client, invoices_in_both_branches):
    branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b = invoices_in_both_branches
    client.force_login(user_a)

    assert client.post(f"/dashboard/invoices/{invoice_b.pk}/action/issue/", {"note": "x"}).status_code == 404
    assert client.post(f"/dashboard/invoices/{invoice_b.pk}/action/void/", {"reason": "x"}).status_code == 404
    assert client.post(f"/dashboard/invoices/{invoice_b.pk}/payments/apply/", {"amount": "10.00"}).status_code == 404


def test_invoice_services_reject_other_branch_actor(cross_branch_scope, invoices_in_both_branches):
    branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b = invoices_in_both_branches

    with pytest.raises(ValidationError):
        create_invoice_from_sale(
            actor=user_a,
            sale=sale_b,
            invoice_type=InvoiceRecord.InvoiceType.INVOICE,
            issue_date=timezone.localdate(),
        )
    with pytest.raises(ValidationError):
        issue_invoice(actor=user_a, invoice=invoice_b)
    with pytest.raises(ValidationError):
        apply_payment(actor=user_a, invoice=invoice_b, amount=Decimal("10.00"))
    with pytest.raises(ValidationError):
        void_invoice(actor=user_a, invoice=invoice_b, reason="fuera de scope")


def test_global_user_keeps_full_scope(cross_branch_scope, invoices_in_both_branches):
    branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b = invoices_in_both_branches
    _, _, _, global_user = cross_branch_scope

    issue_invoice(actor=global_user, invoice=invoice_b)
    invoice_b.refresh_from_db()
    assert invoice_b.status == InvoiceRecord.Status.ISSUED
    assert create_invoice_from_sale(
        actor=global_user,
        sale=sale_a,
        invoice_type=InvoiceRecord.InvoiceType.INVOICE,
        issue_date=timezone.localdate(),
    ).branch_id == branch_a.pk


def test_ready_sales_and_api_scoped(client, invoices_in_both_branches, django_user_model):
    branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b = invoices_in_both_branches
    customer_a = Customer.objects.create(
        first_name="Ready", last_name="A", identification_number="0900000010", assigned_branch=branch_a
    )
    customer_b = Customer.objects.create(
        first_name="Ready", last_name="B", identification_number="0900000011", assigned_branch=branch_b
    )
    ready_a = make_sold_sale(branch_a, customer_a, user_a)
    ready_b = make_sold_sale(branch_b, customer_b, user_a)
    client.force_login(user_a)

    page = client.get("/dashboard/invoices/new/")
    assert page.status_code == 200
    assert ready_a.number.encode() in page.content
    assert ready_b.number.encode() not in page.content

    api_invoices = client.get("/api/invoices/")
    assert api_invoices.status_code == 200
    api_ids = {item["id"] for item in api_invoices.json()["results"]}
    assert invoice_a.pk in api_ids
    assert invoice_b.pk not in api_ids

    api_ready = client.get("/api/invoices/ready-sales/")
    assert {item["id"] for item in api_ready.json()} == {ready_a.pk}

    assert client.get(f"/api/invoices/{invoice_b.pk}/").status_code == 404


def test_invoice_metrics_scoped(client, invoices_in_both_branches):
    branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b = invoices_in_both_branches
    client.force_login(user_a)

    response = client.get("/api/invoices/metrics/")
    assert response.status_code == 200
    assert response.json()["draft"] == 1
    assert response.json()["month_total"] == invoice_a.total


def test_invoice_lines_sequence_history_api_scoped(client, invoices_in_both_branches):
    branch_a, branch_b, user_a, invoice_a, invoice_b, sale_a, sale_b = invoices_in_both_branches
    client.force_login(user_a)

    other_lines = client.get("/api/invoice-lines/", {"invoice": invoice_b.pk})
    assert other_lines.json()["results"] == []

    other_history = client.get("/api/invoice-status-history/", {"invoice": invoice_b.pk})
    assert other_history.json()["results"] == []

    other_apps = client.get("/api/invoice-payments/", {"invoice": invoice_b.pk})
    assert other_apps.json()["results"] == []

    sequences = client.get("/api/invoice-sequences/")
    seq_branch_ids = {item["branch"] for item in sequences.json()["results"]}
    assert branch_b.pk not in seq_branch_ids