"""ES: Regresiones de firma XAdES y verificación criptográfica F22.

EN: F22 XAdES signing and cryptographic verification regressions.
"""

from __future__ import annotations

import hashlib

import pytest
from django.core.exceptions import ValidationError
from lxml import etree

from apps.sri_integration.models import SriDocumentArtifact, SriElectronicDocument
from apps.sri_integration.workflow import sign_invoice_document
from apps.sri_integration.xml_signing import verify_xml_signature

pytestmark = pytest.mark.django_db


@pytest.fixture
def signing_settings(settings):
    settings.VINOVA_SRI_SIGNING_PROVIDER = "p12_local"
    settings.VINOVA_SRI_SIGNATURE_ALGORITHM = "sha256"
    return settings


def test_signed_document_is_verified_and_stored_privately(
    signing_settings, f22_validated_document, f22_certificate, f22_admin
):
    document, xml_bytes = f22_validated_document
    signed = sign_invoice_document(
        actor=f22_admin,
        document=document,
        xml_bytes=xml_bytes,
        certificate_bytes=f22_certificate["bytes"],
        password=f22_certificate["password"],
    )
    signed.refresh_from_db()
    assert signed.status == SriElectronicDocument.Status.SIGNED
    assert verify_xml_signature(_read_signed(signed)) is True
    artifact = signed.artifacts.get(kind=SriDocumentArtifact.Kind.SIGNED_XML)
    assert artifact.sha256 == signed.xml_sha256
    assert artifact.size_bytes > 0
    assert artifact.file.name.startswith("sri/tax/")
    with artifact.file.open("rb") as handler:
        payload = handler.read()
    assert hashlib.sha256(payload).hexdigest() == artifact.sha256
    assert b"<ds:Signature" in payload or b":Signature" in payload


def test_sha1_algorithm_is_supported_for_official_schema(
    signing_settings, f22_validated_document, f22_certificate, f22_admin
):
    signing_settings.VINOVA_SRI_SIGNATURE_ALGORITHM = "sha1"
    document, xml_bytes = f22_validated_document
    signed = sign_invoice_document(
        actor=f22_admin,
        document=document,
        xml_bytes=xml_bytes,
        certificate_bytes=f22_certificate["bytes"],
        password=f22_certificate["password"],
    )
    signed.refresh_from_db()
    assert signed.status == SriElectronicDocument.Status.SIGNED
    assert verify_xml_signature(_read_signed(signed)) is True


def test_tampered_signed_xml_is_rejected(
    signing_settings, f22_validated_document, f22_certificate, f22_admin
):
    document, xml_bytes = f22_validated_document
    sign_invoice_document(
        actor=f22_admin,
        document=document,
        xml_bytes=xml_bytes,
        certificate_bytes=f22_certificate["bytes"],
        password=f22_certificate["password"],
    )
    document.refresh_from_db()
    payload = _read_signed(document)
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    root = etree.fromstring(payload, parser)
    target = root.find("infoFactura/razonSocialComprador")
    target.text = "Cliente alterado"
    tampered = etree.tostring(root, encoding="UTF-8", xml_declaration=True)
    with pytest.raises(ValidationError, match="alterado|no coincide"):
        verify_xml_signature(tampered)


def test_wrong_certificate_password_fails_closed(
    signing_settings, f22_validated_document, f22_certificate, f22_admin
):
    document, xml_bytes = f22_validated_document
    with pytest.raises(ValidationError, match="certificado"):
        sign_invoice_document(
            actor=f22_admin,
            document=document,
            xml_bytes=xml_bytes,
            certificate_bytes=f22_certificate["bytes"],
            password="wrong-password",
        )
    document.refresh_from_db()
    assert document.status == SriElectronicDocument.Status.XSD_VALIDATED


def test_signing_requires_xsd_validation(signing_settings, f22_invoice, f22_admin, f22_certificate):
    from apps.sri_integration.services import build_unsigned_invoice_xml, prepare_electronic_invoice

    document = prepare_electronic_invoice(actor=f22_admin, invoice=f22_invoice)
    xml_bytes = build_unsigned_invoice_xml(document=document)
    document.refresh_from_db()
    with pytest.raises(ValidationError, match="validado con XSD"):
        sign_invoice_document(
            actor=f22_admin,
            document=document,
            xml_bytes=xml_bytes,
            certificate_bytes=f22_certificate["bytes"],
            password=f22_certificate["password"],
        )


def test_signing_disabled_by_default(settings, f22_validated_document, f22_certificate, f22_admin):
    settings.VINOVA_SRI_SIGNING_PROVIDER = "disabled"
    document, xml_bytes = f22_validated_document
    with pytest.raises(ValidationError, match="no está habilitada"):
        sign_invoice_document(
            actor=f22_admin,
            document=document,
            xml_bytes=xml_bytes,
            certificate_bytes=f22_certificate["bytes"],
            password=f22_certificate["password"],
        )


def test_production_environment_cannot_sign(settings, f22_validated_document, f22_certificate, f22_admin):
    from apps.sri_integration.models import SriConfiguration

    settings.VINOVA_SRI_SIGNING_PROVIDER = "p12_local"
    document, xml_bytes = f22_validated_document
    SriConfiguration.objects.filter(pk=document.configuration_id).update(
        environment=SriConfiguration.Environment.PRODUCTION
    )
    document.refresh_from_db()
    with pytest.raises(ValidationError, match="producción"):
        sign_invoice_document(
            actor=f22_admin,
            document=document,
            xml_bytes=xml_bytes,
            certificate_bytes=f22_certificate["bytes"],
            password=f22_certificate["password"],
        )


def _read_signed(document) -> bytes:
    artifact = document.artifacts.get(kind=SriDocumentArtifact.Kind.SIGNED_XML)
    with artifact.file.open("rb") as handler:
        return handler.read()
