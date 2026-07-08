from rest_framework import viewsets

from apps.accounts.permissions import require_perm_code
from apps.branches.api.serializers import BranchSerializer
from apps.branches.selectors import branch_list_queryset


class BranchViewSet(viewsets.ModelViewSet):
    serializer_class = BranchSerializer
    search_fields = ["name", "code", "city", "company__commercial_name"]
    filterset_fields = ["branch_type", "is_active", "is_public", "company"]
    ordering_fields = ["city", "name", "created_at"]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        require_perm_code(request.user, "branches.manage")

    def get_queryset(self):
        return branch_list_queryset(query="")
