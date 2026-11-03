"""ES: Consulta administrativa del motor; las decisiones usan servicios autorizados.

EN: Administrative inspection for the engine; decisions use authorized services.
"""

from django.contrib import admin

from apps.approvals.models import CriticalApprovalDecision, CriticalApprovalPolicy, CriticalApprovalRequest


@admin.register(CriticalApprovalPolicy)
class CriticalApprovalPolicyAdmin(admin.ModelAdmin):
    list_display = ["operation_type", "name", "minimum_approvals", "is_reducible_by_owner", "is_active"]
    list_filter = ["is_active", "is_reducible_by_owner", "requires_mfa"]
    search_fields = ["operation_type", "name"]


@admin.register(CriticalApprovalRequest)
class CriticalApprovalRequestAdmin(admin.ModelAdmin):
    list_display = ["public_id", "operation_type", "requester", "status", "required_approvals", "expires_at"]
    list_filter = ["status", "operation_type"]
    search_fields = ["public_id", "idempotency_key", "requester__username"]
    readonly_fields = [
        "public_id",
        "operation_type",
        "payload",
        "payload_mac",
        "idempotency_key",
        "approved_at",
        "executed_at",
        "execution_result",
        "created_at",
        "updated_at",
    ]


@admin.register(CriticalApprovalDecision)
class CriticalApprovalDecisionAdmin(admin.ModelAdmin):
    list_display = ["approval_request", "approver", "decision", "created_at"]
    list_filter = ["decision"]
    readonly_fields = ["payload_mac_snapshot", "mfa_verified", "recent_auth_verified", "created_at", "updated_at"]
