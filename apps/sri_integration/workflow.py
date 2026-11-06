"""ES: Flujo tributario SRI: firma, recepción y autorización verificables.

EN: SRI tax workflow: verifiable signing, reception, and authorization.

Cada paso persiste su artefacto privado y audita la transición. Un resultado
`RECIBIDA` no habilita `AUTHORIZED`; solo `AUTORIZADO` con evidencia lo hace.

Each step persists its private artifact and audits the transition. A `RECEIVED`
result does not enable `AUTHORIZED`; only `AUTORIZADO` with evidence does.
"""

from __future__ import annotations

import hashlib
from datetime import datetime

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.audit.services import audit_log
from apps.common.modules import is_module_enabled
from apps.sri_integration.artifacts import latest_artifact, read_artifact, store_artifact
from apps.sri_integration.models import SriConfiguration, SriDocumentArtifact, SriElectronicDocument
from apps.sri_integration.state import mark_authorized, mark_rejected, transition_document
from apps.sri_integration.transport import query_authorization, send_reception
from apps.sri_integration.xml_signing import sign_xml, verify_xml_signature

Status = SriElectronicDocument.Status


def _ensure_module_and_test_environment(config: SriConfiguration) -> None:
    if not is_module_enabled("sri"):
        raise ValidationError("El módulo SRI está deshabilitado en esta instalación.")
    if not config.is_enabled:
        raise ValidationError("La empresa no habilitó la preparación SRI.")
    if config.environment == SriConfiguration.Environment.PRODUCTION:
        raise ValidationError("La emisión SRI en producción está bloqueada hasta cerrar los gates externos.")


def _parse_authorized_at(raw_value: str) -> datetime:
    parsed = parse_datetime(raw_value) if raw_value else None
    if parsed is not None:
        if timezone.is_naive(parsed):
            return timezone.make_aware(parsed)
        return parsed
    return timezone.now()


@transaction.atomic
def sign_invoice_document(
    *,
    actor,
    document: SriElectronicDocument,
    xml_bytes: bytes,
    certificate_bytes: bytes | None = None,
    password: str | None = None,
) -> SriElectronicDocument:
    """ES: Firma el XML validado y guarda el artefacto firmado.

    EN: Signs the validated XML and stores the signed artifact.

    Requiere que `xml_bytes` coincida con la huella registrada por la validación
    XSD y que el estado sea `XSD_VALIDATED`. Nunca firma en producción.
    """

    if settings.VINOVA_SRI_SIGNING_PROVIDER != "p12_local":
        raise ValidationError("La firma XAdES no está habilitada en esta instalación.")
    locked = SriElectronicDocument.objects.select_for_update().get(pk=document.pk)
    _ensure_module_and_test_environment(locked.configuration)
    if locked.status != Status.XSD_VALIDATED:
        raise ValidationError("El documento debe estar validado con XSD antes de firmar.")
    if not xml_bytes or hashlib.sha256(xml_bytes).hexdigest() != locked.xml_sha256:
        raise ValidationError("El XML no coincide con la huella validada.")
    if certificate_bytes is None:
        if not locked.configuration.certificate_file:
            raise ValidationError("No hay certificado SRI configurado para esta empresa.")
        with locked.configuration.certificate_file.open("rb") as handler:
            certificate_bytes = handler.read()
    password = password if password is not None else settings.VINOVA_SRI_CERTIFICATE_PASSWORD
    signed_xml = sign_xml(
        xml_bytes,
        certificate_bytes=certificate_bytes,
        password=password,
        algorithm=settings.VINOVA_SRI_SIGNATURE_ALGORITHM,
    )
    verify_xml_signature(signed_xml)
    signed_hash = hashlib.sha256(signed_xml).hexdigest()
    store_artifact(
        document=locked,
        kind=SriDocumentArtifact.Kind.SIGNED_XML,
        content=signed_xml,
        extension="xml",
        content_type="application/xml",
        actor=actor,
    )
    SriElectronicDocument.objects.filter(pk=locked.pk).update(xml_sha256=signed_hash)
    locked.xml_sha256 = signed_hash
    audit_log(
        user=actor,
        action="sri.document.sign",
        target=locked,
        after={
            "status": locked.status,
            "signed_sha256": signed_hash,
            "algorithm": settings.VINOVA_SRI_SIGNATURE_ALGORITHM,
            "verified": True,
        },
    )
    return transition_document(locked, Status.SIGNED, actor=actor, reason="xades_signed")


