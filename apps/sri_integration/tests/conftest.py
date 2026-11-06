"""ES: Fixtures compartidas para las regresiones técnicas F22 del SRI.

EN: Shared fixtures for the F22 SRI technical regressions.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone as dt_timezone
from decimal import Decimal

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import NameOID
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.invoices.models import InvoiceLine, InvoiceRecord
from apps.sri_integration.models import SriEstablishment, SriSequence
from apps.sri_integration.selectors import get_or_create_sri_configuration
from apps.sri_integration.services import (
    build_unsigned_invoice_xml,
    prepare_electronic_invoice,
    validate_invoice_xml_xsd,
)


@pytest.fixture(autouse=True)
def f22_enable_sri_module(settings):
    settings.VINOVA_MODULE_SRI_ENABLED = True


@pytest.fixture
def f22_admin(django_user_model):
    user = django_user_model.objects.create_user(
        username="sri_f22_admin", email="sri_f22@example.com", password="x"
    )
    permission = PermissionCode.objects.create(module="sri", code="sri.manage", name="Gestionar SRI F22")
    role = Role.objects.create(code="sri_f22_admin", name="SRI F22 admin", level=4)
    role.permissions.add(permission)
    UserRole.objects.create(user=user, role=role)
    return user


@pytest.fixture
def f22_company():
    return Company.objects.create(
        legal_name="Vinova F22 Motors S.A.",
        commercial_name="Vinova F22",
        ruc="1799999999001",
        address="Matriz Quito",
        is_active=True,
    )


@pytest.fixture
def f22_invoice(f22_company, f22_admin):
    branch = Branch.objects.create(company=f22_company, name="Matriz", code="matriz", city="Quito")
    invoice = InvoiceRecord.objects.create(
        number="FAC-F22-000001",
        company=f22_company,
        branch=branch,
        customer_name="Cliente QA",
        customer_document="0911111111",
        issue_date=timezone.localdate(),
        subtotal=Decimal("100.00"),
        tax_total=Decimal("15.00"),
        total=Decimal("115.00"),
        balance_due=Decimal("115.00"),
        created_by=f22_admin,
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
    config = get_or_create_sri_configuration(f22_company)
    config.is_enabled = True
    config.matrix_address = f22_company.address
    config.save(update_fields=["is_enabled", "matrix_address", "updated_at"])
    establishment = SriEstablishment.objects.create(
        configuration=config,
        establishment_code="001",
        emission_point_code="002",
        name="Matriz",
        address=f22_company.address,
        branch=branch,
        is_default=True,
    )
    SriSequence.objects.create(
        establishment=establishment,
        document_type=SriSequence.DocumentType.INVOICE,
        current_number=0,
    )
    return invoice


@pytest.fixture
def f22_qa_schema(tmp_path):
    """ES: Esquema permisivo solo para QA local; no es el XSD oficial.

    EN: Permissive QA-only schema; it is not the official XSD.
    """

    schema_path = tmp_path / "factura-qa.xsd"
    schema_path.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
        <xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
          <xs:element name="factura">
            <xs:complexType>
              <xs:sequence>
                <xs:any processContents="skip" minOccurs="0" maxOccurs="unbounded"/>
              </xs:sequence>
              <xs:anyAttribute processContents="skip"/>
            </xs:complexType>
          </xs:element>
        </xs:schema>
        """,
        encoding="utf-8",
    )
    return str(schema_path)


@pytest.fixture
def f22_validated_document(settings, f22_qa_schema, f22_invoice, f22_admin):
    settings.VINOVA_SRI_XSD_PATH = f22_qa_schema
    document = prepare_electronic_invoice(actor=f22_admin, invoice=f22_invoice)
    xml_bytes = build_unsigned_invoice_xml(document=document)
    validate_invoice_xml_xsd(actor=f22_admin, document=document, xml_bytes=xml_bytes)
    document.refresh_from_db()
    return document, xml_bytes


@pytest.fixture
def f22_certificate():
    """ES: Certificado sintético de QA; nunca debe usarse en producción.

    EN: Synthetic QA certificate; it must never be used in production.
    """

    password = "f22-qa-pass"
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name(
        [
            x509.NameAttribute(NameOID.COMMON_NAME, "VINOVA F22 QA"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "VINOVA QA"),
            x509.NameAttribute(NameOID.COUNTRY_NAME, "EC"),
        ]
    )
    now = datetime.now(dt_timezone.utc)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=30))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )
    pkcs12_bytes = pkcs12.serialize_key_and_certificates(
        b"VINOVA F22 QA",
        key,
        certificate,
        None,
        serialization.BestAvailableEncryption(password.encode("utf-8")),
    )
    return {"bytes": pkcs12_bytes, "password": password}
