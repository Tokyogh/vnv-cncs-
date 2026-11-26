"""ES: Regresiones de la máquina de estados y del RIDE autorizado F22.

EN: F22 state machine and authorized RIDE regressions.
"""

from __future__ import annotations

import pytest
from django.core.exceptions import ValidationError

from apps.sri_integration.models import SriDocumentArtifact, SriElectronicDocument
from apps.sri_integration.ride import generate_ride
from apps.sri_integration.state import mark_authorized, transition_document

pytestmark = pytest.mark.django_db

Status = SriElectronicDocument.Status


def test_invalid_transition_is_rejected_without_writing(f22_validated_document, f22_admin):
    document, _xml_bytes = f22_validated_document
    with pytest.raises(ValidationError, match="no permitida"):
        transition_document(document, Status.AUTHORIZED, actor=f22_admin, reason="skip")
    document.refresh_from_db()
    assert document.status == Status.XSD_VALIDATED


def test_authorized_requires_evidence(f22_validated_document, f22_admin):
    document, _xml_bytes = f22_validated_document
    signed = transition_document(document, Status.SIGNED, actor=f22_admin, reason="sign")
    received = transition_document(signed, Status.RECEIVED, actor=f22_admin, reason="received")
    with pytest.raises(ValidationError, match="número de autorización"):
        transition_document(received, Status.AUTHORIZED, actor=f22_admin, reason="no_evidence")
    received.refresh_from_db()
    assert received.status == Status.RECEIVED
    assert received.authorization_number == ""


def test_authorized_with_evidence_is_terminal(f22_validated_document, f22_admin):
    document, _xml_bytes = f22_validated_document
    signed = transition_document(document, Status.SIGNED, actor=f22_admin, reason="sign")
    received = transition_document(signed, Status.RECEIVED, actor=f22_admin, reason="received")
    authorized = mark_authorized(
        received,
        actor=f22_admin,
        authorization_number="0511202601179999999900110010020000000016124542314",
        reason="authorized",
    )
    authorized.refresh_from_db()
    assert authorized.status == Status.AUTHORIZED
    assert authorized.authorization_number
    assert authorized.has_verifiable_authorization is True
    with pytest.raises(ValidationError, match="no permitida"):
        transition_document(authorized, Status.REJECTED, actor=f22_admin, reason="downgrade")


def test_ride_requires_authorized_status(f22_validated_document, f22_admin):
    document, _xml_bytes = f22_validated_document
    signed = transition_document(document, Status.SIGNED, actor=f22_admin, reason="sign")
    received = transition_document(signed, Status.RECEIVED, actor=f22_admin, reason="received")
    with pytest.raises(ValidationError, match="autorizado"):
        generate_ride(actor=f22_admin, document=received)
    assert not SriDocumentArtifact.objects.filter(document=received).exists()


def test_ride_rejects_incomplete_legacy_authorization(f22_validated_document, f22_admin):
    document, _xml_bytes = f22_validated_document
    signed = transition_document(document, Status.SIGNED, actor=f22_admin, reason="sign")
    received = transition_document(signed, Status.RECEIVED, actor=f22_admin, reason="received")
    SriElectronicDocument.objects.filter(pk=received.pk).update(
        status=Status.AUTHORIZED,
        authorization_number="LEGACY-WITHOUT-DATE",
        authorized_at=None,
    )
    received.refresh_from_db()

    assert received.has_verifiable_authorization is False
    with pytest.raises(ValidationError, match="autorizado"):
        generate_ride(actor=f22_admin, document=received)
    assert not SriDocumentArtifact.objects.filter(document=received).exists()
