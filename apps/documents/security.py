"""ES: Pipeline modular y fail-closed para inspección de archivos administrados.

EN: Modular, fail-closed pipeline for managed-file inspection.
"""

from __future__ import annotations

import hashlib
import ipaddress
import re
import socket
import struct
from dataclasses import dataclass
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.services import audit_log
from apps.documents.models import FileSecurityInspection, PrivateDocument, ReusableAsset


class FileSecurityBlocked(ValidationError):
    """ES: El archivo no puede liberarse. EN: The file cannot be released."""


@dataclass(frozen=True)
class ScanResult:
    status: str
    engine: str
    signature: str = ""
    error_code: str = ""
    error_detail: str = ""
    transient: bool = False


def _safe_signature(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._ -]", "", value or "")[:160]


def _hash_field_file(field_file) -> str:
    digest = hashlib.sha256()
    with field_file.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _memory_scan(field_file) -> ScanResult:
    if not settings.VINOVA_FILE_ALLOW_SIMULATED_SCANNER:
        return ScanResult(
            status=FileSecurityInspection.StageStatus.ERROR,
            engine="disabled",
            error_code="simulated_scanner_forbidden",
            error_detail="El escáner simulado no está autorizado.",
        )
    marker = b"VINOVA_QA_MALWARE_MARKER"
    with field_file.open("rb") as handle:
        infected = any(marker in chunk for chunk in iter(lambda: handle.read(1024 * 1024), b""))
    if infected:
        return ScanResult(
            status=FileSecurityInspection.StageStatus.INFECTED,
            engine="memory-qa",
            signature="qa-marker",
        )
    return ScanResult(status=FileSecurityInspection.StageStatus.CLEAN, engine="memory-qa")


def _clamav_host_is_local(host: str) -> bool:
    if host.casefold() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _clamav_scan(field_file) -> ScanResult:
    """ES: Usa el protocolo INSTREAM de clamd solo en loopback. EN: Uses clamd INSTREAM on loopback only."""

    host = settings.VINOVA_CLAMAV_HOST
    if not _clamav_host_is_local(host):
        return ScanResult(
            status=FileSecurityInspection.StageStatus.ERROR,
            engine="clamav",
            error_code="non_local_scanner_forbidden",
            error_detail="El escáner debe ejecutarse en localhost.",
        )
    try:
        with socket.create_connection(
            (host, settings.VINOVA_CLAMAV_PORT),
            timeout=settings.VINOVA_CLAMAV_TIMEOUT,
        ) as connection:
            connection.sendall(b"zINSTREAM\0")
            with field_file.open("rb") as handle:
                for chunk in iter(lambda: handle.read(64 * 1024), b""):
                    connection.sendall(struct.pack("!I", len(chunk)))
                    connection.sendall(chunk)
            connection.sendall(struct.pack("!I", 0))
            response = connection.recv(4096).decode("utf-8", errors="replace").strip("\0\r\n")
    except (OSError, TimeoutError):
        return ScanResult(
            status=FileSecurityInspection.StageStatus.ERROR,
            engine="clamav",
            error_code="scanner_unavailable",
            error_detail="El servicio antivirus local no está disponible.",
            transient=True,
        )
    if response.endswith(" OK"):
        return ScanResult(status=FileSecurityInspection.StageStatus.CLEAN, engine="clamav")
    if response.endswith(" FOUND"):
        signature = response.removeprefix("stream: ").removesuffix(" FOUND")
        return ScanResult(
            status=FileSecurityInspection.StageStatus.INFECTED,
            engine="clamav",
            signature=_safe_signature(signature),
        )
    if "INSTREAM size limit exceeded" in response:
        return ScanResult(
            status=FileSecurityInspection.StageStatus.ERROR,
            engine="clamav",
            error_code="scanner_stream_limit_exceeded",
            error_detail="El archivo supera el límite configurado en el antivirus.",
        )
    return ScanResult(
        status=FileSecurityInspection.StageStatus.ERROR,
        engine="clamav",
        error_code="scanner_protocol_error",
        error_detail="El antivirus devolvió una respuesta no reconocida.",
        transient=True,
    )


