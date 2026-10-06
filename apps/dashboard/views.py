from __future__ import annotations

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import TemplateView

from apps.dashboard.selectors import (
    admin_dashboard_context,
    auditor_dashboard_context,
    billing_dashboard_context,
    branch_dashboard_context,
    commercial_dashboard_context,
    dashboard_metrics,
    executive_summary_context,
    inventory_dashboard_context,
    marketing_dashboard_context,
    public_home_context,
    seller_dashboard_context,
    support_dashboard_context,
    worker_dashboard_context,
)
from apps.dashboard.services import dashboard_profile_for_user


class PublicHomeView(TemplateView):
    """Portada pública de concesionaria.

    Esta vista representa la cara comercial de Vinova Pro. No expone paneles,
    usuarios, roles ni información operativa interna.
    """

    template_name = "dashboard/public_home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(public_home_context())
        return ctx


class DashboardRouterView(LoginRequiredMixin, TemplateView):
    """Entrada segura al panel correcto.

    Mantiene /dashboard/ como puerta estable y comprensible. No mezcla todas las
    funciones en una sola pantalla; muestra el perfil recomendado y enlaces solo
    a experiencias permitidas. Esto evita pantallas en blanco o confusión cuando
    un usuario entra manualmente a /dashboard/.
    """

    template_name = "dashboard/role_entry.html"

    def get(self, request, *args, **kwargs):
        if not request.user.can_access_internal_panel:
            return redirect(reverse("accounts:profile"))
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        profile = dashboard_profile_for_user(self.request.user)
        ctx["dashboard_profile"] = profile
        ctx["recommended_url"] = reverse(profile.url_name)
        ctx["is_client_profile"] = profile.code == "client"
        ctx.update(executive_summary_context(self.request.user))
        return ctx


class InternalDashboardAccessMixin(LoginRequiredMixin):
    dashboard_code: str | None = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.can_access_internal_panel:
            raise PermissionDenied("No tienes acceso al área interna.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["dashboard_profile"] = dashboard_profile_for_user(self.request.user)
        ctx["dashboard_code"] = self.dashboard_code
        return ctx


class StaffDashboardView(InternalDashboardAccessMixin, TemplateView):
    """Dashboard operativo mínimo conservado como compatibilidad interna."""

    dashboard_code = "worker"
    template_name = "dashboard/staff_dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(worker_dashboard_context(self.request.user))
        ctx["metrics"] = dashboard_metrics()
        return ctx


class AdminDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "admin"
    template_name = "dashboard/role_admin.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not (request.user.is_superuser or request.user.has_role("superadmin") or request.user.has_role("admin_general") or request.user.can_manage_users):
            raise PermissionDenied("Este dashboard es solo para administración general.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(admin_dashboard_context(self.request.user))
        ctx.update(executive_summary_context(self.request.user))
        return ctx


class BranchDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "branch"
    template_name = "dashboard/role_branch.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not (request.user.has_role("admin_sucursal") or request.user.can_manage_branches):
            raise PermissionDenied("Este dashboard es solo para administración de sucursal.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(branch_dashboard_context(self.request.user))
        ctx.update(executive_summary_context(self.request.user))
        return ctx


class CommercialDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "commercial"
    template_name = "dashboard/role_commercial.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not (request.user.has_role("gerente_comercial") or request.user.can_confirm_sales):
            raise PermissionDenied("Este dashboard es solo para gerencia comercial.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(commercial_dashboard_context(self.request.user))
        return ctx


class SellerDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "seller"
    template_name = "dashboard/role_seller.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.can_access_sales:
            raise PermissionDenied("Este dashboard es solo para equipo comercial.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(seller_dashboard_context(self.request.user))
        return ctx


class InventoryDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "inventory"
    template_name = "dashboard/role_inventory.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.can_view_inventory:
            raise PermissionDenied("Este dashboard es solo para inventario y bodega.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(inventory_dashboard_context(self.request.user))
        return ctx


class BillingDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "billing"
    template_name = "dashboard/role_billing.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not (request.user.can_issue_invoices or request.user.can_manage_documents or request.user.can_confirm_sales):
            raise PermissionDenied("Este dashboard es solo para facturación/documentación.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(billing_dashboard_context(self.request.user))
        return ctx


class SupportDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "support"
    template_name = "dashboard/role_support.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not (request.user.can_view_customers or request.user.can_view_notifications):
            raise PermissionDenied("Este dashboard es solo para atención al cliente/postventa.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(support_dashboard_context(self.request.user))
        return ctx


class MarketingDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "marketing"
    template_name = "dashboard/role_marketing.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not (request.user.can_manage_vehicles or request.user.can_publish_vehicles):
            raise PermissionDenied("Este dashboard es solo para catálogo/marketing.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(marketing_dashboard_context(self.request.user))
        return ctx


class AuditorDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "auditor"
    template_name = "dashboard/role_auditor.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not (request.user.can_view_reports or request.user.can_view_audit or request.user.has_role("auditor")):
            raise PermissionDenied("Este dashboard es solo para auditoría o lectura autorizada.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(auditor_dashboard_context(self.request.user))
        return ctx


class WorkerDashboardView(InternalDashboardAccessMixin, TemplateView):
    dashboard_code = "worker"
    template_name = "dashboard/role_worker.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(worker_dashboard_context(self.request.user))
        return ctx
