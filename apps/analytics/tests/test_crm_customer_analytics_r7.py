"""ES: Verifica definiciones auditables de CRM y clientes para R7.

EN: Verifies auditable R7 CRM and customer definitions.
"""

from datetime import timedelta
from io import BytesIO

import pytest
from django.utils import timezone
from openpyxl import load_workbook

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.selectors import _build_source_chart_rows, commercial_dashboard_data
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.leads.models import Lead, LeadActivity
from apps.sales.models import SaleRecord, SaleStatusHistory


def _commercial_operation(*, number, customer, branch, status):
    return SaleRecord.objects.create(
        number=number,
        kind=SaleRecord.Kind.QUOTE,
        status=status,
        customer=customer,
        branch=branch,
        reserved_until=(
            timezone.now() + timedelta(days=2)
            if status == SaleRecord.Status.RESERVED
            else None
        ),
    )


def _status_event(sale, status):
    return SaleStatusHistory.objects.create(sale=sale, new_status=status)


def test_source_donut_groups_overflow_without_losing_totals():
    sources = [
        {
            "source": f"source-{index}",
            "label": f"Origen {index}",
            "leads": 10 - index,
            "won": index % 3,
            "conversion": 0,
        }
        for index in range(9)
    ]

    chart = _build_source_chart_rows(sources)

    assert len(chart) == 8
    assert chart[-1]["label"] == "Otros"
    assert chart[-1]["leads"] == sources[-2]["leads"] + sources[-1]["leads"]
    assert sum(row["leads"] for row in chart) == sum(row["leads"] for row in sources)
    assert round(sum(row["share_percent"] for row in chart), 1) == 100.0


@pytest.fixture
def crm_analytics_context(django_user_model):
    company = Company.objects.create(
        legal_name="CRM R7 S.A.",
        commercial_name="CRM R7",
        ruc="0999999997001",
    )
    local_branch = Branch.objects.create(company=company, name="CRM local", code="crm-local", city="Quito")
    remote_branch = Branch.objects.create(company=company, name="CRM remota", code="crm-remote", city="Cuenca")
    view, _ = PermissionCode.objects.get_or_create(
        module="analytics",
        code="analytics.view",
        defaults={"name": "Ver analítica"},
    )
    crm = PermissionCode.objects.get(code="analytics.view_crm")
    export, _ = PermissionCode.objects.get_or_create(
        module="analytics",
        code="analytics.export",
        defaults={"name": "Exportar analítica"},
    )
    role = Role.objects.create(code="crm_r7_branch", name="CRM R7 sucursal")
    role.permissions.add(view, crm, export)
    user = django_user_model.objects.create_user(
        username="crm-r7",
        email="crm-r7@example.com",
        password="test-only-password",
    )
    UserRole.objects.create(user=user, role=role, branch=local_branch)

    local_customer = Customer.objects.create(
        first_name="Cliente",
        last_name="Local",
        email="customer-local-r7@example.com",
        assigned_branch=local_branch,
        assigned_advisor=user,
        status=Customer.Status.ACTIVE,
    )
    Customer.objects.create(
        first_name="Prospecto",
        last_name="Local",
        email="prospect-local-r7@example.com",
        assigned_branch=local_branch,
        assigned_advisor=user,
        status=Customer.Status.PROSPECT,
    )
    Customer.objects.create(
        first_name="Cliente",
        last_name="Remoto",
        email="customer-remote-r7@example.com",
        assigned_branch=remote_branch,
        status=Customer.Status.VIP,
    )

    leads = [
        Lead.objects.create(
            full_name="Contacto nuevo",
            email="new-r7@example.com",
            branch=local_branch,
            assigned_advisor=user,
            source=Lead.Source.WEBSITE,
            status=Lead.Status.NEW,
        ),
        Lead.objects.create(
            full_name="Contacto activo",
            email="active-r7@example.com",
            customer=local_customer,
            branch=local_branch,
            assigned_advisor=user,
            source=Lead.Source.PHONE,
            status=Lead.Status.CONTACTED,
        ),
    ]
    quoted_sale = _commercial_operation(
        number="CRM-R7-QUOTE",
        customer=local_customer,
        branch=local_branch,
        status=SaleRecord.Status.QUOTED,
    )
    reserved_sale = _commercial_operation(
        number="CRM-R7-RESERVED",
        customer=local_customer,
        branch=local_branch,
        status=SaleRecord.Status.RESERVED,
    )
    sold_sale = _commercial_operation(
        number="CRM-R7-SOLD",
        customer=local_customer,
        branch=local_branch,
        status=SaleRecord.Status.SOLD,
    )
    direct_sold_sale = _commercial_operation(
        number="CRM-R7-DIRECT-SOLD",
        customer=local_customer,
        branch=local_branch,
        status=SaleRecord.Status.SOLD,
    )
    for sale in (quoted_sale, reserved_sale, sold_sale):
        _status_event(sale, SaleRecord.Status.QUOTED)
    for sale in (reserved_sale, sold_sale):
        _status_event(sale, SaleRecord.Status.RESERVED)
    _status_event(sold_sale, SaleRecord.Status.SOLD)
    _status_event(direct_sold_sale, SaleRecord.Status.SOLD)

    leads.extend(
        [
            Lead.objects.create(
                full_name="Contacto cotizado",
                email="quoted-r7@example.com",
                customer=local_customer,
                branch=local_branch,
                assigned_advisor=user,
                linked_sale=quoted_sale,
                source=Lead.Source.SHOWROOM,
                status=Lead.Status.QUOTED,
            ),
            Lead.objects.create(
                full_name="Contacto reservado",
                email="reserved-r7@example.com",
                customer=local_customer,
                branch=local_branch,
                assigned_advisor=user,
                linked_sale=reserved_sale,
                source=Lead.Source.SHOWROOM,
                status=Lead.Status.NEGOTIATION,
            ),
            Lead.objects.create(
                full_name="Contacto vendido",
                email="sold-r7@example.com",
                customer=local_customer,
                branch=local_branch,
                assigned_advisor=user,
                linked_sale=sold_sale,
                source=Lead.Source.SHOWROOM,
                status=Lead.Status.WON,
            ),
            Lead.objects.create(
                full_name="Ganado sin venta",
                email="won-no-sale-r7@example.com",
                branch=local_branch,
                assigned_advisor=user,
                source=Lead.Source.SHOWROOM,
                status=Lead.Status.WON,
            ),
            Lead.objects.create(
                full_name="Venta no conciliada",
                email="sold-not-won-r7@example.com",
                customer=local_customer,
                branch=local_branch,
                assigned_advisor=user,
                linked_sale=direct_sold_sale,
                source=Lead.Source.SHOWROOM,
                status=Lead.Status.NEGOTIATION,
            ),
        ]
    )
    Lead.objects.create(
        full_name="Contacto remoto",
        email="remote-r7@example.com",
        branch=remote_branch,
        status=Lead.Status.WON,
    )

    old_lead = Lead.objects.create(
        full_name="Contacto histórico",
        email="historic-r7@example.com",
        branch=local_branch,
        assigned_advisor=user,
        status=Lead.Status.CONTACTED,
    )
    old_created_at = timezone.now() - timedelta(days=30)
    Lead.objects.filter(pk=old_lead.pk).update(created_at=old_created_at)
    current_activity = LeadActivity.objects.create(
        lead=old_lead,
        activity_type=LeadActivity.ActivityType.CALL,
        title="Llamada del periodo",
        created_by=user,
    )
    old_activity = LeadActivity.objects.create(
        lead=leads[0],
        activity_type=LeadActivity.ActivityType.EMAIL,
        title="Correo anterior",
        created_by=user,
    )
    LeadActivity.objects.filter(pk=old_activity.pk).update(created_at=old_created_at)
    return {
        "user": user,
        "local_branch": local_branch,
        "current_activity": current_activity,
    }


