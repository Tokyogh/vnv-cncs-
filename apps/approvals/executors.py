"""ES: Ejecutores autorizados para operaciones criticas integradas.

EN: Authorized executors for integrated critical operations.
"""

from django.utils.dateparse import parse_datetime

from apps.approvals.registry import register_executor
from apps.approvals.services import MaterialOperationChange
from apps.audit.services import audit_log
from apps.security_center.models import SecurityPolicy
from apps.security_center.staff_access import validate_staff_enforcement_readiness


@register_executor("security.staff_access_mode.change")
def change_staff_access_mode(*, approval_request, actor=None):
    """ES: Cambia la politica global solo si el recurso aprobado sigue intacto.

    EN: Changes the global policy only when the approved resource is still unchanged.
    """

    payload = approval_request.payload
    try:
        policy_id = int(payload["policy_id"])
        source_mode = str(payload["from_mode"])
        target_mode = str(payload["to_mode"])
        expected_updated_at = parse_datetime(str(payload["expected_updated_at"]))
    except (KeyError, TypeError, ValueError) as exc:
        raise MaterialOperationChange("El contenido aprobado no identifica una politica valida.") from exc
    if target_mode not in SecurityPolicy.StaffAccessMode.values or expected_updated_at is None:
        raise MaterialOperationChange("El modo o la version aprobados no son validos.")

    policy = SecurityPolicy.objects.select_for_update().get(pk=policy_id)
    if policy.staff_access_mode != source_mode or policy.updated_at != expected_updated_at:
        raise MaterialOperationChange("La politica de seguridad cambio despues de solicitar la aprobacion.")
    if target_mode == SecurityPolicy.StaffAccessMode.ENFORCE:
        candidate = SecurityPolicy.objects.get(pk=policy.pk)
        candidate.staff_access_mode = target_mode
        validate_staff_enforcement_readiness(actor=approval_request.requester, policy=candidate)

    before = policy.staff_access_mode
    policy.staff_access_mode = target_mode
    policy.save(update_fields=["staff_access_mode", "updated_at"])
    audit_log(
        user=actor,
        action="security.staff_access_mode.approved_change",
        target=policy,
        before={"staff_access_mode": before},
        after={"staff_access_mode": target_mode, "approval_request": str(approval_request.public_id)},
        is_sensitive=True,
    )
    return {
        "reference": f"security-policy:{policy.pk}:{policy.updated_at.isoformat()}",
        "policy_id": policy.pk,
        "staff_access_mode": target_mode,
    }
