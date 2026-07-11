from rest_framework import viewsets
from rest_framework.permissions import BasePermission

from apps.security_center.api.serializers import ActiveSessionSerializer, SecurityPolicySerializer
from apps.security_center.models import ActiveSession, SecurityPolicy

class SecurityPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.has_perm_code("security.view"))

class SecurityPolicyViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SecurityPolicySerializer
    permission_classes = [SecurityPermission]
    queryset = SecurityPolicy.objects.all()

class ActiveSessionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ActiveSessionSerializer
    permission_classes = [SecurityPermission]
    queryset = ActiveSession.objects.select_related("user").all()
    filterset_fields = ["user", "revoked_at"]
    search_fields = ["user__username", "user__email", "user_agent"]
