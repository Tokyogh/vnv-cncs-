from rest_framework import viewsets
from rest_framework.permissions import BasePermission

from apps.sri_integration.api.serializers import SriConfigurationSerializer, SriEstablishmentSerializer, SriSequenceSerializer
from apps.sri_integration.models import SriConfiguration, SriEstablishment, SriSequence


class SriApiPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (request.user.is_superuser or request.user.has_perm_code("sri.manage")))


class SriConfigurationViewSet(viewsets.ModelViewSet):
    serializer_class = SriConfigurationSerializer
    permission_classes = [SriApiPermission]
    queryset = SriConfiguration.objects.select_related("company").order_by("company__commercial_name", "id")
    filterset_fields = ["environment", "status"]
    search_fields = ["ruc", "legal_name", "company__commercial_name"]


class SriEstablishmentViewSet(viewsets.ModelViewSet):
    serializer_class = SriEstablishmentSerializer
    permission_classes = [SriApiPermission]
    queryset = SriEstablishment.objects.select_related("configuration", "branch").order_by("configuration__company__commercial_name", "establishment_code", "emission_point_code")
    filterset_fields = ["configuration", "is_active", "is_default"]
    search_fields = ["establishment_code", "emission_point_code", "name"]


class SriSequenceViewSet(viewsets.ModelViewSet):
    serializer_class = SriSequenceSerializer
    permission_classes = [SriApiPermission]
    queryset = SriSequence.objects.select_related("establishment").order_by("establishment__establishment_code", "establishment__emission_point_code", "document_type")
    filterset_fields = ["document_type", "is_active", "establishment"]