def _scan(field_file) -> ScanResult:
    provider = settings.VINOVA_FILE_ANTIVIRUS_PROVIDER
    if provider == "memory":
        return _memory_scan(field_file)
    if provider == "clamav":
        return _clamav_scan(field_file)
    return ScanResult(
        status=FileSecurityInspection.StageStatus.ERROR,
        engine="disabled",
        error_code="scanner_disabled",
        error_detail="No existe un antivirus habilitado.",
    )


def is_file_release_allowed(target) -> bool:
    """ES: Aplica la política global sin asumir limpieza. EN: Applies global policy without assuming cleanliness."""

    if not settings.VINOVA_FILE_INSPECTION_REQUIRED:
        return True
    try:
        inspection = target.security_inspection
    except FileSecurityInspection.DoesNotExist:
        return False
    return inspection.overall_status == FileSecurityInspection.OverallStatus.CLEAN


def assert_file_release_allowed(target) -> None:
    if not is_file_release_allowed(target):
        raise FileSecurityBlocked("El archivo continúa en cuarentena o no superó la inspección.")


@transaction.atomic
def register_file_security_inspection(*, target, actor=None) -> FileSecurityInspection | None:
    """ES: Inicia o reinicia cuarentena tras una carga. EN: Starts or resets quarantine after upload."""

    if not settings.VINOVA_FILE_INSPECTION_REQUIRED:
        return None
    if not isinstance(target, (PrivateDocument, ReusableAsset)):
        raise TypeError("Tipo de archivo administrado no soportado.")
    target_field = "private_document" if isinstance(target, PrivateDocument) else "reusable_asset"
    file_hash = target.file_hash or _hash_field_file(target.file)
    inspection, _created = FileSecurityInspection.objects.update_or_create(
        **{target_field: target},
        defaults={
            "overall_status": FileSecurityInspection.OverallStatus.PENDING,
            "antivirus_status": FileSecurityInspection.StageStatus.PENDING,
            "cdr_status": (
                FileSecurityInspection.StageStatus.PENDING
                if settings.VINOVA_FILE_CDR_REQUIRED
                else FileSecurityInspection.StageStatus.NOT_REQUIRED
            ),
            "engine": "",
            "signature": "",
            "file_hash": file_hash,
            "attempt_count": 0,
            "max_attempts": settings.VINOVA_FILE_SCAN_MAX_ATTEMPTS,
            "next_attempt_at": None,
            "started_at": None,
            "completed_at": None,
            "error_code": "",
            "error_detail": "",
        },
    )
    audit_log(
        user=actor,
        action="documents.security.quarantine",
        target=target,
        after={"inspection_id": inspection.pk, "overall_status": inspection.overall_status, "file_hash": file_hash},
    )
    from apps.documents.tasks import process_file_security_inspection

    transaction.on_commit(lambda: process_file_security_inspection.delay(inspection.pk), robust=True)
    return inspection


@transaction.atomic
def mark_generated_file_trusted(*, target, actor=None) -> FileSecurityInspection | None:
    """ES: Libera solo artefactos creados dentro del backend. EN: Releases backend-generated artifacts only."""

    if not settings.VINOVA_FILE_INSPECTION_REQUIRED:
        return None
    target_field = "private_document" if isinstance(target, PrivateDocument) else "reusable_asset"
    inspection, _created = FileSecurityInspection.objects.update_or_create(
        **{target_field: target},
        defaults={
            "overall_status": FileSecurityInspection.OverallStatus.CLEAN,
            "antivirus_status": FileSecurityInspection.StageStatus.NOT_REQUIRED,
            "cdr_status": FileSecurityInspection.StageStatus.NOT_REQUIRED,
            "engine": "internal-generated",
            "file_hash": target.file_hash or _hash_field_file(target.file),
            "completed_at": timezone.now(),
            "error_code": "",
            "error_detail": "",
        },
    )
    audit_log(user=actor, action="documents.security.generated_trusted", target=target, after={"inspection_id": inspection.pk})
    return inspection


def _inspection_file(inspection: FileSecurityInspection):
    target = inspection.target
    if target is None or not target.file:
        raise FileNotFoundError
    return target, target.file


