"""ES: Rutas privadas de Mis citas.

EN: Private My appointments routes.
"""

from django.urls import path

from apps.appointments.views import (
    PortalAppointmentAcceptProposalView,
    PortalAppointmentCancelView,
    PortalAppointmentCreateView,
    PortalAppointmentDetailView,
    PortalAppointmentListView,
    PortalAppointmentRejectProposalView,
)


app_name = "appointments_portal"

urlpatterns = [
    path("", PortalAppointmentListView.as_view(), name="list"),
    path("nueva/", PortalAppointmentCreateView.as_view(), name="create"),
    path("<uuid:public_id>/", PortalAppointmentDetailView.as_view(), name="detail"),
    path("<uuid:public_id>/cancelar/", PortalAppointmentCancelView.as_view(), name="cancel"),
    path("<uuid:public_id>/propuesta/aceptar/", PortalAppointmentAcceptProposalView.as_view(), name="accept_proposal"),
    path("<uuid:public_id>/propuesta/rechazar/", PortalAppointmentRejectProposalView.as_view(), name="reject_proposal"),
]
