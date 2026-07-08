from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from apps.accounts.views import PermissionCodeRequiredMixin
from apps.dashboard.selectors import dashboard_metrics, public_home_context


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


class StaffDashboardView(PermissionCodeRequiredMixin, TemplateView):
    """Dashboard operativo solo para personal autorizado."""

    permission_code = "dashboard.view"
    template_name = "dashboard/staff_dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["metrics"] = dashboard_metrics()
        return ctx