def process_file_inspection(*, inspection_id: int) -> FileSecurityInspection:
    """ES: Reclama, inspecciona y finaliza sin mantener bloqueo durante E/S.

    EN: Claims, scans, and finalizes without holding a database lock during I/O.
    """

    with transaction.atomic():
        inspection = FileSecurityInspection.objects.select_for_update().get(pk=inspection_id)
        if inspection.overall_status not in {
            FileSecurityInspection.OverallStatus.PENDING,
            FileSecurityInspection.OverallStatus.ERROR,
        }:
            return inspection
        if inspection.next_attempt_at and inspection.next_attempt_at > timezone.now():
            return inspection
        inspection.overall_status = FileSecurityInspection.OverallStatus.PROCESSING
        inspection.attempt_count += 1
        inspection.started_at = timezone.now()
        inspection.save(update_fields=["overall_status", "attempt_count", "started_at", "updated_at"])

    try:
        target, field_file = _inspection_file(inspection)
        current_hash = _hash_field_file(field_file)
        if current_hash != inspection.file_hash:
            result = ScanResult(
                status=FileSecurityInspection.StageStatus.ERROR,
                engine="integrity",
                error_code="file_hash_changed",
                error_detail="El contenido cambió después de entrar en cuarentena.",
            )
        else:
            result = _scan(field_file)
    except (OSError, FileNotFoundError):
        target = inspection.target
        result = ScanResult(
            status=FileSecurityInspection.StageStatus.ERROR,
            engine="storage",
            error_code="file_unavailable",
            error_detail="El archivo en cuarentena no está disponible.",
            transient=True,
        )

    with transaction.atomic():
        # ES: ambos destinos son anulables y sus LEFT JOIN no pueden quedar
        # bajo FOR UPDATE en PostgreSQL. El lock protege la inspección; el
        # destino se resuelve después dentro de la misma transacción.
        # EN: both targets are nullable and PostgreSQL cannot lock their LEFT
        # JOIN rows. The inspection row is locked; its target is resolved next
        # within the same transaction.
        inspection = FileSecurityInspection.objects.select_for_update().get(pk=inspection_id)
        inspection.antivirus_status = result.status
        inspection.engine = result.engine
        inspection.signature = result.signature
        inspection.error_code = result.error_code
        inspection.error_detail = result.error_detail
        inspection.next_attempt_at = None
        now = timezone.now()
        if result.status == FileSecurityInspection.StageStatus.INFECTED:
            inspection.overall_status = FileSecurityInspection.OverallStatus.REJECTED
            inspection.completed_at = now
        elif result.status == FileSecurityInspection.StageStatus.CLEAN and not settings.VINOVA_FILE_CDR_REQUIRED:
            inspection.cdr_status = FileSecurityInspection.StageStatus.NOT_REQUIRED
            inspection.overall_status = FileSecurityInspection.OverallStatus.CLEAN
            inspection.completed_at = now
        elif result.status == FileSecurityInspection.StageStatus.CLEAN:
            inspection.cdr_status = FileSecurityInspection.StageStatus.ERROR
            inspection.overall_status = FileSecurityInspection.OverallStatus.ERROR
            inspection.error_code = "cdr_provider_unavailable"
            inspection.error_detail = "La política exige CDR y no existe un proveedor homologado."
            inspection.completed_at = now
        else:
            inspection.overall_status = FileSecurityInspection.OverallStatus.ERROR
            if result.transient and inspection.attempt_count < inspection.max_attempts:
                inspection.next_attempt_at = now + timedelta(minutes=2 ** inspection.attempt_count)
            else:
                inspection.completed_at = now
        inspection.save()
        target = inspection.target
        audit_log(
            action="documents.security.inspect",
            target=target,
            after={
                "inspection_id": inspection.pk,
                "overall_status": inspection.overall_status,
                "antivirus_status": inspection.antivirus_status,
                "cdr_status": inspection.cdr_status,
                "engine": inspection.engine,
                "error_code": inspection.error_code,
            },
        )
        if (
            inspection.overall_status == FileSecurityInspection.OverallStatus.CLEAN
            and isinstance(target, PrivateDocument)
            and target.customer_id
            and target.document_type != PrivateDocument.DocumentType.INVOICE
            and target.status == PrivateDocument.Status.ACTIVE
        ):
            from apps.notifications.services import schedule_customer_event_notification

            schedule_customer_event_notification(
                customer=target.customer,
                title=f"Nuevo documento: {target.title}",
                body="Se publicó un nuevo documento privado en tu expediente.",
                message_type="document",
                dedup_key=f"document:{target.pk}:published",
                branch=target.branch,
                related_vehicle=target.vehicle,
                related_sale=target.sale,
                related_document=target,
            )
        return inspection
