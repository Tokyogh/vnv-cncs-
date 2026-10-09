from django.urls import path

from apps.portal.views import PortalDashboardView, PortalProfileView, PortalSettingsView

app_name = "portal"

urlpatterns = [
    path("", PortalDashboardView.as_view(), name="dashboard"),
    path("perfil/", PortalProfileView.as_view(), name="profile"),
    path("configuracion/", PortalSettingsView.as_view(), name="settings"),
]
