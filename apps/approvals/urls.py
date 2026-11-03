"""ES: Rutas internas del motor de aprobaciones criticas.

EN: Internal routes for the critical approval engine.
"""

from django.urls import path

from apps.approvals.views import (
    CriticalApprovalDecisionView,
    CriticalApprovalDetailView,
    CriticalApprovalListView,
    CriticalApprovalPolicyListView,
    CriticalApprovalPolicyQuorumView,
)

app_name = "approvals"

urlpatterns = [
    path("", CriticalApprovalListView.as_view(), name="list"),
    path("policies/", CriticalApprovalPolicyListView.as_view(), name="policies"),
    path("policies/<int:pk>/quorum/", CriticalApprovalPolicyQuorumView.as_view(), name="policy_quorum"),
    path("<uuid:public_id>/", CriticalApprovalDetailView.as_view(), name="detail"),
    path("<uuid:public_id>/decide/", CriticalApprovalDecisionView.as_view(), name="decide"),
]
