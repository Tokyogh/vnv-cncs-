"""ES: Rutas internas de atención y configuración de citas.

EN: Internal routes for appointment handling and configuration.
"""

from django.urls import path

from apps.appointments.views import (
    AppointmentAvailabilityCreateView,
    AppointmentAvailabilityUpdateView,
    AppointmentConfigView,
    AppointmentTypeCreateView,
    AppointmentTypeUpdateView,
    StaffAppointmentConfirmView,
    StaffAppointmentBranchView,
    StaffAppointmentContactView,
    StaffAppointmentCreateView,
    StaffAppointmentDetailView,
    StaffAppointmentListView,
    StaffAppointmentRescheduleView,
    StaffAppointmentStatusView,
)


app_name = "appointments_internal"

urlpatterns = [
    path("", StaffAppointmentListView.as_view(), name="list"),
    path("nueva/", StaffAppointmentCreateView.as_view(), name="create"),
    path("configuracion/", AppointmentConfigView.as_view(), name="config"),
    path("configuracion/tipos/nuevo/", AppointmentTypeCreateView.as_view(), name="type_create"),
    path("configuracion/tipos/<int:pk>/", AppointmentTypeUpdateView.as_view(), name="type_update"),
    path("configuracion/disponibilidad/nueva/", AppointmentAvailabilityCreateView.as_view(), name="availability_create"),
    path("configuracion/disponibilidad/<int:pk>/", AppointmentAvailabilityUpdateView.as_view(), name="availability_update"),
    path("<int:pk>/", StaffAppointmentDetailView.as_view(), name="detail"),
    path("<int:pk>/contacto/", StaffAppointmentContactView.as_view(), name="contact"),
    path("<int:pk>/sucursal/", StaffAppointmentBranchView.as_view(), name="assign_branch"),
    path("<int:pk>/confirmar/", StaffAppointmentConfirmView.as_view(), name="confirm"),
    path("<int:pk>/estado/", StaffAppointmentStatusView.as_view(), name="status"),
    path("<int:pk>/reprogramar/", StaffAppointmentRescheduleView.as_view(), name="reschedule"),
]
