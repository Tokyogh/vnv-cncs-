"""ES: Verifica agregados de ventas y conversión trazable de reservas en R7.

EN: Verifies R7 sales aggregates and traceable reservation conversion.
"""

from datetime import datetime, time, timedelta
from decimal import Decimal
from io import BytesIO

import pytest
from django.utils import timezone
from openpyxl import load_workbook

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.permissions import AnalyticsVisibility, analytics_visibility_for, restrict_analytics_payload
from apps.analytics.selectors import commercial_dashboard_data
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.sales.models import SaleRecord, SaleStatusHistory
from apps.vehicles.models import Vehicle, VehicleBrand, VehicleModel


def _permission(code):
    permission, _ = PermissionCode.objects.get_or_create(
        code=code,
        defaults={"module": "analytics", "name": code},
    )
    return permission


@pytest.fixture
def sales_analytics_context(django_user_model):
    company = Company.objects.create(
        legal_name="Sales Analytics R7 S.A.",
        commercial_name="Sales Analytics R7",
        ruc="1799999999050",
    )
    branch = Branch.objects.create(company=company, name="Ventas Quito", code="sales-r7", city="Quito")
    remote = Branch.objects.create(company=company, name="Ventas Cuenca", code="sales-r7-remote", city="Cuenca")
    user = django_user_model.objects.create_user(
        username="sales-analytics-r7",
        email="sales-analytics-r7@example.com",
        password="x",
        first_name="Ana",
        last_name="Ventas",
    )
    role = Role.objects.create(code="sales_analytics_r7", name="Ventas Analytics R7")
    role.permissions.add(
        *[
            _permission(code)
            for code in (
                "analytics.view",
                "analytics.view_sales",
                "analytics.view_revenue",
                "analytics.view_crm",
                "analytics.export",
            )
        ]
    )
    UserRole.objects.create(user=user, role=role, branch=branch)
    local_customer = Customer.objects.create(
        first_name="Cliente",
        last_name="Local",
        email="sales-local-r7@example.com",
        assigned_branch=branch,
    )
    remote_customer = Customer.objects.create(
        first_name="Cliente",
        last_name="Remoto",
        email="sales-remote-r7@example.com",
        assigned_branch=remote,
    )
    brand = VehicleBrand.objects.create(name="Marca Sales R7")
    suv = VehicleModel.objects.create(brand=brand, name="SUV R7", segment="SUV")
    sedan = VehicleModel.objects.create(brand=brand, name="Sedán R7", segment="Sedán")

    def vehicle(code, model, vehicle_branch, status=Vehicle.Status.SOLD):
        return Vehicle.objects.create(
            brand=brand,
            model=model,
            branch=vehicle_branch,
            year=2026,
            vin=f"VIN-SALES-R7-{code}",
            public_slug=f"sales-r7-{code.lower()}",
            status=status,
            price=Decimal("100.00"),
        )

    sold_from_reservation = SaleRecord.objects.create(
        number="SALES-R7-SOLD-1",
        kind=SaleRecord.Kind.SALE,
        status=SaleRecord.Status.SOLD,
        customer=local_customer,
        branch=branch,
        advisor=user,
        vehicle=vehicle("001", suv, branch),
        total=Decimal("100.00"),
    )
    SaleRecord.objects.create(
        number="SALES-R7-SOLD-2",
        kind=SaleRecord.Kind.SALE,
        status=SaleRecord.Status.SOLD,
        customer=local_customer,
        branch=branch,
        advisor=user,
        vehicle=vehicle("002", suv, branch),
        total=Decimal("200.00"),
    )
    active_reservation = SaleRecord.objects.create(
        number="SALES-R7-RESERVED",
        kind=SaleRecord.Kind.RESERVATION,
        status=SaleRecord.Status.RESERVED,
        customer=local_customer,
        branch=branch,
        advisor=user,
        vehicle=vehicle("003", sedan, branch, Vehicle.Status.RESERVED),
        reserved_until=timezone.now() + timedelta(days=2),
        total=Decimal("80.00"),
    )
    SaleRecord.objects.create(
        number="SALES-R7-CANCELLED",
        kind=SaleRecord.Kind.QUOTE,
        status=SaleRecord.Status.CANCELLED,
        customer=local_customer,
        branch=branch,
        advisor=user,
        total=Decimal("999.00"),
    )
    SaleRecord.objects.create(
        number="SALES-R7-REMOTE",
        kind=SaleRecord.Kind.SALE,
        status=SaleRecord.Status.SOLD,
        customer=remote_customer,
        branch=remote,
        vehicle=vehicle("004", sedan, remote),
        total=Decimal("9000.00"),
    )

    reserved_history = SaleStatusHistory.objects.create(
        sale=sold_from_reservation,
        previous_status=SaleRecord.Status.QUOTED,
        new_status=SaleRecord.Status.RESERVED,
    )
    sold_history = SaleStatusHistory.objects.create(
        sale=sold_from_reservation,
        previous_status=SaleRecord.Status.RESERVED,
        new_status=SaleRecord.Status.SOLD,
    )
    active_history = SaleStatusHistory.objects.create(
        sale=active_reservation,
        previous_status=SaleRecord.Status.QUOTED,
        new_status=SaleRecord.Status.RESERVED,
    )
    period_start = timezone.localdate().replace(day=1)
    start_of_month = timezone.make_aware(
        datetime.combine(period_start, time.min), timezone.get_current_timezone()
    )
    SaleStatusHistory.objects.filter(pk=reserved_history.pk).update(
        created_at=start_of_month + timedelta(minutes=1)
    )
    SaleStatusHistory.objects.filter(pk=sold_history.pk).update(
        created_at=start_of_month + timedelta(minutes=2)
    )
    SaleStatusHistory.objects.filter(pk=active_history.pk).update(
        created_at=start_of_month + timedelta(minutes=3)
    )
    return user