@transaction.atomic
def transmit_document_to_sri(
    *, actor, document: SriElectronicDocument, force: bool = False
) -> SriElectronicDocument:
    """ES: Envía el XML firmado y registra la respuesta de recepción.

    EN: Sends signed XML and records the reception response.

    Una respuesta `DEVUELTA` deja el documento `REJECTED`. Los errores de
    transporte no alteran el estado firmado.
    """

    locked = SriElectronicDocument.objects.select_for_update().get(pk=document.pk)
    _ensure_module_and_test_environment(locked.configuration)
    if locked.status in {Status.RECEIVED, Status.AUTHORIZATION_PENDING, Status.AUTHORIZED}:
        if not force:
            return locked
    if locked.status != Status.SIGNED:
        raise ValidationError("El documento debe estar firmado antes de transmitirse.")
    signed_artifact = latest_artifact(locked, SriDocumentArtifact.Kind.SIGNED_XML)
    if signed_artifact is None:
        raise ValidationError("No existe XML firmado para transmitir.")
    signed_xml = read_artifact(signed_artifact)
    if hashlib.sha256(signed_xml).hexdigest() != signed_artifact.sha256:
        raise ValidationError("El XML firmado no coincide con su huella registrada.")
    result = send_reception(signed_xml, environment=locked.environment)
    store_artifact(
        document=locked,
        kind=SriDocumentArtifact.Kind.RECEIPT_RESPONSE,
        content=result.raw_xml,
        extension="xml",
        content_type="application/xml",
        actor=actor,
    )
    if result.received:
        return transition_document(
            locked, Status.RECEIVED, actor=actor, reason="sri_received"
        )
    detail = result.messages[0].message if result.messages else result.status
    return mark_rejected(
        locked,
        actor=actor,
        error_code="sri_reception_rejected",
        error_detail=detail[:2000],
        reason="sri_reception_rejected",
    )


@transaction.atomic
def refresh_document_authorization(
    *, actor, document: SriElectronicDocument
) -> SriElectronicDocument:
    """ES: Consulta autorización y solo marca `AUTHORIZED` con evidencia.

    EN: Queries authorization and marks `AUTHORIZED` only with evidence.
    """

    locked = SriElectronicDocument.objects.select_for_update().get(pk=document.pk)
    _ensure_module_and_test_environment(locked.configuration)
    if locked.status == Status.AUTHORIZED:
        return locked
    if locked.status not in {Status.RECEIVED, Status.AUTHORIZATION_PENDING}:
        raise ValidationError("El documento debe estar recibido para consultar autorización.")
    result = query_authorization(locked.access_key, environment=locked.environment)
    store_artifact(
        document=locked,
        kind=SriDocumentArtifact.Kind.AUTHORIZATION_RESPONSE,
        content=result.raw_xml,
        extension="xml",
        content_type="application/xml",
        actor=actor,
    )
    if result.status == "AUTORIZADO":
        if result.authorized_xml:
            store_artifact(
                document=locked,
                kind=SriDocumentArtifact.Kind.AUTHORIZED_XML,
                content=result.authorized_xml.encode("utf-8"),
                extension="xml",
                content_type="application/xml",
                actor=actor,
            )
        return mark_authorized(
            locked,
            actor=actor,
            authorization_number=result.authorization_number or locked.access_key,
            authorized_at=_parse_authorized_at(result.authorized_at_raw),
            reason="sri_authorized",
        )
    if result.status == "NO AUTORIZADO":
        detail = result.messages[0].message if result.messages else "NO AUTORIZADO"
        return mark_rejected(
            locked,
            actor=actor,
            error_code="sri_not_authorized",
            error_detail=detail[:2000],
            reason="sri_not_authorized",
        )
    if result.status in {"EN PROCESO", "PPR"}:
        return transition_document(
            locked,
            Status.AUTHORIZATION_PENDING,
            actor=actor,
            reason="sri_authorization_in_process",
        )
    raise ValidationError("El SRI devolvió un estado de autorización no reconocido.")


def authorized_document_snapshot(document: SriElectronicDocument) -> dict:
    """ES: Datos mínimos para RIDE; exige autorización previa.

    EN: Minimal RIDE data; requires prior authorization.
    """

    if document.status != Status.AUTHORIZED or not document.authorization_number:
        raise ValidationError("El RIDE solo puede generarse desde un comprobante autorizado.")
    invoice = document.invoice
    return {
        "access_key": document.access_key,
        "authorization_number": document.authorization_number,
        "authorized_at": document.authorized_at,
        "environment": document.environment,
        "legal_name": document.configuration.legal_name,
        "commercial_name": document.configuration.commercial_name,
        "ruc": document.configuration.ruc,
        "establishment": document.establishment.establishment_code,
        "emission_point": document.establishment.emission_point_code,
        "sequential": f"{document.sequential_number:09d}",
        "invoice_number": invoice.number,
        "issue_date": invoice.issue_date,
        "customer_name": invoice.customer_name,
        "customer_document": invoice.customer_document,
        "currency": invoice.currency,
        "subtotal": invoice.subtotal,
        "discount_total": invoice.discount_total,
        "tax_total": invoice.tax_total,
        "total": invoice.total,
        "lines": [
            {
                "description": line.description,
                "quantity": line.quantity,
                "unit_price": line.unit_price,
                "discount_amount": line.discount_amount,
                "line_subtotal": line.line_subtotal,
                "tax_rate": line.tax_rate,
                "line_tax": line.line_tax,
                "line_total": line.line_total,
            }
            for line in invoice.lines.all().order_by("pk")
        ],
    }
