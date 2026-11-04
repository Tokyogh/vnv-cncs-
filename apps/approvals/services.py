"""ES: Servicios transaccionales de quorum, integridad y ejecución crítica.

EN: Transactional services for critical quorum, integrity, and execution.
"""

from __future__ import annotations

import hashlib
import hmac
import json
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone

from apps.accounts.scopes import accessible_branch_ids
from apps.approvals.models import CriticalApprovalDecision, CriticalApprovalPolicy, CriticalApprovalRequest
from apps.approvals.registry import get_executor
from apps.audit.services import audit_log
from apps.notifications.models import NotificationMessage, NotificationRecipient
from apps.security_center.services import get_security_profile


class MaterialOperationChange(Exception):
    """ES: El recurso cambió después de solicitar las aprobaciones.

    EN: The resource changed after approvals were requested.
    """


DEFAULT_CRITICAL_POLICIES = (
    {
        "operation_type": "security-staff-access-enforce",
        "name": "Activar Staff Access en modo enforce",
        "description": "Activa restricciones globales de acceso Staff; no es reducible por su riesgo de bloqueo.",
        "requester_permission": "security.manage",
        "approver_permission": "approvals.review",
        "executor_code": "security.staff_access_mode.change",
        "minimum_approvals": 2,
        "owner_minimum": 2,
        "is_reducible_by_owner": False,
    },
    {
        "operation_type": "security-staff-access-relax",
        "name": "Cambiar Staff Access a monitor u off",
        "description": "Reduce la política global de Staff Access con trazabilidad y quorum configurable.",
        "requester_permission": "security.manage",
        "approver_permission": "approvals.review",
        "executor_code": "security.staff_access_mode.change",
        "minimum_approvals": 2,
        "owner_minimum": 1,
        "is_reducible_by_owner": True,
    },
)


def canonical_payload(payload: dict) -> str:
    """ES: Produce JSON estable y acotado para vincular cada decisión.

    EN: Produces stable, bounded JSON used to bind every decision.
    """

    if not isinstance(payload, dict) or not payload:
        raise ValidationError("La operación crítica requiere contenido estructurado.")
    try:
        value = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        raise ValidationError("El contenido de la operación no es serializable.") from exc
    if len(value.encode("utf-8")) > 32768:
        raise ValidationError("El contenido de la operación excede el límite permitido.")
    return value


def payload_mac(payload: dict) -> str:
    """ES: Calcula una etiqueta HMAC; no se describe como firma digital.

    EN: Computes an HMAC tag and is not represented as a digital signature.
    """

    canonical = canonical_payload(payload).encode("utf-8")
    return hmac.new(settings.SECRET_KEY.encode("utf-8"), canonical, hashlib.sha256).hexdigest()


def payload_is_intact(approval_request: CriticalApprovalRequest) -> bool:
    return hmac.compare_digest(approval_request.payload_mac, payload_mac(approval_request.payload))


def _has_permission(*, user, permission_code: str, branch) -> bool:
    if not user or not user.is_active:
        return False
    if user.is_superuser:
        return True
    if branch is not None:
        return user.has_perm_code(permission_code, branch)
    return accessible_branch_ids(user, permission_codes=(permission_code,)) is None


def _require_permission(*, user, permission_code: str, branch) -> None:
    if not _has_permission(user=user, permission_code=permission_code, branch=branch):
        raise PermissionDenied("La operación requiere un permiso vigente dentro de su alcance.")


def _require_decision_security(*, actor, policy, mfa_verified: bool, recent_auth_verified: bool) -> None:
    if policy.requires_recent_auth and not recent_auth_verified:
        raise PermissionDenied("La decisión requiere reautenticación reciente.")
    if policy.requires_mfa:
        profile = get_security_profile(actor)
        if not profile.two_factor_enabled or not mfa_verified:
            raise PermissionDenied("La decisión requiere MFA verificado en esta sesión.")


