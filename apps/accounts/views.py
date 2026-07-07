from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from apps.accounts.forms import VinovaLoginForm
class VinovaLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = VinovaLoginForm
    redirect_authenticated_user = True
class VinovaLogoutView(LogoutView):
    next_page = reverse_lazy('accounts:login')
