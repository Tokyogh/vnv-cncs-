from rest_framework.exceptions import PermissionDenied
from rest_framework.viewsets import ModelViewSet

from apps.leads.api.serializers import LeadActivitySerializer, LeadSerializer, TestDriveSerializer
from apps.leads.models import Lead, LeadActivity, TestDrive
from apps.leads.selectors import scoped_lead_queryset


class LeadViewSet(ModelViewSet):
    queryset = Lead.objects.none()
    serializer_class = LeadSerializer
    filterset_fields = ["status", "priority", "source", "request_type", "branch", "assigned_advisor", "vehicle", "city"]
    search_fields = ["code", "full_name", "email", "phone", "whatsapp", "city", "vehicle__internal_code", "vehicle__brand__name", "vehicle__model__name"]
    ordering_fields = ["created_at", "updated_at", "score", "next_follow_up_at", "status"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not getattr(self.request.user, "is_authenticated", False):
            return self.queryset
        if not self.request.user.has_perm_code("leads.view"):
            return scoped_lead_queryset(self.request.user).none()
        return scoped_lead_queryset(self.request.user)

    def _check_write(self):
        if not self.request.user.has_perm_code("leads.manage"):
            raise PermissionDenied("No tienes permiso para modificar leads.")

    def perform_create(self, serializer):
        self._check_write()
        serializer.save(created_by=self.request.user)

    def perform_update(self, serializer):
        self._check_write()
        serializer.save()

    def perform_destroy(self, instance):
        self._check_write()
        instance.soft_delete()


class LeadActivityViewSet(ModelViewSet):
    queryset = LeadActivity.objects.none()
    serializer_class = LeadActivitySerializer
    filterset_fields = ["lead", "activity_type", "created_by"]
    ordering_fields = ["created_at", "scheduled_for", "completed_at"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not getattr(self.request.user, "is_authenticated", False):
            return self.queryset
        lead_ids = scoped_lead_queryset(self.request.user).values_list("id", flat=True)
        return LeadActivity.objects.filter(lead_id__in=lead_ids).select_related("lead", "created_by")

    def perform_create(self, serializer):
        if not self.request.user.has_perm_code("leads.manage"):
            raise PermissionDenied("No tienes permiso para registrar actividades.")
        serializer.save(created_by=self.request.user)


class TestDriveViewSet(ModelViewSet):
    queryset = TestDrive.objects.none()
    serializer_class = TestDriveSerializer
    filterset_fields = ["lead", "vehicle", "branch", "advisor", "status"]
    ordering_fields = ["starts_at", "created_at"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not getattr(self.request.user, "is_authenticated", False):
            return self.queryset
        lead_ids = scoped_lead_queryset(self.request.user).values_list("id", flat=True)
        return TestDrive.objects.filter(lead_id__in=lead_ids).select_related("lead", "vehicle", "branch", "advisor")

    def perform_create(self, serializer):
        if not self.request.user.has_perm_code("leads.manage"):
            raise PermissionDenied("No tienes permiso para agendar test drives.")
        serializer.save(created_by=self.request.user)
