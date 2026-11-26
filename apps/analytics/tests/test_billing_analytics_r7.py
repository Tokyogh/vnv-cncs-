"""ES: Verifica definiciones auditables de facturación y expedientes SRI en R7.

EN: Verifies auditable R7 definitions for billing and SRI dossiers.
"""

from datetime import timedelta
from decimal import Decimal
from io import BytesIO

import pytest
from django.utils import timezone
from openpyxl import load_workbook

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.selectors import billing_analytics_data
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.invoices.models import InvoicePaymentApplication, InvoiceRecord
from apps.sri_integration.models import SriConfiguration, SriElectronicDocument, SriEstablishment


def _permission(code):
    permission, _ = PermissionCode.objects.get_or_create(
        code=code,
        defaults={"module": "analytics", "name": code},
    )
    return permission


def _invoice(*, number, company, branch, invoice_type, status, total, paid, authorization_number=""):
    total = Decimal(total)
    paid = Decimal(paid)
    return InvoiceRecord.objects.create(
        number=number,
        invoice_type=invoice_type,
        status=status,
        company=company,
        branch=branch,
        customer_name="Cliente de prueba R7",
        issue_date=timezone.localdate(),
        subtotal=total,
        total=total,
        amount_paid=paid,
        balance_due=total - paid,
        authorization_number=authorization_number,
        access_key="legacy-key" if authorization_number else "",
    )


@pytest.fixture
def billing_analytics_context(django_user_model):
    company = Company.objects.create(
        legal_name="Billing Analytics R7 S.A.",
        commercial_name="Billing Analytics R7",
        ruc="1799999999067",
    )
    local_branch = Branch.objects.create(
        company=company,
        name="Facturación local",
        code="billing-r7-local",
        city="Quito",
    )
    remote_branch = Branch.objects.create(
        company=company,
        name="Facturación remota",
        code="billing-r7-remote",
        city="Cuenca",
    )
    user = django_user_model.objects.create_user(
        username="billing-analytics-r7",
        email="billing-analytics-r7@example.com",
        password="test-only-password",
    )
    role = Role.objects.create(code="billing_analytics_r7", name="Facturación Analytics R7")
    role.permissions.add(
        _permission("analytics.view"),
        _permission("analytics.view_billing"),
        _permission("analytics.export"),
    )
    UserRole.objects.create(user=user, role=role, branch=local_branch)

    legacy_invoice = _invoice(
        number="BILL-R7-001",
        company=company,
        branch=local_branch,
        invoice_type=InvoiceRecord.InvoiceType.INVOICE,
        status=InvoiceRecord.Status.ISSUED,
        total="100.00",
        paid="20.00",
        authorization_number="LEGACY-NOT-SRI-EVIDENCE",
    )
    receipt = _invoice(
        number="BILL-R7-002",
        company=company,
        branch=local_branch,
        invoice_type=InvoiceRecord.InvoiceType.RECEIPT,
        status=InvoiceRecord.Status.PAID,
        total="50.00",
        paid="50.00",
    )
    _invoice(
        number="BILL-R7-003",
        company=company,
        branch=local_branch,
        invoice_type=InvoiceRecord.InvoiceType.PROFORMA,
        status=InvoiceRecord.Status.ISSUED,
        total="999.00",
        paid="0.00",
    )
    authorized_invoice = _invoice(
        number="BILL-R7-004",
        company=company,
        branch=local_branch,
        invoice_type=InvoiceRecord.InvoiceType.INVOICE,
        status=InvoiceRecord.Status.PAID,
        total="200.00",
        paid="200.00",
    )
    incomplete_invoice = _invoice(
        number="BILL-R7-005",
        company=company,
        branch=local_branch,
        invoice_type=InvoiceRecord.InvoiceType.INVOICE,
        status=InvoiceRecord.Status.ISSUED,
        total="300.00",
        paid="0.00",
    )
    void_invoice = _invoice(
        number="BILL-R7-006",
        company=company,
        branch=local_branch,
        invoice_type=InvoiceRecord.InvoiceType.INVOICE,
        status=InvoiceRecord.Status.VOID,
        total="500.00",
        paid="0.00",
    )
    _invoice(
        number="BILL-R7-REMOTE",
        company=company,
        branch=remote_branch,
        invoice_type=InvoiceRecord.InvoiceType.INVOICE,
        status=InvoiceRecord.Status.PAID,
        total="900.00",
        paid="900.00",
    )

    InvoicePaymentApplication.objects.create(invoice=legacy_invoice, amount=Decimal("20.00"))
    InvoicePaymentApplication.objects.create(invoice=receipt, amount=Decimal("50.00"))
    InvoicePaymentApplication.objects.create(
        invoice=authorized_invoice,
        amount=Decimal("200.00"),
        applied_at=timezone.now() - timedelta(days=45),
    )

    configuration = SriConfiguration.objects.create(
        company=company,
        is_enabled=False,
        ruc=company.ruc,
        legal_name=company.legal_name,
        environment=SriConfiguration.Environment.TEST,
    )
    establishment = SriEstablishment.objects.create(
        configuration=configuration,
        establishment_code="001",
        emission_point_code="001",
        name="Matriz de prueba",
        branch=local_branch,
    )
    SriElectronicDocument.objects.create(
        invoice=authorized_invoice,
        configuration=configuration,
        establishment=establishment,
        status=SriElectronicDocument.Status.AUTHORIZED,
        environment=SriConfiguration.Environment.TEST,
        sequential_number=1,
        access_key="1" * 49,
        idempotency_key="billing-r7-authorized",
        authorization_number="SRI-AUTHORIZED-EVIDENCE",
        authorized_at=timezone.now(),
    )
    SriElectronicDocument.objects.create(
        invoice=incomplete_invoice,
        configuration=configuration,
        establishment=establishment,
        status=SriElectronicDocument.Status.AUTHORIZED,
        environment=SriConfiguration.Environment.TEST,
        sequential_number=2,
        access_key="2" * 49,
        idempotency_key="billing-r7-incomplete",
    )
    return {
        "user": user,
        "local_branch": local_branch,
        "void_invoice": void_invoice,
    }


