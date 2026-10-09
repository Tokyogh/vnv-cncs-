from django.urls import path

from apps.portal.views import (
    PortalDashboardView,
    PortalProfileView,
    PortalSettingsView,
    PortalVehicleDetailView,
    PortalVehicleListView,
    PortalVehicleRedeemView,
)

app_name = "portal"

urlpatterns = [
    path("", PortalDashboardView.as_view(), name="dashboard"),
    path("perfil/", PortalProfileView.as_view(), name="profile"),
    path("configuracion/", PortalSettingsView.as_view(), name="settings"),
    path("vehiculos/", PortalVehicleListView.as_view(), name="vehicle_list"),
    path("vehiculos/agregar/", PortalVehicleRedeemView.as_view(), name="vehicle_redeem"),
    path("vehiculos/<int:pk>/", PortalVehicleDetailView.as_view(), name="vehicle_detail"),
]
