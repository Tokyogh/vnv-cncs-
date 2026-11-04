"""ES: Interfaz interna para revisar operaciones criticas y su evidencia.

EN: Internal UI for reviewing critical operations and their evidence.
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import DetailView, ListView

from apps.accounts.scopes import accessible_branch_ids
from apps.approvals.forms import CriticalApprovalDecisionForm, CriticalApprovalQuorumForm
from apps.approvals.models import CriticalApprovalPolicy, CriticalApprovalRequest
from apps.approvals.selectors import visible_approval_requests
from apps.approvals.services import decide_approval_request, update_policy_quorum


def _session_mfa_verified(request) -> bool:
    """ES: Acepta solo una sesion marcada por el desafio 2FA existente.

    EN: Accepts only a session marked by the existing 2FA challenge.
    """

    return bool(request.session.get("vinova_2fa_verified"))


class CriticalApprovalAccessMixin(LoginRequiredMixin):
    """ES: Admite solicitudes propias o revisión autorizada, nunca solo `is_staff`.

    EN: Allows owned requests or authorized review, never `is_staff` alone.
    """

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.is_superuser:
            review_scope = accessible_branch_ids(
                request.user,
                permission_codes=("approvals.view", "approvals.review"),
            )
            owns_request = CriticalApprovalRequest.objects.filter(requester=request.user).exists()
            if review_scope is not None and not review_scope and not owns_request:
                raise PermissionDenied("No tienes acceso a operaciones críticas.")
        return super().dispatch(request, *args, **kwargs)


class CriticalApprovalListView(CriticalApprovalAccessMixin, ListView):
    template_name = "approvals/internal/list.html"
    context_object_name = "approval_requests"
    paginate_by = 50

    def get_queryset(self):
        return visible_approval_requests(self.request.user).order_by("-created_at", "-pk")


class CriticalApprovalDetailView(CriticalApprovalAccessMixin, DetailView):
    template_name = "approvals/internal/detail.html"
    context_object_name = "approval_request"
    slug_field = "public_id"
    slug_url_kwarg = "public_id"

    def get_queryset(self):
        return visible_approval_requests(self.request.user).prefetch_related("decisions__approver")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["decision_form"] = CriticalApprovalDecisionForm(user=self.request.user)
        context["mfa_verified"] = _session_mfa_verified(self.request)
        return context


class CriticalApprovalDecisionView(CriticalApprovalAccessMixin, View):
    def post(self, request, public_id):
        approval_request = get_object_or_404(visible_approval_requests(request.user), public_id=public_id)
        form = CriticalApprovalDecisionForm(request.POST, user=request.user)
        if form.is_valid():
            try:
                decide_approval_request(
                    request_id=approval_request.pk,
                    actor=request.user,
                    decision=form.cleaned_data["decision"],
                    reason=form.cleaned_data["reason"],
                    mfa_verified=_session_mfa_verified(request),
                    recent_auth_verified=True,
                )
            except (PermissionDenied, ValidationError) as exc:
                messages.error(request, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
            else:
                messages.success(request, "La decision quedo vinculada al contenido revisado.")
        else:
            messages.error(request, "Revisa la decision, su justificacion y la contrasena actual.")
        return redirect("approvals:detail", public_id=public_id)


class CriticalApprovalPolicyListView(LoginRequiredMixin, ListView):
    template_name = "approvals/internal/policies.html"
    context_object_name = "policies"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not (
            request.user.is_superuser
            or accessible_branch_ids(request.user, permission_codes=("approvals.configure_quorum",)) is None
        ):
            raise PermissionDenied("La configuracion de quorum requiere alcance global.")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return CriticalApprovalPolicy.objects.order_by("operation_type")


class CriticalApprovalPolicyQuorumView(LoginRequiredMixin, View):
    def post(self, request, pk):
        policy = get_object_or_404(CriticalApprovalPolicy, pk=pk)
        form = CriticalApprovalQuorumForm(request.POST, user=request.user, policy=policy)
        if form.is_valid():
            try:
                update_policy_quorum(
                    policy_id=policy.pk,
                    actor=request.user,
                    minimum_approvals=form.cleaned_data["minimum_approvals"],
                    reason=form.cleaned_data["reason"],
                    mfa_verified=_session_mfa_verified(request),
                    recent_auth_verified=True,
                )
            except (PermissionDenied, ValidationError) as exc:
                messages.error(request, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
            else:
                messages.success(request, "El quorum fue actualizado y auditado.")
        else:
            messages.error(request, "El cambio de quorum no supero la validacion reforzada.")
        return redirect(reverse("approvals:policies"))
