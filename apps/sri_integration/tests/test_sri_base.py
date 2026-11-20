"""ES: Este módulo especifica regresiones ejecutables para el dominio de configuración SRI heredada.

EN: This module specifies executable regressions for the sri integration domain.

Contexto existente / Existing context:
Regression coverage for sri base in the sri_integration domain.
"""

import hashlib
import os
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.invoices.models import InvoiceLine, InvoiceRecord
from apps.sri_integration.artifacts import store_artifact
from apps.sri_integration.models import (
    SriConfiguration,
    SriDocumentArtifact,
    SriElectronicDocument,
    SriEstablishment,
    SriSequence,
)
from apps.sri_integration.selectors import get_or_create_sri_configuration
from apps.sri_integration.services import (
    build_unsigned_invoice_xml,
    prepare_electronic_invoice,
    validate_invoice_xml_xsd,
)


@pytest.fixture(autouse=True)
def enable_sri_module(settings):
    settings.VINOVA_MODULE_SRI_ENABLED = True


@pytest.fixture
def sri_admin(django_user_model):
    user = django_user_model.objects.create_user(username="sriadmin", email="sriadmin@example.com", password="x")
    perm = PermissionCode.objects.create(module="sri", code="sri.manage", name="Gestionar SRI")
    role = Role.objects.create(code="sri_admin_v014", name="SRI admin v0.14", level=4)
    role.permissions.add(perm)
    UserRole.objects.create(user=user, role=role)
    return user


@pytest.fixture
def company():
    return Company.objects.create(
        legal_name="Vinova Demo Motors S.A.",
        commercial_name="Vinova Demo",
        ruc="1799999999001",
        address="Matriz Quito",
        is_active=True,
    )


@pytest.mark.django_db
def test_sri_configuration_is_created_from_company(company):
    config = get_or_create_sri_configuration(company)
    assert config.ruc == company.ruc
    assert config.environment == SriConfiguration.Environment.TEST


@pytest.mark.django_db
def test_sri_admin_can_update_configuration(client, sri_admin, company):
    client.force_login(sri_admin)
    response = client.post(
        "/dashboard/company/sri/",
        {
            "ruc": company.ruc,
            "legal_name": company.legal_name,
            "commercial_name": company.commercial_name,
            "matrix_address": "Matriz Quito",
            "environment": SriConfiguration.Environment.TEST,
            "emission_type": "1",
            "taxpayer_regime": "General",
            "technical_contact_name": "TI",
            "technical_contact_email": "ti@example.com",
            "notes": "Preparado para pruebas",
        },
    )
    assert response.status_code == 302
    config = SriConfiguration.objects.get(company=company)
    assert config.status == SriConfiguration.Status.DRAFT
    from apps.sri_integration.forms import SriConfigurationForm

    assert "status" not in SriConfigurationForm().fields


@pytest.mark.django_db
def test_sri_sequence_preview(company):
    config = get_or_create_sri_configuration(company)
    establishment = SriEstablishment.objects.create(configuration=config, establishment_code="001", emission_point_code="002", name="Sur")
    sequence = SriSequence.objects.create(establishment=establishment, document_type=SriSequence.DocumentType.INVOICE, current_number=9)
    assert sequence.next_number_preview == "001-002-000000010"


@pytest.mark.django_db
def test_invalid_company_ruc_does_not_break_sri_bootstrap():
    company = Company.objects.create(
        legal_name="Empresa técnica",
        commercial_name="Empresa técnica",
        ruc="SMOKE-INVALID-RUC",
        is_active=True,
    )
    config = get_or_create_sri_configuration(company)
    assert config.ruc == ""


@pytest.mark.django_db
def test_sri_form_rejects_non_numeric_or_wrong_length_ruc():
    from apps.sri_integration.forms import SriConfigurationForm

    form = SriConfigurationForm(
        data={
            "ruc": "SMOKE-INVALID",
            "legal_name": "Empresa técnica",
            "commercial_name": "Empresa técnica",
            "matrix_address": "Quito",
            "environment": SriConfiguration.Environment.TEST,
            "emission_type": "1",
        }
    )
    assert not form.is_valid()
    assert "ruc" in form.errors


@pytest.mark.django_db
def test_sri_routes_are_closed_when_global_module_is_disabled(client, sri_admin, company, settings):
    before_count = SriConfiguration.objects.filter(company=company).count()
    settings.VINOVA_MODULE_SRI_ENABLED = False
    client.force_login(sri_admin)
    assert client.get("/dashboard/company/sri/").status_code == 404
    assert SriConfiguration.objects.filter(company=company).count() == before_count


@pytest.mark.django_db
def test_production_environment_is_rejected_without_external_gate(company):
    from apps.sri_integration.forms import SriConfigurationForm

    form = SriConfigurationForm(
        instance=get_or_create_sri_configuration(company),
        data={
            "is_enabled": True,
            "ruc": company.ruc,
            "legal_name": company.legal_name,
            "commercial_name": company.commercial_name,
            "matrix_address": company.address,
            "environment": SriConfiguration.Environment.PRODUCTION,
            "emission_type": "1",
        },
    )
    assert not form.is_valid()
    assert "environment" in form.errors


