from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.views.generic import FormView, TemplateView

from apps.accounts.forms import AvatarUploadForm
from apps.portal.forms import PortalCustomerProfileForm
from apps.portal.selectors import portal_customer_for_user, portal_dashboard_data
from apps.portal.services import update_portal_customer_profile
from apps.security_center.services import get_security_profile


class PortalCustomerRequiredMixin(LoginRequiredMixin):
    customer = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.has_perm_code("portal.access"):
            raise PermissionDenied("No tienes acceso al portal de clientes.")
        self.customer = portal_customer_for_user(request.user)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["portal_customer"] = self.customer
        return context


class PortalDashboardView(PortalCustomerRequiredMixin, TemplateView):
    template_name = "portal/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(portal_dashboard_data(self.customer))
        return context


class PortalProfileView(PortalCustomerRequiredMixin, FormView):
    template_name = "portal/profile.html"
    form_class = PortalCustomerProfileForm

    def get_initial(self):
        return {
            field: getattr(self.customer, field)
            for field in ("phone", "whatsapp", "address", "city", "province", "preferred_contact_method")
        }

    def form_valid(self, form):
        update_portal_customer_profile(actor=self.request.user, customer=self.customer, form=form)
        messages.success(self.request, "Tus datos de contacto fueron actualizados.")
        return redirect("portal:profile")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["avatar_form"] = AvatarUploadForm()
        return context


class PortalSettingsView(PortalCustomerRequiredMixin, TemplateView):
    template_name = "portal/settings.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["security_profile"] = get_security_profile(self.request.user)
        return context
