"""ES: Verifica visibilidad analítica granular en backend y API.

EN: Verifies granular analytics visibility in the backend and API.
"""

from decimal import Decimal

import pytest

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.permissions import AnalyticsVisibility, analytics_visibility_for, restrict_analytics_payload
from apps.branches.models import Branch
from apps.companies.models import Company


def _permission(code):
    permission, _ = PermissionCode.objects.get_or_create(
        code=code,
        defaults={"module": "analytics", "name": code},
    )
    return permission


@pytest.mark.django_db
def test_r7_migration_registers_analytics_visibility_permissions():
    expected = {
        "analytics.view_executive",
        "analytics.view_sales",
        "analytics.view_revenue",
        "analytics.view_costs",
        "analytics.view_profitability",
        "analytics.view_inventory",
        "analytics.view_crm",
        "analytics.view_billing",
        "analytics.view_global",
        "analytics.manage_visibility",
    }

    assert expected.issubset(set(PermissionCode.objects.values_list("code", flat=True)))


@pytest.mark.django_db
def test_visibility_combines_multiple_roles_and_requires_global_binding(django_user_model):
    company = Company.objects.create(
        legal_name="Visibilidad R7 S.A.", commercial_name="Visibilidad R7", ruc="1799999999019"
    )
    branch = Branch.objects.create(company=company, name="Sucursal R7", code="visibility-r7", city="Quito")
    user = django_user_model.objects.create_user(
        username="visibility-r7", email="visibility-r7@example.com", password="x"
    )
    sales_role = Role.objects.create(code="sales_visibility_r7", name="Ventas visibles R7")
    sales_role.permissions.add(_permission("analytics.view_sales"), _permission("analytics.view_revenue"))
    crm_role = Role.objects.create(code="crm_visibility_r7", name="CRM visible R7")
    crm_role.permissions.add(_permission("analytics.view_crm"), _permission("analytics.view_global"))
    UserRole.objects.create(user=user, role=sales_role, branch=branch)
    UserRole.objects.create(user=user, role=crm_role, branch=branch)

    visibility = analytics_visibility_for(user)

    assert visibility.sales is True
    assert visibility.revenue is True
    assert visibility.crm is True
    assert visibility.inventory is False
    assert visibility.global_branches is False

    UserRole.objects.create(user=user, role=crm_role)
    assert analytics_visibility_for(user).global_branches is True


def test_restricted_payload_removes_unauthorized_values_and_monetary_totals():
    payload = {
        "metrics": {
            "sales_count": 2,
            "sales_total": Decimal("100.00"),
            "total": 4,
            "stock_units": Decimal("7.00"),
        },
        "sales_trend": [{"day": "2026-11-01", "count": 2, "total": Decimal("100.00")}],
        "branch_performance": [{"branch_id": 1, "sales": 2, "total": Decimal("100.00")}],
        "funnel": [{"code": "new", "count": 4}],
        "crm_stages": [{"key": "contacts", "value": 4}],
        "crm_stage_summary": {"contacts": 4},
        "customer_statuses": [{"code": "prospect", "count": 1}],
        "activity_by_type": [{"code": "call", "count": 1}],
        "crm_traceability": {"won_without_sold_sale": 1},
        "vehicle_inventory": {"available": 1},
        "stock_flow": {"inbound": Decimal("2.00")},
        "inventory_profitability": {"potential_margin_total": Decimal("5.00")},
        "billing_summary": {"internal_document_value": Decimal("100.00")},
        "invoice_statuses": [{"code": "issued", "count": 1}],
        "invoice_types": [{"code": "invoice", "count": 1}],
        "tax_statuses": [{"code": "authorized", "count": 1}],
        "billing_traceability": {"authorized_incomplete": 1},
    }

    result = restrict_analytics_payload(payload, AnalyticsVisibility(sales=True))

    assert result["metrics"] == {"sales_count": 2}
    assert result["sales_trend"] == [{"day": "2026-11-01", "count": 2}]
    assert "branch_performance" not in result
    assert "funnel" not in result
    assert "crm_stages" not in result
    assert "crm_stage_summary" not in result
    assert "customer_statuses" not in result
    assert "activity_by_type" not in result
    assert "crm_traceability" not in result
    assert "vehicle_inventory" not in result
    assert "stock_flow" not in result
    assert "inventory_profitability" not in result
    assert "billing_summary" not in result
    assert "invoice_statuses" not in result
    assert "invoice_types" not in result
    assert "tax_statuses" not in result
    assert "billing_traceability" not in result


@pytest.mark.django_db
def test_summary_api_never_returns_sections_without_grant(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="sales-only-r7", email="sales-only-r7@example.com", password="x"
    )
    role = Role.objects.create(code="sales_only_r7", name="Solo ventas R7")
    role.permissions.add(_permission("analytics.view"), _permission("analytics.view_sales"))
    UserRole.objects.create(user=user, role=role)
    client.force_login(user)

    response = client.get("/api/commercial-analytics/summary/")

    assert response.status_code == 200
    body = response.json()
    assert set(body["metrics"]) == {"sales_count"}
    assert "funnel" not in body
    assert "vehicle_inventory" not in body
    assert "inventory_profitability" not in body
    assert "billing_summary" not in body
    assert "tax_statuses" not in body
    assert all("total" not in row for row in body.get("sales_trend", []))
    page = client.get("/dashboard/analytics/")
    assert page.status_code == 200
    assert b'name="advisor"' not in page.content
    assert b'name="source"' not in page.content
    assert client.get("/api/commercial-analytics/summary/", {"advisor": user.pk}).status_code == 400


@pytest.mark.django_db
def test_lead_dataset_requires_crm_visibility_even_with_export(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="export-no-crm-r7", email="export-no-crm-r7@example.com", password="x"
    )
    role = Role.objects.create(code="export_no_crm_r7", name="Exportación sin CRM R7")
    role.permissions.add(_permission("analytics.export"), _permission("analytics.view_sales"))
    UserRole.objects.create(user=user, role=role)
    client.force_login(user)

    response = client.get("/api/commercial-analytics/leads-dataset/")

    assert response.status_code == 403