def _active_approvers(*, policy, branch, exclude_user=None):
    from django.contrib.auth import get_user_model

    User = get_user_model()
    now = timezone.now()
    role_filter = Q(
        user_roles__is_active=True,
        user_roles__role__is_active=True,
        user_roles__role__permissions__code=policy.approver_permission,
    ) & (Q(user_roles__starts_at__isnull=True) | Q(user_roles__starts_at__lte=now)) & (
        Q(user_roles__expires_at__isnull=True) | Q(user_roles__expires_at__gt=now)
    )
    if branch is None:
        role_filter &= Q(user_roles__branch__isnull=True)
    else:
        role_filter &= Q(user_roles__branch__isnull=True) | Q(user_roles__branch=branch)
    queryset = User.objects.filter(is_active=True).filter(Q(is_superuser=True) | role_filter).distinct()
    if exclude_user is not None:
        queryset = queryset.exclude(pk=exclude_user.pk)
    return queryset


def _notify_users(*, key, title, body, users, branch=None):
    try:
        message, created = NotificationMessage.objects.get_or_create(
            dedup_key=key,
            defaults={
                "title": title[:180],
                "body": body,
                "message_type": NotificationMessage.MessageType.SYSTEM,
                "priority": NotificationMessage.Priority.HIGH,
                "status": NotificationMessage.Status.SENT,
                "branch": branch,
            },
        )
        if not created:
            return message
        NotificationRecipient.objects.bulk_create(
            [
                NotificationRecipient(
                    notification=message,
                    recipient_type=NotificationRecipient.RecipientType.USER,
                    user=user,
                    display_name_snapshot=user.get_full_name() or user.username,
                    email_snapshot=user.email or "",
                )
                for user in users
            ],
            ignore_conflicts=True,
        )
        return message
    except Exception:  # noqa: BLE001 - notification failure never changes authorization
        return None


@transaction.atomic
def ensure_default_critical_policies(*, actor=None):
    policies = []
    for definition in DEFAULT_CRITICAL_POLICIES:
        operation_type = definition["operation_type"]
        defaults = {key: value for key, value in definition.items() if key != "operation_type"}
        policy, created = CriticalApprovalPolicy.objects.get_or_create(
            operation_type=operation_type,
            defaults=defaults,
        )
        policies.append(policy)
        if created and actor:
            audit_log(
                user=actor,
                action="approvals.policy.created",
                target=policy,
                after={"operation_type": operation_type, "minimum_approvals": policy.minimum_approvals},
            )
    return policies


@transaction.atomic
def create_approval_request(
    *,
    actor,
    operation_type: str,
    payload: dict,
    target_label: str,
    target_id: str,
    justification: str,
    idempotency_key: str,
    branch=None,
) -> CriticalApprovalRequest:
    """ES: Crea o recupera una solicitud íntegra e idempotente bajo una política activa.

    EN: Creates or retrieves an intact, idempotent request under an active policy.
    """

    policy = CriticalApprovalPolicy.objects.select_for_update().filter(
        operation_type=operation_type,
        is_active=True,
    ).first()
    if policy is None:
        raise ValidationError("No existe una política activa para la operación crítica.")
    _require_permission(user=actor, permission_code=policy.requester_permission, branch=branch)
    justification = (justification or "").strip()
    if not justification:
        raise ValidationError("La solicitud crítica requiere una justificación.")
    idempotency_key = (idempotency_key or "").strip()
    if not idempotency_key or len(idempotency_key) > 180:
        raise ValidationError("La operación requiere una clave de idempotencia válida.")
    mac = payload_mac(payload)
    existing = CriticalApprovalRequest.objects.filter(idempotency_key=idempotency_key).first()
    if existing:
        if (
            existing.operation_type != operation_type
            or existing.target_label != target_label
            or existing.target_id != str(target_id)
            or not hmac.compare_digest(existing.payload_mac, mac)
        ):
            raise ValidationError("La clave de idempotencia ya identifica otra operación.")
        return existing
    now = timezone.now()
    approval_request = CriticalApprovalRequest.objects.create(
        policy=policy,
        operation_type=operation_type,
        requester=actor,
        branch=branch,
        target_label=target_label[:120],
        target_id=str(target_id)[:80],
        payload=payload,
        payload_mac=mac,
        justification=justification[:1000],
        required_approvals=policy.minimum_approvals,
        expires_at=now + timedelta(minutes=max(5, min(1440, policy.request_ttl_minutes))),
        idempotency_key=idempotency_key,
    )
    audit_log(
        user=actor,
        action="approvals.request.created",
        target=approval_request,
        branch=branch,
        after={
            "operation_type": operation_type,
            "required_approvals": approval_request.required_approvals,
            "expires_at": approval_request.expires_at.isoformat(),
        },
        is_sensitive=True,
    )
    transaction.on_commit(
        lambda: _notify_users(
            key=f"critical-approval:{approval_request.pk}:requested",
            title="Operación crítica pendiente de aprobación",
            body=f"La operación {policy.name} requiere {approval_request.required_approvals} aprobaciones independientes.",
            users=_active_approvers(policy=policy, branch=branch, exclude_user=actor),
            branch=branch,
        ),
        robust=True,
    )
    return approval_request


