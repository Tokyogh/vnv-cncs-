"""ES: Regresiones F20 del pipeline de cuarentena de archivos.

EN: F20 regression coverage for the file quarantine pipeline.
"""

from __future__ import annotations

import hashlib

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings

from apps.customers.models import Customer
from apps.documents.models import FileSecurityInspection, PrivateDocument
from apps.documents.security import (
    FileSecurityBlocked,
    assert_file_release_allowed,
    is_file_release_allowed,
    mark_generated_file_trusted,
    process_file_inspection,
    register_file_security_inspection,
)
from apps.portal.selectors import portal_private_documents_queryset
from apps.documents import security as file_security


def _document(content=b"%PDF-1.4\nsynthetic safe document\n%%EOF", *, customer=None):
    return PrivateDocument.objects.create(
        title="Documento sintético F20",
        document_type=PrivateDocument.DocumentType.CONTRACT,
        status=PrivateDocument.Status.ACTIVE,
        customer=customer,
        file=SimpleUploadedFile("synthetic.pdf", content, content_type="application/pdf"),
        file_hash=hashlib.sha256(content).hexdigest(),
        original_name="synthetic.pdf",
        mime_type="application/pdf",
        size_bytes=len(content),
        extension=".pdf",
    )


@pytest.mark.django_db
@override_settings(VINOVA_FILE_INSPECTION_REQUIRED=True)
def test_missing_inspection_is_blocked():
    document = _document()
    assert is_file_release_allowed(document) is False
    with pytest.raises(FileSecurityBlocked):
        assert_file_release_allowed(document)


@pytest.mark.django_db
@override_settings(
    VINOVA_FILE_INSPECTION_REQUIRED=True,
    VINOVA_FILE_ANTIVIRUS_PROVIDER="memory",
    VINOVA_FILE_ALLOW_SIMULATED_SCANNER=True,
    VINOVA_FILE_CDR_REQUIRED=False,
)
def test_clean_file_is_released_only_after_scan():
    document = _document()
    inspection = register_file_security_inspection(target=document)
    assert inspection.overall_status == FileSecurityInspection.OverallStatus.PENDING
    assert is_file_release_allowed(document) is False
    inspection = process_file_inspection(inspection_id=inspection.pk)
    assert inspection.overall_status == FileSecurityInspection.OverallStatus.CLEAN
    assert inspection.antivirus_status == FileSecurityInspection.StageStatus.CLEAN
    document.refresh_from_db()
    assert is_file_release_allowed(document) is True


@pytest.mark.django_db
@override_settings(
    VINOVA_FILE_INSPECTION_REQUIRED=True,
    VINOVA_FILE_ANTIVIRUS_PROVIDER="memory",
    VINOVA_FILE_ALLOW_SIMULATED_SCANNER=True,
)
def test_detected_marker_remains_quarantined():
    document = _document(b"%PDF-1.4\nVINOVA_QA_MALWARE_MARKER\n%%EOF")
    inspection = register_file_security_inspection(target=document)
    inspection = process_file_inspection(inspection_id=inspection.pk)
    assert inspection.overall_status == FileSecurityInspection.OverallStatus.REJECTED
    assert inspection.antivirus_status == FileSecurityInspection.StageStatus.INFECTED
    assert is_file_release_allowed(document) is False


@pytest.mark.django_db
@override_settings(
    VINOVA_FILE_INSPECTION_REQUIRED=True,
    VINOVA_FILE_ANTIVIRUS_PROVIDER="disabled",
)
def test_disabled_scanner_fails_closed():
    document = _document()
    inspection = register_file_security_inspection(target=document)
    inspection = process_file_inspection(inspection_id=inspection.pk)
    assert inspection.overall_status == FileSecurityInspection.OverallStatus.ERROR
    assert inspection.error_code == "scanner_disabled"
    assert is_file_release_allowed(document) is False


@pytest.mark.django_db
@override_settings(
    VINOVA_FILE_INSPECTION_REQUIRED=True,
    VINOVA_FILE_ANTIVIRUS_PROVIDER="memory",
    VINOVA_FILE_ALLOW_SIMULATED_SCANNER=True,
    VINOVA_FILE_CDR_REQUIRED=True,
)
def test_required_cdr_without_provider_fails_closed():
    document = _document()
    inspection = register_file_security_inspection(target=document)
    inspection = process_file_inspection(inspection_id=inspection.pk)
    assert inspection.overall_status == FileSecurityInspection.OverallStatus.ERROR
    assert inspection.antivirus_status == FileSecurityInspection.StageStatus.CLEAN
    assert inspection.cdr_status == FileSecurityInspection.StageStatus.ERROR
    assert inspection.error_code == "cdr_provider_unavailable"


@pytest.mark.django_db
@override_settings(VINOVA_FILE_INSPECTION_REQUIRED=True)
def test_backend_generated_artifact_has_explicit_trust_record():
    document = _document()
    inspection = mark_generated_file_trusted(target=document)
    assert inspection.overall_status == FileSecurityInspection.OverallStatus.CLEAN
    assert inspection.engine == "internal-generated"
    assert is_file_release_allowed(document) is True


@pytest.mark.django_db
@override_settings(
    VINOVA_FILE_INSPECTION_REQUIRED=True,
    VINOVA_FILE_ANTIVIRUS_PROVIDER="memory",
    VINOVA_FILE_ALLOW_SIMULATED_SCANNER=True,
)
def test_portal_hides_quarantined_document_until_clean():
    customer = Customer.objects.create(first_name="Cliente", email="file-f20@example.com")
    document = _document(customer=customer)
    inspection = register_file_security_inspection(target=document)
    assert not portal_private_documents_queryset(customer).filter(pk=document.pk).exists()
    process_file_inspection(inspection_id=inspection.pk)
    assert portal_private_documents_queryset(customer).filter(pk=document.pk).exists()


@override_settings(VINOVA_CLAMAV_HOST="127.0.0.1", VINOVA_CLAMAV_PORT=3310, VINOVA_CLAMAV_TIMEOUT=2)
def test_clamav_adapter_uses_local_instream_protocol(monkeypatch):
    sent = []

    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def sendall(self, payload):
            sent.append(payload)

        def recv(self, _size):
            return b"stream: OK\0"

    monkeypatch.setattr(file_security.socket, "create_connection", lambda *args, **kwargs: FakeConnection())
    upload = SimpleUploadedFile("scan.pdf", b"%PDF-1.4\nclean\n%%EOF", content_type="application/pdf")
    result = file_security._clamav_scan(upload)
    assert result.status == FileSecurityInspection.StageStatus.CLEAN
    assert sent[0] == b"zINSTREAM\0"
    assert sent[-1] == b"\x00\x00\x00\x00"


@override_settings(VINOVA_CLAMAV_HOST="scanner.example.invalid")
def test_clamav_adapter_rejects_non_local_target(monkeypatch):
    monkeypatch.setattr(
        file_security.socket,
        "create_connection",
        lambda *args, **kwargs: pytest.fail("No debe abrir una conexión no local."),
    )
    upload = SimpleUploadedFile("scan.pdf", b"%PDF-1.4\nclean\n%%EOF", content_type="application/pdf")
    result = file_security._clamav_scan(upload)
    assert result.status == FileSecurityInspection.StageStatus.ERROR
    assert result.error_code == "non_local_scanner_forbidden"