@pytest.mark.django_db
def test_billing_metrics_separate_documents_payments_and_sri_evidence(billing_analytics_context):
    today = timezone.localdate()
    data = billing_analytics_data(
        billing_analytics_context["user"],
        {"start_date": today.replace(day=1), "end_date": today},
    )

    assert data["billing_summary"] == {
        "sri_module_enabled": False,
        "documents": 6,
        "economic_documents": 4,
        "internal_document_value": Decimal("650.00"),
        "recorded_paid": Decimal("270.00"),
        "outstanding_balance": Decimal("380.00"),
        "payment_allocations": Decimal("70.00"),
        "tax_eligible": 3,
        "tax_dossiers": 2,
        "authorized_tax_documents": 1,
        "tax_not_started": 1,
    }
    assert data["billing_traceability"]["authorized_incomplete"] == 1
    assert data["billing_traceability"]["legacy_identifiers_without_dossier"] == 1
    assert {row["code"]: row["count"] for row in data["invoice_statuses"]}[
        InvoiceRecord.Status.VOID
    ] == 1
    assert {row["code"]: row["count"] for row in data["tax_statuses"]}[
        SriElectronicDocument.Status.AUTHORIZED
    ] == 2


@pytest.mark.django_db
def test_billing_filters_apply_to_document_cohort_and_payment_allocations(billing_analytics_context):
    today = timezone.localdate()
    data = billing_analytics_data(
        billing_analytics_context["user"],
        {
            "start_date": today.replace(day=1),
            "end_date": today,
            "invoice_status": InvoiceRecord.Status.PAID,
            "invoice_type": InvoiceRecord.InvoiceType.RECEIPT,
        },
    )

    assert data["billing_summary"]["documents"] == 1
    assert data["billing_summary"]["internal_document_value"] == Decimal("50.00")
    assert data["billing_summary"]["payment_allocations"] == Decimal("50.00")
    assert data["billing_summary"]["tax_eligible"] == 0
    assert data["billing_summary"]["tax_dossiers"] == 0


@pytest.mark.django_db
def test_billing_dashboard_and_export_keep_tax_workflow_separate(client, billing_analytics_context):
    client.force_login(billing_analytics_context["user"])

    dashboard = client.get("/dashboard/analytics/")
    assert dashboard.status_code == 200
    page = dashboard.content.decode()
    assert "Facturación y documentos" in page
    assert "Módulo SRI desactivado" in page
    assert "Pagado registrado en documentos" in page
    assert 'name="invoice_status"' in page
    assert 'name="invoice_type"' in page

    export = client.get("/dashboard/analytics/export/")
    assert export.status_code == 200
    workbook = load_workbook(BytesIO(export.content), read_only=True)
    assert {
        "billing_summary",
        "invoice_statuses",
        "invoice_types",
        "tax_statuses",
        "billing_traceability",
    }.issubset(workbook.sheetnames)
    assert "authorization_number" not in [
        cell.value for cell in next(workbook["billing_summary"].iter_rows())
    ]