@pytest.fixture
def sri_invoice(company, sri_admin):
    branch = Branch.objects.create(company=company, name="Matriz", code="matriz", city="Quito")
    invoice = InvoiceRecord.objects.create(
        number="FAC-MATRIZ-000001",
        company=company,
        branch=branch,
        customer_name="Cliente QA",
        customer_document="0911111111",
        issue_date=timezone.localdate(),
        subtotal=Decimal("100.00"),
        tax_total=Decimal("15.00"),
        total=Decimal("115.00"),
        balance_due=Decimal("115.00"),
        created_by=sri_admin,
    )
    line = InvoiceLine.objects.create(
        invoice=invoice,
        description="Servicio QA",
        quantity=Decimal("1.00"),
        unit_price=Decimal("100.00"),
        tax_rate=Decimal("15.00"),
    )
    line.calculate_totals()
    line.save()
    config = get_or_create_sri_configuration(company)
    config.is_enabled = True
    config.matrix_address = company.address
    config.save(update_fields=["is_enabled", "matrix_address", "updated_at"])
    establishment = SriEstablishment.objects.create(
        configuration=config,
        establishment_code="001",
        emission_point_code="002",
        name="Matriz",
        address=company.address,
        branch=branch,
        is_default=True,
    )
    SriSequence.objects.create(
        establishment=establishment,
        document_type=SriSequence.DocumentType.INVOICE,
        current_number=0,
    )
    return invoice


@pytest.mark.django_db
def test_prepare_invoice_is_idempotent_and_keeps_internal_invoice_separate(sri_invoice, sri_admin):
    document = prepare_electronic_invoice(actor=sri_admin, invoice=sri_invoice)
    repeated = prepare_electronic_invoice(actor=sri_admin, invoice=sri_invoice)
    assert repeated.pk == document.pk
    assert len(document.access_key) == 49
    assert document.access_key.isdigit()
    assert document.status == SriElectronicDocument.Status.DRAFT
    assert sri_invoice.access_key == ""
    sequence = SriSequence.objects.get(establishment=document.establishment)
    assert sequence.current_number == 1


@pytest.mark.django_db
def test_private_sri_dossier_lists_details_and_audited_download(client, sri_invoice, sri_admin):
    document = prepare_electronic_invoice(actor=sri_admin, invoice=sri_invoice)
    artifact = store_artifact(
        document=document,
        kind=SriDocumentArtifact.Kind.SIGNED_XML,
        content=b"<factura>privada</factura>",
        extension="xml",
        content_type="application/xml",
        actor=sri_admin,
    )
    client.force_login(sri_admin)

    listing = client.get("/dashboard/company/sri/documents/")
    detail = client.get(f"/dashboard/company/sri/documents/{document.pk}/")
    download = client.get(
        f"/dashboard/company/sri/documents/{document.pk}/artifacts/{artifact.pk}/download/"
    )

    assert listing.status_code == 200
    assert sri_invoice.number.encode() in listing.content
    assert detail.status_code == 200
    assert document.access_key.encode() in detail.content
    assert download.status_code == 200
    assert download["Cache-Control"] == "private, no-store"
    assert b"".join(download.streaming_content) == b"<factura>privada</factura>"


@pytest.mark.django_db
def test_unsigned_xml_is_explicitly_not_xsd_validated(sri_invoice, sri_admin):
    document = prepare_electronic_invoice(actor=sri_admin, invoice=sri_invoice)
    xml_bytes = build_unsigned_invoice_xml(document=document)
    document.refresh_from_db()
    assert b'<factura id="comprobante" version="2.1.0">' in xml_bytes
    assert document.status == SriElectronicDocument.Status.XML_GENERATED
    assert document.status != SriElectronicDocument.Status.XSD_VALIDATED
    assert len(document.xml_sha256) == 64


@pytest.mark.django_db
@pytest.mark.skipif(
    not os.getenv("VINOVA_F21_SRI_XSD_PATH"),
    reason="requiere paquete XSD oficial descargado fuera de Git",
)
def test_generated_invoice_validates_against_official_xsd(settings, sri_invoice, sri_admin):
    settings.VINOVA_SRI_XSD_PATH = os.environ["VINOVA_F21_SRI_XSD_PATH"]
    document = prepare_electronic_invoice(actor=sri_admin, invoice=sri_invoice)
    xml_bytes = build_unsigned_invoice_xml(document=document)

    validate_invoice_xml_xsd(actor=sri_admin, document=document, xml_bytes=xml_bytes)

    document.refresh_from_db()
    assert document.status == SriElectronicDocument.Status.XSD_VALIDATED


@pytest.mark.django_db
def test_xsd_validation_failure_is_audited_and_fails_closed(settings, tmp_path, sri_invoice, sri_admin):
    xsd_path = tmp_path / "reject-all.xsd"
    xsd_path.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
        <xsd:schema xmlns:xsd="http://www.w3.org/2001/XMLSchema">
          <xsd:element name="otro" type="xsd:string"/>
        </xsd:schema>
        """,
        encoding="utf-8",
    )
    settings.VINOVA_SRI_XSD_PATH = str(xsd_path)
    document = prepare_electronic_invoice(actor=sri_admin, invoice=sri_invoice)
    xml_bytes = build_unsigned_invoice_xml(document=document)
    document.xml_sha256 = hashlib.sha256(xml_bytes).hexdigest()
    document.save(update_fields=["xml_sha256", "updated_at"])

    with pytest.raises(ValidationError, match="no cumple"):
        validate_invoice_xml_xsd(actor=sri_admin, document=document, xml_bytes=xml_bytes)

    document.refresh_from_db()
    assert document.status == SriElectronicDocument.Status.ERROR
    assert document.last_error_code == "xsd_validation_failed"


@pytest.mark.django_db
def test_prepare_invoice_rejects_company_without_per_company_activation(company, sri_admin):
    branch = Branch.objects.create(company=company, name="Norte", code="norte", city="Quito")
    invoice = InvoiceRecord.objects.create(
        number="FAC-NORTE-000001",
        company=company,
        branch=branch,
        customer_name="Cliente QA",
        customer_document="0911111111",
        total=Decimal("1.00"),
    )
    get_or_create_sri_configuration(company)
    with pytest.raises(ValidationError, match="no habilitó"):
        prepare_electronic_invoice(actor=sri_admin, invoice=invoice)
