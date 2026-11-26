"""ES: Verifica definiciones financieras y ausencia de doble conteo en R7.

EN: Verifies R7 financial definitions and absence of double counting.
"""

from decimal import Decimal

import pytest
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.permissions import AnalyticsVisibility, analytics_visibility_for, restrict_analytics_payload
from apps.analytics.selectors import commercial_dashboard_data
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.invoices.models import InvoiceRecord
from apps.leads.models import Lead
from apps.sales.models import SalePayment, SaleRecord
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


def _permission(code):
    permission, _ = PermissionCode.objects.get_or_create(
        code=code,
        defaults={"module": "analytics", "name": code},
    )
    return permission


@pytest.mark.django_db
def test_executive_summary_separates_sales_payments_and_documents(client, django_user_model):
    company = Company.objects.create(
        legal_name="Executive R7 S.A.", commercial_name="Executive R7", ruc="1799999999035"
    )
    branch = Branch.objects.create(company=company, name="Executive Quito", code="exec-r7", city="Quito")
    user = django_user_model.objects.create_user(
        username="executive-r7", email="executive-r7@example.com", password="x"
    )
    role = Role.objects.create(code="executive_role_r7", name="Dirección R7")
    role.permissions.add(
        *[
            _permission(code)
            for code in (
                "analytics.view",
                "analytics.view_executive",
                "analytics.view_sales",
                "analytics.view_revenue",
                "analytics.view_inventory",
                "analytics.view_crm",
            )
        ]
    )
    UserRole.objects.create(user=user, role=role, branch=branch)
    customer = Customer.objects.create(
        first_name="Cliente",
        last_name="Ejecutivo",
        email="executive-customer@example.com",
        assigned_branch=branch,
    )
    brand = VehicleBrand.objects.create(name="Marca Executive R7")
    model = VehicleModel.objects.create(brand=brand, name="Modelo Executive R7")
    Vehicle.objects.create(
        brand=brand,
        model=model,
        branch=branch,
        year=2026,
        public_slug="executive-r7",
        price=Decimal("100.00"),
        status=Vehicle.Status.AVAILABLE,
    )
    sale = SaleRecord.objects.create(
        number="EXEC-R7-001",
        kind=SaleRecord.Kind.SALE,
        status=SaleRecord.Status.SOLD,
        customer=customer,
        branch=branch,
        total=Decimal("100.00"),
        amount_paid=Decimal("30.00"),
        balance_due=Decimal("70.00"),
    )
    SaleRecord.objects.create(
        number="EXEC-R7-CANCELLED",
        kind=SaleRecord.Kind.SALE,
        status=SaleRecord.Status.CANCELLED,
        customer=customer,
        branch=branch,
        total=Decimal("999.00"),
    )
    SalePayment.objects.create(
        sale=sale,
        method=SalePayment.Method.CASH,
        status=SalePayment.Status.CONFIRMED,
        amount=Decimal("30.00"),
    )
    SalePayment.objects.create(
        sale=sale,
        method=SalePayment.Method.CASH,
        status=SalePayment.Status.VOID,
        amount=Decimal("500.00"),
    )
    InvoiceRecord.objects.create(
        number="INV-EXEC-R7",
        status=InvoiceRecord.Status.ISSUED,
        sale=sale,
        company=company,
        branch=branch,
        customer=customer,
        customer_name=customer.display_name,
        total=Decimal("100.00"),
        amount_paid=Decimal("30.00"),
        balance_due=Decimal("70.00"),
    )
    Lead.objects.create(
        full_name="Prospecto abierto",
        email="open-prospect-r7@example.com",
        branch=branch,
        status=Lead.Status.NEW,
    )
    today = timezone.localdate()

    raw = commercial_dashboard_data(user, {"start_date": today.replace(day=1), "end_date": today})
    data = restrict_analytics_payload(raw, analytics_visibility_for(user))
    cards = {card["key"]: card for card in data["executive_summary"]["cards"]}

    assert cards["sold_sales"]["value"] == 1
    assert cards["sales_value"]["value"] == Decimal("100.00")
    assert cards["ticket_average"]["value"] == Decimal("100.00")
    assert cards["payments_received"]["value"] == Decimal("30.00")
    assert cards["outstanding_balance"]["value"] == Decimal("70.00")
    assert cards["available_vehicles"]["value"] == 1
    assert cards["open_prospects"]["value"] == 1
    assert "requires" not in cards["sales_value"]
    client.force_login(user)
    page = client.get("/dashboard/analytics/")
    assert page.status_code == 200
    assert b"Resumen ejecutivo" in page.content
    assert b"Valor de ventas registradas" in page.content

    tomorrow = today + timezone.timedelta(days=1)
    empty_period = commercial_dashboard_data(user, {"start_date": tomorrow, "end_date": tomorrow})
    empty_cards = {card["key"]: card for card in empty_period["executive_summary"]["cards"]}
    assert empty_cards["sold_sales"]["value"] == 0
    assert empty_cards["ticket_average"]["value"] == Decimal("0.00")


def test_executive_summary_hides_monetary_cards_without_revenue_grant():
    payload = {
        "metrics": {},
        "executive_summary": {
            "cards": [
                {"key": "sold", "requires": ("sales",), "value": 2},
                {"key": "money", "requires": ("revenue",), "value": Decimal("50.00")},
            ],
            "sales_change": Decimal("10.0"),
            "comparison_basis": "Periodo anterior",
        },
    }

    result = restrict_analytics_payload(payload, AnalyticsVisibility(executive=True, sales=True))

    assert [card["key"] for card in result["executive_summary"]["cards"]] == ["sold"]
    assert "sales_change" not in result["executive_summary"]
    assert "comparison_basis" not in result["executive_summary"]
