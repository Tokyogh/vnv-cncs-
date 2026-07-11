from rest_framework.permissions import BasePermission
from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.privacy.api.serializers import ConsentRecordSerializer, DataExportJobSerializer, DataSubjectRequestSerializer, RetentionPolicySerializer
from apps.privacy.models import ConsentRecord, DataExportJob, DataSubjectRequest, RetentionPolicy


class PrivacyPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.has_perm_code("privacy.view"))


class ConsentRecordViewSet(ReadOnlyModelViewSet):
    queryset = ConsentRecord.objects.select_related("customer", "lead", "captured_by")
    serializer_class = ConsentRecordSerializer
    permission_classes = [PrivacyPermission]
    lookup_field = "public_id"
    filterset_fields = ["purpose", "status"]
    search_fields = ["subject_name", "subject_email"]


class DataSubjectRequestViewSet(ReadOnlyModelViewSet):
    queryset = DataSubjectRequest.objects.select_related("customer", "assigned_to", "identity_verified_by")
    serializer_class = DataSubjectRequestSerializer
    permission_classes = [PrivacyPermission]
    lookup_field = "public_id"
    filterset_fields = ["request_type", "status"]
    search_fields = ["requester_name", "requester_email", "requester_phone"]


class DataExportJobViewSet(ReadOnlyModelViewSet):
    queryset = DataExportJob.objects.select_related("request", "customer", "generated_by")
    serializer_class = DataExportJobSerializer
    permission_classes = [PrivacyPermission]
    lookup_field = "public_id"
    filterset_fields = ["status"]


class RetentionPolicyViewSet(ReadOnlyModelViewSet):
    queryset = RetentionPolicy.objects.all()
    serializer_class = RetentionPolicySerializer
    permission_classes = [PrivacyPermission]
    filterset_fields = ["is_active", "action"]