def _approval_error_state(*, request_id, status, reason):
    with transaction.atomic():
        approval_request = CriticalApprovalRequest.objects.select_for_update().get(pk=request_id)
        if approval_request.status in (
            CriticalApprovalRequest.Status.PENDING,
            CriticalApprovalRequest.Status.APPROVED,
        ):
            approval_request.status = status
            approval_request.invalidation_reason = reason[:500]
            approval_request.save(update_fields=["status", "invalidation_reason", "updated_at"])
    return approval_request


def _validate_execution_conditions(approval_request: CriticalApprovalRequest) -> list[CriticalApprovalDecision]:
    if not payload_is_intact(approval_request):
        raise MaterialOperationChange("El contenido de la operación perdió integridad.")
    _require_permission(
        user=approval_request.requester,
        permission_code=approval_request.policy.requester_permission,
        branch=approval_request.branch,
    )
    approvals = list(
        approval_request.decisions.select_related("approver").filter(
            decision=CriticalApprovalDecision.Decision.APPROVE,
        )
    )
    if len(approvals) < approval_request.required_approvals:
        raise ValidationError("La operación todavía no alcanzó el quorum.")
    freshness = timezone.now() - timedelta(minutes=max(1, approval_request.policy.decision_freshness_minutes))
    for decision in approvals:
        if not hmac.compare_digest(decision.payload_mac_snapshot, approval_request.payload_mac):
            raise MaterialOperationChange("Una aprobación no corresponde al contenido vigente.")
        if decision.created_at < freshness:
            raise MaterialOperationChange("Una aprobación caducó antes de ejecutar la operación.")
        if not _has_permission(
            user=decision.approver,
            permission_code=approval_request.policy.approver_permission,
            branch=approval_request.branch,
        ):
            raise MaterialOperationChange("Un aprobador ya no conserva el permiso requerido.")
        if approval_request.policy.requires_mfa and not decision.mfa_verified:
            raise MaterialOperationChange("Una aprobación no conserva evidencia de MFA.")
        if approval_request.policy.requires_recent_auth and not decision.recent_auth_verified:
            raise MaterialOperationChange("Una aprobación no conserva reautenticación reforzada.")
    return approvals


