"""ES: Consultas de aprobaciones limitadas por propiedad y sucursal.

EN: Approval queries constrained by ownership and branch scope.
"""

from django.db.models import Q

from apps.accounts.scopes import accessible_branch_ids
from apps.approvals.models import CriticalApprovalRequest


def visible_approval_requests(user):
    """ES: Incluye solicitudes propias y las revisables en el alcance vigente.

    EN: Includes owned requests and reviewable requests in the current scope.
    """

    queryset = CriticalApprovalRequest.objects.select_related("policy", "requester", "branch")
    if user.is_superuser:
        return queryset
    review_scope = accessible_branch_ids(user, permission_codes=("approvals.view", "approvals.review"))
    if review_scope is None:
        return queryset
    reviewer_filter = Q(pk__in=[])
    if review_scope:
        reviewer_filter = Q(branch_id__in=review_scope)
    return queryset.filter(Q(requester=user) | reviewer_filter).distinct()
