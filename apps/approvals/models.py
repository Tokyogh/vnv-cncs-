"""ES: Modelos persistentes para políticas, quorum y decisiones críticas.

EN: Persistent models for critical policies, quorum, and decisions.
"""

from __future__ import annotations

import uuid

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.common.models import TimeStampedModel


class CriticalApprovalPolicy(TimeStampedModel):
    """ES: Define quién solicita, quién aprueba y el quorum mínimo de una operación.

    EN: Defines requesters, approvers, and the minimum quorum for an operation.
    """

    operation_type = models.SlugField(max_length=120, unique=True, db_index=True)
    name = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    requester_permission = models.CharField(max_length=120)
    approver_permission = models.CharField(max_length=120, default="approvals.review")
    executor_code = models.CharField(max_length=120)
    minimum_approvals = models.PositiveSmallIntegerField(
        default=2,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    owner_minimum = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    is_reducible_by_owner = models.BooleanField(default=True)
    requires_mfa = models.BooleanField(default=True)
    requires_recent_auth = models.BooleanField(default=True)
    decision_freshness_minutes = models.PositiveSmallIntegerField(default=15)
    request_ttl_minutes = models.PositiveSmallIntegerField(default=60)
    is_active = models.BooleanField(default=True, db_index=True)
    last_quorum_reason = models.CharField(max_length=500, blank=True)
    last_quorum_changed_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="changed_critical_approval_policies",
    )
    last_quorum_changed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["operation_type"]
        verbose_name = "Política de aprobación crítica"
        verbose_name_plural = "Políticas de aprobación crítica"

    def __str__(self):
        return self.name


class CriticalApprovalRequest(TimeStampedModel):
    """ES: Vincula las decisiones a un contenido inmutable y una ejecución idempotente.

    EN: Binds decisions to immutable content and an idempotent execution.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        APPROVED = "approved", "Quorum alcanzado"
        REJECTED = "rejected", "Rechazada"
        EXPIRED = "expired", "Expirada"
        INVALIDATED = "invalidated", "Invalidada"
        EXECUTED = "executed", "Ejecutada"
        FAILED = "failed", "Ejecución fallida"
        CANCELLED = "cancelled", "Cancelada"

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    policy = models.ForeignKey(
        CriticalApprovalPolicy,
        on_delete=models.PROTECT,
        related_name="requests",
    )
    operation_type = models.CharField(max_length=120, db_index=True)
    requester = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="critical_approval_requests",
    )
    branch = models.ForeignKey(
        "branches.Branch",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="critical_approval_requests",
    )
    target_label = models.CharField(max_length=120)
    target_id = models.CharField(max_length=80)
    payload = models.JSONField()
    payload_mac = models.CharField(max_length=64, editable=False)
    justification = models.CharField(max_length=1000)
    required_approvals = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.PENDING, db_index=True)
    expires_at = models.DateTimeField(db_index=True)
    idempotency_key = models.CharField(max_length=180, unique=True, editable=False)
    approved_at = models.DateTimeField(null=True, blank=True)
    executed_at = models.DateTimeField(null=True, blank=True)
    execution_attempts = models.PositiveSmallIntegerField(default=0)
    execution_reference = models.CharField(max_length=180, blank=True)
    execution_result = models.JSONField(default=dict, blank=True)
    invalidation_reason = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [
            models.Index(fields=["status", "expires_at"]),
            models.Index(fields=["operation_type", "status", "-created_at"]),
            models.Index(fields=["requester", "status", "-created_at"]),
            models.Index(fields=["branch", "status", "-created_at"]),
        ]
        verbose_name = "Solicitud de aprobación crítica"
        verbose_name_plural = "Solicitudes de aprobación crítica"

    def __str__(self):
        return f"{self.operation_type} · {self.get_status_display()} · {self.public_id}"


class CriticalApprovalDecision(TimeStampedModel):
    """ES: Una decisión individual; una persona solo cuenta una vez por solicitud.

    EN: An individual decision; a person counts only once per request.
    """

    class Decision(models.TextChoices):
        APPROVE = "approve", "Aprobar"
        REJECT = "reject", "Rechazar"

    approval_request = models.ForeignKey(
        CriticalApprovalRequest,
        on_delete=models.CASCADE,
        related_name="decisions",
    )
    approver = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="critical_approval_decisions",
    )
    decision = models.CharField(max_length=16, choices=Decision.choices)
    reason = models.CharField(max_length=1000)
    payload_mac_snapshot = models.CharField(max_length=64, editable=False)
    mfa_verified = models.BooleanField(default=False)
    recent_auth_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ["created_at", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["approval_request", "approver"],
                name="unique_critical_decision_per_approver",
            )
        ]
        indexes = [models.Index(fields=["approval_request", "decision"])]
        verbose_name = "Decisión de aprobación crítica"
        verbose_name_plural = "Decisiones de aprobación crítica"

    def __str__(self):
        return f"{self.approval_request.public_id} · {self.approver} · {self.get_decision_display()}"
