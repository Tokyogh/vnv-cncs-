"""ES: Máquina de estados del documento electrónico SRI.

EN: State machine for the SRI electronic document.

Impide saltos inválidos y garantiza que `AUTORIZADA` solo se alcance con número
y fecha de autorización reales. `RECIBIDA` nunca habilita por sí sola el estado
autorizado.

It blocks invalid jumps and guarantees that `AUTHORIZED` is reached only with a
real authorization number and date. `RECEIVED` never enables the authorized
state by itself.
"""

from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.services import audit_log
from apps.sri_integration.models import SriElectronicDocument

Status = SriElectronicDocument.Status

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    Status.DRAFT: {Status.XML_GENERATED, Status.ERROR},
    Status.XML_GENERATED: {Status.XSD_VALIDATED, Status.ERROR},
    Status.XSD_VALIDATED: {Status.SIGN_PENDING, Status.SIGNED, Status.ERROR},
    Status.SIGN_PENDING: {Status.SIGNED, Status.ERROR},
    Status.SIGNED: {Status.RECEIVED, Status.REJECTED, Status.ERROR},
    Status.RECEIVED: {Status.AUTHORIZATION_PENDING, Status.AUTHORIZED, Status.REJECTED, Status.ERROR},
    Status.AUTHORIZATION_PENDING: {Status.AUTHORIZED, Status.REJECTED, Status.RECEIVED, Status.ERROR},
    Status.AUTHORIZED: set(),
    Status.REJECTED: {Status.ERROR},
    Status.ERROR: set(),
}


@transaction.atomic
def transition_document(
    document: SriElectronicDocument,
    new_status: str,
    *,
    actor=None,
    reason: str = "",
    error_code: str | None = None,
    error_detail: str | None = None,
    authorization_number: str | None = None,
    authorized_at=None,
) -> SriElectronicDocument:
    """ES: Aplica una transición válida y audita el cambio.

    EN: Applies a valid transition and audits the change.

    La fila se bloquea para evitar transiciones concurrentes desde estados
    obsoletos. Un intento inválido no altera el documento.
    """

    if new_status not in dict(Status.choices):
        raise ValidationError("Estado SRI desconocido.")
    locked = SriElectronicDocument.objects.select_for_update().get(pk=document.pk)
    current = locked.status
    if new_status == current:
        return locked
    if new_status not in ALLOWED_TRANSITIONS.get(current, set()):
        raise ValidationError(
            f"Transición SRI no permitida: {current} → {new_status}."
        )

    before = {"status": current}
    update_fields = ["status", "updated_at"]
    locked.status = new_status

    if new_status == Status.AUTHORIZED:
        number = (authorization_number or "").strip()
        if not number:
            raise ValidationError("La autorización requiere número de autorización del SRI.")
        if authorized_at is None:
            raise ValidationError("La autorización requiere fecha de autorización del SRI.")
        locked.authorization_number = number[:80]
        locked.authorized_at = authorized_at
        update_fields.extend(["authorization_number", "authorized_at"])
    elif new_status in {Status.REJECTED, Status.ERROR}:
        if error_code is not None:
            locked.last_error_code = error_code[:80]
            update_fields.append("last_error_code")
        if error_detail is not None:
            locked.last_error_detail = error_detail[:2000]
            update_fields.append("last_error_detail")
    elif new_status in {Status.RECEIVED, Status.AUTHORIZATION_PENDING}:
        # ES: Un estado no autorizado limpia errores previos sin tocar la autorización.
        # EN: A non-authorized state clears previous errors without touching authorization.
        locked.last_error_code = ""
        locked.last_error_detail = ""
        update_fields.extend(["last_error_code", "last_error_detail"])

    locked.save(update_fields=update_fields)
    audit_log(
        user=actor,
        action="sri.document.transition",
        target=locked,
        before=before,
        after={
            "status": locked.status,
            "reason": reason[:200],
            "authorization_number": locked.authorization_number if new_status == Status.AUTHORIZED else "",
        },
    )
    return locked


def assert_transition_allowed(current: str, new_status: str) -> None:
    """ES: Valida una transición sin escribir, útil para precondiciones.

    EN: Validates a transition without writing, useful for preconditions.
    """

    if new_status not in dict(Status.choices):
        raise ValidationError("Estado SRI desconocido.")
    if new_status != current and new_status not in ALLOWED_TRANSITIONS.get(current, set()):
        raise ValidationError(
            f"Transición SRI no permitida: {current} → {new_status}."
        )


def mark_rejected(
    document: SriElectronicDocument,
    *,
    actor=None,
    error_code: str,
    error_detail: str,
    reason: str = "",
) -> SriElectronicDocument:
    """ES: Registra un rechazo sin habilitar autorización.

    EN: Records a rejection without enabling authorization.
    """

    return transition_document(
        document,
        Status.REJECTED,
        actor=actor,
        reason=reason or "rejected",
        error_code=error_code,
        error_detail=error_detail,
    )


def mark_authorized(
    document: SriElectronicDocument,
    *,
    actor=None,
    authorization_number: str,
    authorized_at=None,
    reason: str = "",
) -> SriElectronicDocument:
    """ES: Marca autorización solo con evidencia del SRI.

    EN: Marks authorization only with SRI evidence.
    """

    return transition_document(
        document,
        Status.AUTHORIZED,
        actor=actor,
        reason=reason or "authorized",
        authorization_number=authorization_number,
        authorized_at=authorized_at or timezone.now(),
    )