def execute_approved_request(*, request_id: int, actor=None) -> CriticalApprovalRequest:
    """ES: Ejecuta una sola vez dentro de una transacción y registra fallos sin efectos parciales.

    EN: Executes once in a transaction and records failures without partial effects.
    """

    try:
        with transaction.atomic():
            approval_request = (
                CriticalApprovalRequest.objects.select_for_update(of=("self",))
                .select_related("policy", "requester", "branch")
                .get(pk=request_id)
            )
            if approval_request.status == CriticalApprovalRequest.Status.EXECUTED:
                return approval_request
            if approval_request.status != CriticalApprovalRequest.Status.APPROVED:
                raise ValidationError("La solicitud no está autorizada para ejecutarse.")
            if approval_request.expires_at <= timezone.now():
                raise MaterialOperationChange("La solicitud caducó antes de ejecutarse.")
            _validate_execution_conditions(approval_request)
            executor = get_executor(approval_request.policy.executor_code)
            if executor is None:
                raise RuntimeError("No existe un ejecutor registrado para la operación.")
            approval_request.execution_attempts += 1
            result = executor(approval_request=approval_request, actor=actor) or {}
            approval_request.status = CriticalApprovalRequest.Status.EXECUTED
            approval_request.executed_at = timezone.now()
            approval_request.execution_reference = str(result.get("reference", ""))[:180]
            approval_request.execution_result = result
            approval_request.save(
                update_fields=[
                    "status",
                    "executed_at",
                    "execution_attempts",
                    "execution_reference",
                    "execution_result",
                    "updated_at",
                ]
            )
            audit_log(
                user=actor,
                action="approvals.request.executed",
                target=approval_request,
                branch=approval_request.branch,
                after={"operation_type": approval_request.operation_type, "execution_reference": approval_request.execution_reference},
                is_sensitive=True,
            )
            return approval_request
    except MaterialOperationChange as exc:
        approval_request = _approval_error_state(
            request_id=request_id,
            status=CriticalApprovalRequest.Status.INVALIDATED,
            reason=str(exc),
        )
        audit_log(
            user=actor,
            action="approvals.request.invalidated",
            target=approval_request,
            result="failed",
            after={"reason": str(exc)},
            is_sensitive=True,
        )
        raise ValidationError(str(exc)) from exc
    except (ValidationError, PermissionDenied):
        raise
    except Exception as exc:
        approval_request = _approval_error_state(
            request_id=request_id,
            status=CriticalApprovalRequest.Status.FAILED,
            reason="El ejecutor no pudo completar la operación de forma atómica.",
        )
        audit_log(
            user=actor,
            action="approvals.request.execution_failed",
            target=approval_request,
            result="failed",
            is_sensitive=True,
        )
        raise ValidationError("La ejecución falló sin aplicar efectos parciales.") from exc


def decide_approval_request(
    *,
    request_id: int,
    actor,
    decision: str,
    reason: str,
    mfa_verified: bool,
    recent_auth_verified: bool,
) -> CriticalApprovalRequest:
    """ES: Registra una decisión independiente y dispara ejecución solo al completar quorum.

    EN: Records an independent decision and triggers execution only after quorum.
    """

    should_execute = False
    error = None
    with transaction.atomic():
        approval_request = (
            CriticalApprovalRequest.objects.select_for_update(of=("self",))
            .select_related("policy", "requester", "branch")
            .get(pk=request_id)
        )
        policy = approval_request.policy
        if approval_request.status != CriticalApprovalRequest.Status.PENDING:
            error = "La solicitud ya no admite decisiones."
        elif approval_request.expires_at <= timezone.now():
            approval_request.status = CriticalApprovalRequest.Status.EXPIRED
            approval_request.invalidation_reason = "La solicitud caducó."
            approval_request.save(update_fields=["status", "invalidation_reason", "updated_at"])
            error = "La solicitud caducó."
        elif not payload_is_intact(approval_request):
            approval_request.status = CriticalApprovalRequest.Status.INVALIDATED
            approval_request.invalidation_reason = "El contenido perdió integridad."
            approval_request.save(update_fields=["status", "invalidation_reason", "updated_at"])
            error = "El contenido de la operación cambió."
        else:
            if actor.pk == approval_request.requester_id:
                raise PermissionDenied("No puedes aprobar tu propia solicitud.")
            _require_permission(user=actor, permission_code=policy.approver_permission, branch=approval_request.branch)
            _require_decision_security(
                actor=actor,
                policy=policy,
                mfa_verified=mfa_verified,
                recent_auth_verified=recent_auth_verified,
            )
            if decision not in CriticalApprovalDecision.Decision.values:
                raise ValidationError("La decisión no es válida.")
            reason = (reason or "").strip()
            if not reason:
                raise ValidationError("La decisión requiere una justificación.")
            try:
                CriticalApprovalDecision.objects.create(
                    approval_request=approval_request,
                    approver=actor,
                    decision=decision,
                    reason=reason[:1000],
                    payload_mac_snapshot=approval_request.payload_mac,
                    mfa_verified=mfa_verified,
                    recent_auth_verified=recent_auth_verified,
                )
            except IntegrityError as exc:
                raise ValidationError("Cada persona solo puede decidir una vez.") from exc
            if decision == CriticalApprovalDecision.Decision.REJECT:
                approval_request.status = CriticalApprovalRequest.Status.REJECTED
                approval_request.invalidation_reason = reason[:500]
                approval_request.save(update_fields=["status", "invalidation_reason", "updated_at"])
            else:
                count = approval_request.decisions.filter(decision=CriticalApprovalDecision.Decision.APPROVE).count()
                if count >= approval_request.required_approvals:
                    approval_request.status = CriticalApprovalRequest.Status.APPROVED
                    approval_request.approved_at = timezone.now()
                    approval_request.save(update_fields=["status", "approved_at", "updated_at"])
                    should_execute = True
            audit_log(
                user=actor,
                action=(
                    "approvals.request.approved"
                    if decision == CriticalApprovalDecision.Decision.APPROVE
                    else "approvals.request.rejected"
                ),
                target=approval_request,
                branch=approval_request.branch,
                after={"decision": decision, "status": approval_request.status},
                is_sensitive=True,
            )
    if error:
        raise ValidationError(error)
    if should_execute:
        return execute_approved_request(request_id=approval_request.pk, actor=actor)
    return approval_request


