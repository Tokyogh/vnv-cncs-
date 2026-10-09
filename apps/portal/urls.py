from django.urls import path

from apps.portal.views import (
    PortalDashboardView,
    PortalProfileView,
    PortalSettingsView,
    PortalServiceDetailView,
    PortalServiceListView,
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
    path("servicios/", PortalServiceListView.as_view(), name="service_list"),
    path("servicios/<int:pk>/", PortalServiceDetailView.as_view(), name="service_detail"),
]
