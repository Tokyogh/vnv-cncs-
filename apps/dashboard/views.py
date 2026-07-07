from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from apps.dashboard.selectors import dashboard_metrics
class DashboardHomeView(LoginRequiredMixin, TemplateView):
    template_name='dashboard/home.html'
    def get_context_data(self, **kwargs):
        ctx=super().get_context_data(**kwargs); ctx['metrics']=dashboard_metrics(); return ctx