@transaction.atomic
def cancel_approval_request(*, request_id: int, actor) -> CriticalApprovalRequest:
    approval_request = CriticalApprovalRequest.objects.select_for_update().get(pk=request_id, requester=actor)
    if approval_request.status != CriticalApprovalRequest.Status.PENDING:
        raise ValidationError("La solicitud ya no se puede cancelar.")
    approval_request.status = CriticalApprovalRequest.Status.CANCELLED
    approval_request.invalidation_reason = "Cancelada por el solicitante."
    approval_request.save(update_fields=["status", "invalidation_reason", "updated_at"])
    audit_log(user=actor, action="approvals.request.cancelled", target=approval_request, is_sensitive=True)
    return approval_request


@transaction.atomic
def update_policy_quorum(
    *,
    policy_id: int,
    actor,
    minimum_approvals: int,
    reason: str,
    mfa_verified: bool,
    recent_auth_verified: bool,
) -> CriticalApprovalPolicy:
    """ES: Permite al Owner general ajustar quorum sin debilitar operaciones no reducibles.

    EN: Lets the general Owner adjust quorum without weakening non-reducible operations.
    """

    _require_permission(user=actor, permission_code="approvals.configure_quorum", branch=None)
    if not (actor.is_superuser or actor.has_role("admin_general")):
        raise PermissionDenied("Solo el Owner general puede cambiar el quorum.")
    policy = CriticalApprovalPolicy.objects.select_for_update().get(pk=policy_id)
    _require_decision_security(
        actor=actor,
        policy=policy,
        mfa_verified=mfa_verified,
        recent_auth_verified=recent_auth_verified,
    )
    reason = (reason or "").strip()
    if not reason:
        raise ValidationError("El cambio de quorum requiere una justificación.")
    minimum_approvals = int(minimum_approvals)
    if minimum_approvals < policy.owner_minimum or minimum_approvals > 10:
        raise ValidationError("El quorum solicitado está fuera del rango permitido.")
    if minimum_approvals < 2 and not policy.is_reducible_by_owner:
        raise ValidationError("Esta operación no permite reducir el quorum por su riesgo.")
    before = policy.minimum_approvals
    policy.minimum_approvals = minimum_approvals
    policy.last_quorum_reason = reason[:500]
    policy.last_quorum_changed_by = actor
    policy.last_quorum_changed_at = timezone.now()
    policy.save(
        update_fields=[
            "minimum_approvals",
            "last_quorum_reason",
            "last_quorum_changed_by",
            "last_quorum_changed_at",
            "updated_at",
        ]
    )
    audit_log(
        user=actor,
        action="approvals.policy.quorum_changed",
        target=policy,
        before={"minimum_approvals": before},
        after={"minimum_approvals": minimum_approvals, "reason": reason},
        is_sensitive=True,
    )
    transaction.on_commit(
        lambda: _notify_users(
            key=f"critical-policy:{policy.pk}:quorum:{policy.updated_at.isoformat()}",
            title="Quorum de aprobación crítica modificado",
            body=f"El Owner general cambió el mínimo de {before} a {minimum_approvals}. La acción quedó auditada.",
            users=_active_approvers(policy=policy, branch=None, exclude_user=actor),
        ),
        robust=True,
    )
    return policy
