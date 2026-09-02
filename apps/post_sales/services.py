from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from apps.accounts.scopes import accessible_branch_ids
from apps.audit.services import audit_log
from apps.common.modules import is_module_enabled
from apps.post_sales.models import ServiceOrder, ServiceOrderHistory


TRANSITIONS = {
    ServiceOrder.Status.DRAFT: {ServiceOrder.Status.SCHEDULED, ServiceOrder.Status.CANCELLED},
    ServiceOrder.Status.SCHEDULED: {ServiceOrder.Status.IN_PROGRESS, ServiceOrder.Status.CANCELLED},
    ServiceOrder.Status.IN_PROGRESS: {ServiceOrder.Status.COMPLETED, ServiceOrder.Status.CANCELLED},
    ServiceOrder.Status.COMPLETED: set(),
    ServiceOrder.Status.CANCELLED: set(),
}


def _require_enabled():
    if not is_module_enabled("post_sales"):
        raise ValidationError("El módulo de postventa está desactivado.")


def _require_branch(actor, branch_id, permission="post_sales.manage"):
    branch_ids = accessible_branch_ids(actor, permission_codes=(permission,))
    if branch_ids is not None and branch_id not in branch_ids:
        raise PermissionDenied("No tienes alcance sobre esta sucursal.")


@transaction.atomic
def create_service_order(*, actor, form):
    _require_enabled()
    order = form.save(commit=False)
    _require_branch(actor, order.branch_id)
    order.created_by = actor
    order.calculate_total()
    order.full_clean()
    order.save()
    form.save_m2m()
    ServiceOrderHistory.objects.create(
        order=order,
        new_status=order.status,
        changed_by=actor,
        note="Orden creada",
        snapshot={"total_cost": str(order.total_cost)},
    )
    audit_log(user=actor, action="post_sales.order_created", target=order, branch=order.branch)
    return order


@transaction.atomic
def transition_service_order(*, actor, order_id, new_status, note=""):
    _require_enabled()
    order = ServiceOrder.objects.select_for_update().select_related("branch").get(pk=order_id)
    _require_branch(actor, order.branch_id)
    if new_status not in TRANSITIONS.get(order.status, set()):
        raise ValidationError("Transición de estado no permitida.")
    previous = order.status
    order.status = new_status
    if new_status == ServiceOrder.Status.IN_PROGRESS and not order.started_at:
        order.started_at = timezone.now()
    if new_status == ServiceOrder.Status.COMPLETED:
        order.completed_at = timezone.now()
    order.save(update_fields=["status", "started_at", "completed_at", "updated_at"])
    ServiceOrderHistory.objects.create(
        order=order,
        previous_status=previous,
        new_status=new_status,
        changed_by=actor,
        note=note,
        snapshot={"total_cost": str(order.total_cost)},
    )
    audit_log(
        user=actor,
        action="post_sales.status_changed",
        target=order,
        branch=order.branch,
        before={"status": previous},
        after={"status": new_status},
    )
    return order
