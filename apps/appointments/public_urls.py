"""ES: Rutas públicas de descubrimiento de citas.

EN: Public appointment discovery routes.
"""

from django.urls import path

from apps.appointments.views import PublicAppointmentDiscoveryView


app_name = "appointments_public"

urlpatterns = [
    path("", PublicAppointmentDiscoveryView.as_view(), name="discover"),
]