@pytest.mark.django_db
def test_crm_cohort_uses_traceable_milestones_and_branch_scope(crm_analytics_context):
    today = timezone.localdate()
    data = commercial_dashboard_data(
        crm_analytics_context["user"],
        {"start_date": today - timedelta(days=2), "end_date": today},
    )

    assert data["crm_stage_summary"] == {
        "contacts": 7,
        "active_prospects": 5,
        "quotations": 3,
        "reservations": 2,
        "derived_sales": 2,
        "new_customers": 2,
        "linked_customers": 1,
    }
    assert data["crm_traceability"] == {
        "won_without_sold_sale": 1,
        "sold_sale_without_won": 1,
        "basis": "Diferencias entre el estado actual del lead y el estado vendido de su operación enlazada.",
    }
    assert {row["code"]: row["count"] for row in data["customer_statuses"]} == {
        Customer.Status.PROSPECT: 1,
        Customer.Status.ACTIVE: 1,
        Customer.Status.VIP: 0,
        Customer.Status.INACTIVE: 0,
        Customer.Status.ARCHIVED: 0,
    }
    assert round(sum(row["share_percent"] for row in data["source_chart"]), 1) == 100.0
    assert data["source_chart"][0]["donut_offset"] == 0.0


@pytest.mark.django_db
def test_crm_activity_uses_activity_date_and_aggregates_without_personal_data(crm_analytics_context):
    today = timezone.localdate()
    data = commercial_dashboard_data(
        crm_analytics_context["user"],
        {"start_date": today - timedelta(days=2), "end_date": today},
    )

    activity_counts = {row["code"]: row["count"] for row in data["activity_by_type"]}
    assert activity_counts[LeadActivity.ActivityType.CALL] == 1
    assert activity_counts[LeadActivity.ActivityType.EMAIL] == 0
    assert data["metrics"]["activities"] == 1
    assert all(set(row) == {"code", "label", "count"} for row in data["activity_by_type"])
    assert all(set(row) == {"code", "label", "count"} for row in data["customer_statuses"])


@pytest.mark.django_db
def test_crm_source_filter_applies_to_contact_cohort_but_not_invents_customer_origin(crm_analytics_context):
    today = timezone.localdate()
    data = commercial_dashboard_data(
        crm_analytics_context["user"],
        {
            "start_date": today - timedelta(days=2),
            "end_date": today,
            "source": Lead.Source.WEBSITE,
        },
    )

    assert data["crm_stage_summary"]["contacts"] == 1
    assert data["crm_stage_summary"]["active_prospects"] == 1
    assert data["crm_stage_summary"]["new_customers"] == 2


@pytest.mark.django_db
def test_crm_dashboard_and_export_expose_auditable_aggregates(client, crm_analytics_context):
    client.force_login(crm_analytics_context["user"])

    dashboard = client.get("/dashboard/analytics/")
    assert dashboard.status_code == 200
    assert "Contactos captados" in dashboard.content.decode()
    assert "Actividad CRM agregada" in dashboard.content.decode()
    assert 'data-bi-chart="lead-sources"' in dashboard.content.decode()
    assert 'data-bi-chart="sales-funnel"' in dashboard.content.decode()
    export = client.get("/dashboard/analytics/export/")
    assert export.status_code == 200
    workbook = load_workbook(BytesIO(export.content), read_only=True)
    assert {"crm_stages", "customer_statuses", "crm_activity"}.issubset(workbook.sheetnames)
    assert [cell.value for cell in next(workbook["crm_stages"].iter_rows())] == [
        "key",
        "label",
        "value",
        "rate",
        "basis",
    ]
