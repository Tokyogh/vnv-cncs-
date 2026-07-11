from rest_framework import viewsets
from rest_framework.permissions import BasePermission

from apps.enterprise.api.serializers import ApprovalPolicySerializer, CompanyPublicSettingsSerializer
from apps.enterprise.models import ApprovalPolicy, CompanyPublicSettings


class EnterpriseApiPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (request.user.is_superuser or request.user.has_perm_code("enterprise.manage")))


class CompanyPublicSettingsViewSet(viewsets.ModelViewSet):
    serializer_class = CompanyPublicSettingsSerializer
    permission_classes = [EnterpriseApiPermission]
    queryset = CompanyPublicSettings.objects.select_related("company").order_by("company__commercial_name", "id")
    search_fields = ["company__commercial_name", "hero_title", "public_email"]


class ApprovalPolicyViewSet(viewsets.ModelViewSet):
    serializer_class = ApprovalPolicySerializer
    permission_classes = [EnterpriseApiPermission]
    queryset = ApprovalPolicy.objects.select_related("company").prefetch_related("applies_to_roles").order_by("company__commercial_name", "action")
    filterset_fields = ["company", "action", "mode", "is_active"]
    search_fields = ["company__commercial_name", "notes"]
