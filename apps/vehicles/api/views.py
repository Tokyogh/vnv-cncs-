from rest_framework import viewsets
from apps.accounts.permissions import require_perm_code
from apps.vehicles.api.serializers import VehicleSerializer
from apps.vehicles.selectors import vehicle_catalog_queryset


class VehicleViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleSerializer
    search_fields = ["vin", "plate", "brand__name", "model__name", "version"]
    ordering_fields = ["year", "price", "created_at"]
    filterset_fields = ["status", "branch", "brand", "model", "year"]

    def get_queryset(self):
        return vehicle_catalog_queryset()

    def perform_create(self, serializer):
        require_perm_code(self.request.user, "vehicles.manage")
        serializer.save()

    def perform_update(self, serializer):
        require_perm_code(self.request.user, "vehicles.manage")
        serializer.save()

    def perform_destroy(self, instance):
        require_perm_code(self.request.user, "vehicles.delete_permanent")
        instance.soft_delete()