@pytest.mark.django_db
def test_sales_aggregates_respect_states_history_and_branch_scope(client, sales_analytics_context):
    user = sales_analytics_context
    today = timezone.localdate()
    raw = commercial_dashboard_data(user, {"start_date": today.replace(day=1), "end_date": today})
    data = restrict_analytics_payload(raw, analytics_visibility_for(user))
    statuses = {row["code"]: row["count"] for row in data["operations_by_status"]}
    kinds = {row["code"]: row["count"] for row in data["operations_by_kind"]}

    assert data["metrics"]["sales_count"] == 2
    assert data["metrics"]["sales_total"] == Decimal("300.00")
    assert statuses[SaleRecord.Status.SOLD] == 2
    assert statuses[SaleRecord.Status.RESERVED] == 1
    assert statuses[SaleRecord.Status.CANCELLED] == 1
    assert kinds[SaleRecord.Kind.SALE] == 2
    assert kinds[SaleRecord.Kind.RESERVATION] == 1
    assert data["top_sold_vehicles"][0]["units"] == 2
    assert data["top_sold_vehicles"][0]["total"] == Decimal("300.00")
    assert data["sales_by_segment"][0]["segment"] == "SUV"
    assert data["sales_by_advisor"][0]["display"] == "Ana Ventas"
    assert data["reservation_conversion"] == {
        "reservations": 2,
        "converted": 1,
        "rate": 50.0,
        "basis": "Operaciones que entraron en reservado durante el periodo y registraron transición a vendido hasta su fecha final.",
    }

    client.force_login(user)
    page = client.get("/dashboard/analytics/")
    assert page.status_code == 200
    assert b"Operaciones por estado" in page.content
    assert b"Veh\xc3\xadculos m\xc3\xa1s comercializados" in page.content
    export = client.get("/dashboard/analytics/export/")
    assert export.status_code == 200
    workbook = load_workbook(BytesIO(export.content), read_only=True)
    assert {
        "operations_by_status",
        "operations_by_kind",
        "sold_vehicle_models",
        "sales_by_segment",
        "reservation_conversion",
        "sales_by_advisor",
    }.issubset(workbook.sheetnames)


@pytest.mark.django_db
def test_sales_dimensions_filter_backend_and_hidden_revenue(sales_analytics_context):
    user = sales_analytics_context
    today = timezone.localdate()
    raw = commercial_dashboard_data(
        user,
        {
            "start_date": today.replace(day=1),
            "end_date": today,
            "sale_status": SaleRecord.Status.SOLD,
            "operation_kind": SaleRecord.Kind.SALE,
            "vehicle_segment": "SUV",
        },
    )
    restricted = restrict_analytics_payload(
        raw,
        AnalyticsVisibility(sales=True, global_branches=True),
    )

    assert restricted["metrics"]["sales_count"] == 2
    assert "sales_total" not in restricted["metrics"]
    assert "sales_by_advisor" not in restricted
    assert all("total" not in row for row in restricted["top_sold_vehicles"])
    assert all("total" not in row for row in restricted["sales_by_segment"])
